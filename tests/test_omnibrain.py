"""Unit and integration tests for OmniBrain."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from omnibrain.config import BrainConfig
from omnibrain.indexer import index_antigravity_root, index_codex_root, index_project_roots
from omnibrain.installer import (
    install_antigravity,
    install_codex,
    uninstall_antigravity,
    uninstall_codex,
)
from omnibrain.mcp_server import OmniBrainMCPServer
from omnibrain.store import BrainStore
from omnibrain.textnorm import build_fts_query, fold_tr, stem_token


class OmniBrainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = BrainStore(self.root / "memory.sqlite3", self.root / "notes")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_turkish_normalization_and_stemming(self) -> None:
        self.assertEqual(fold_tr("İstanbul Şehir Öğrenci"), "istanbul sehir ogrenci")
        self.assertEqual(stem_token("notlarindan"), "not")
        self.assertEqual(stem_token("ornekleri"), "ornek")
        q = build_fts_query("Hafıza notlarından proje kuralları")
        self.assertIn("hafiza", q)
        self.assertIn("not", q)

    def test_memory_save_search_and_supersedes(self) -> None:
        old = self.store.save_memory(
            title="Deploy hedefi",
            body="Uygulama Vercel üzerinde çalışıyor.",
            kind="decision",
            project="web-app",
            tags=["deploy", "vercel"],
        )
        new = self.store.save_memory(
            title="Deploy hedefi güncellendi",
            body="Uygulama Cloudflare Workers üzerine taşındı.",
            kind="decision",
            project="web-app",
            tags=["deploy", "cloudflare"],
            supersedes=old["id"],
        )
        self.assertEqual(new["retired"], [old["id"]])

        hits = self.store.search_memories("deploy", project="web-app")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["id"], new["id"])

        all_hits = self.store.search_memories("deploy", project="web-app", include_retired=True)
        self.assertEqual(len(all_hits), 2)

    def test_antigravity_and_codex_indexers(self) -> None:
        # Synthetic archived Antigravity root
        ag = self.root / ".gemini_archive" / "antigravity"
        (ag / "brain" / "conv-1" / ".system_generated" / "logs").mkdir(parents=True)
        db = ag / "conversation_summaries.db"
        con = sqlite3.connect(str(db))
        con.execute(
            "CREATE TABLE conversation_summaries (conversation_id text, title text, preview text, workspace_uris text, last_modified_time text)"
        )
        con.execute(
            "INSERT INTO conversation_summaries VALUES ('conv-1', 'DaVinci Otomasyon', 'video render pipeline', '[\"file:///D:/video\"]', '2026-12-01T10:00:00Z')"
        )
        con.commit()
        con.close()

        tr = ag / "brain" / "conv-1" / ".system_generated" / "logs" / "transcript.jsonl"
        tr.write_text(
            json.dumps({"type": "USER_INPUT", "content": "<USER_REQUEST>\nDaVinci ses senkron hatasını çöz\n</USER_REQUEST>"}) + "\n",
            encoding="utf-8",
        )
        (ag / "brain" / "conv-1" / "plan.md").write_text("# Render Plan\nFFmpeg + DaVinci Python API", encoding="utf-8")

        ag_counts = index_antigravity_root(self.store, ag)
        self.assertEqual(ag_counts["summaries"], 1)
        self.assertEqual(ag_counts["transcripts"], 1)
        self.assertEqual(ag_counts["artifacts"], 1)

        # Synthetic Codex root
        cx = self.root / ".codex"
        cx.mkdir()
        (cx / "session_index.jsonl").write_text(
            json.dumps({"id": "cx-1", "thread_name": "Binance Scalp Terminal", "cwd": "C:/src/scalp"}) + "\n",
            encoding="utf-8",
        )
        cx_counts = index_codex_root(self.store, cx)
        self.assertEqual(cx_counts["sessions"], 1)

        # Synthetic project doc
        proj = self.root / "my-proj"
        proj.mkdir()
        (proj / "STATE.md").write_text("# STATE\nPCB gerber üretimi tamamlandı.", encoding="utf-8")
        p_counts = index_project_roots(self.store, [str(proj)])
        self.assertEqual(p_counts["docs"], 1)

        # Verify searches
        self.assertTrue(len(self.store.search_history("DaVinci ses senkron")) >= 1)
        self.assertTrue(len(self.store.search_history("Binance Scalp")) >= 1)
        self.assertTrue(len(self.store.search_history("PCB gerber")) >= 1)

    def test_mcp_protocol_roundtrip(self) -> None:
        srv = OmniBrainMCPServer()
        srv.cfg = BrainConfig(home=self.root)
        srv.store = self.store

        init_resp = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "omnibrain")

        list_resp = srv.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tool_names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertEqual(tool_names, ["memory_search", "memory_save", "history_search", "bg_chat", "brain_sync"])

        save_resp = srv.handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "memory_save", "arguments": {"title": "Test kural", "body": "PowerShell 5.1 kullan", "kind": "rule"}},
        })
        self.assertFalse(save_resp["result"]["isError"])

        search_resp = srv.handle_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "memory_search", "arguments": {"query": "PowerShell"}},
        })
        payload = json.loads(search_resp["result"]["content"][0]["text"])
        self.assertEqual(payload["count"], 1)

    def test_installer_idempotent_and_uninstall(self) -> None:
        ag_cfg = self.root / "mcp_config.json"
        cx_cfg = self.root / "config.toml"
        cx_cfg.write_text('model = "gpt-6.3-astra"\n', encoding="utf-8")

        install_antigravity(ag_cfg, self.root)
        install_antigravity(ag_cfg, self.root)
        parsed = json.loads(ag_cfg.read_text(encoding="utf-8"))
        self.assertIn("omnibrain", parsed["mcpServers"])

        install_codex(cx_cfg, self.root)
        install_codex(cx_cfg, self.root)
        toml_text = cx_cfg.read_text(encoding="utf-8")
        self.assertEqual(toml_text.count("[mcp_servers.omnibrain]"), 1)
        self.assertIn('model = "gpt-6.3-astra"', toml_text)

        uninstall_antigravity(ag_cfg)
        self.assertNotIn("omnibrain", json.loads(ag_cfg.read_text(encoding="utf-8"))["mcpServers"])
        uninstall_codex(cx_cfg)
        self.assertNotIn("[mcp_servers.omnibrain]", cx_cfg.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
