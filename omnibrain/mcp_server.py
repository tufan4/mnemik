"""Pure-stdlib JSON-RPC 2.0 MCP Stdio Server (5 ultra-lean tools, zero context bloat)."""

from __future__ import annotations

import json
import sys
from typing import Any

from . import __version__
from .bg_agent import create_background_chat, get_background_chat, list_background_chats
from .config import load_config
from .indexer import sync_all
from .store import BrainStore
from .vault import sync_vault_to_store

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "name": "memory_search",
        "description": (
            "Search persistent personal memories, rules, architectural decisions, and bug fixes. "
            "Automatically excludes superseded/archived entries."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query (Turkish or English)."},
                "kind": {
                    "type": "string",
                    "description": "Optional filter: rule | decision | fix | project | note",
                },
                "project": {"type": "string", "description": "Optional exact project name filter."},
                "limit": {"type": "integer", "description": "Max results (default 6)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "memory_save",
        "description": (
            "Save a concise persistent rule, architectural decision, bug fix, or project note. "
            "Pass supersedes=<old_id> to retire an outdated record."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short clear title."},
                "body": {"type": "string", "description": "Concise factual content."},
                "kind": {
                    "type": "string",
                    "description": "rule | decision | fix | project | note (default: note)",
                },
                "project": {"type": "string", "description": "Optional project name."},
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional keywords.",
                },
                "supersedes": {
                    "type": "string",
                    "description": "Optional ID of an older memory this record replaces.",
                },
            },
            "required": ["title", "body"],
        },
    },
    {
        "name": "history_search",
        "description": (
            "Search past AI client conversations (active and archived), generated artifacts, "
            "and registered project documentation on demand."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Topic, project, or keyword to find."},
                "source_client": {
                    "type": "string",
                    "description": "Optional filter: antigravity | codex | project_doc",
                },
                "limit": {"type": "integer", "description": "Max results (default 6)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "bg_chat",
        "description": (
            "Spawn, list, or check status of background Antigravity conversations so heavy tasks "
            "run asynchronously while keeping the active conversation clean."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["create", "list", "status"],
                    "description": "Operation to perform.",
                },
                "prompt": {"type": "string", "description": "Initial prompt (required for action=create)."},
                "title": {"type": "string", "description": "Optional title (for action=create)."},
                "model": {"type": "string", "description": "Model alias: flash_lite | flash | pro (default: flash)."},
                "conversation_id": {"type": "string", "description": "Conversation ID (required for action=status)."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "brain_sync",
        "description": (
            "Run a fast zero-token incremental re-index of local Antigravity/Codex history and "
            "return health stats (memory counts, rule budget, indexed conversations)."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
]


class OmniBrainMCPServer:
    """Minimal, rock-solid JSON-RPC 2.0 MCP server over stdio."""

    def __init__(self) -> None:
        self.cfg = load_config()
        self.store = BrainStore(self.cfg.db_path, self.cfg.notes_dir, self.cfg.vault_dir)

    def handle_tool_call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "memory_search":
            sync_vault_to_store(self.store, self.cfg.vault_dir)
            rows = self.store.search_memories(
                str(args.get("query", "")),
                kind=str(args.get("kind", "")),
                project=str(args.get("project", "")),
                limit=int(args.get("limit", 6)),
            )
            return {"count": len(rows), "results": rows}

        if name == "memory_save":
            rec = self.store.save_memory(
                title=str(args.get("title", "")).strip(),
                body=str(args.get("body", "")).strip(),
                kind=str(args.get("kind", "note")),
                project=str(args.get("project", "")),
                tags=args.get("tags") if isinstance(args.get("tags"), list) else [],
                supersedes=str(args.get("supersedes", "")),
            )
            return {"saved": True, "record": rec}

        if name == "history_search":
            rows = self.store.search_history(
                str(args.get("query", "")),
                source_client=str(args.get("source_client", "")),
                limit=int(args.get("limit", 6)),
            )
            return {"count": len(rows), "results": rows}

        if name == "bg_chat":
            action = str(args.get("action", "")).strip().lower()
            if action == "create":
                prompt = str(args.get("prompt", "")).strip()
                if not prompt:
                    return {"ok": False, "error": "prompt is required for action=create"}
                return create_background_chat(
                    prompt,
                    title=str(args.get("title", "")),
                    model=str(args.get("model", "flash")),
                )
            if action == "list":
                return list_background_chats()
            if action == "status":
                cid = str(args.get("conversation_id", "")).strip()
                if not cid:
                    return {"ok": False, "error": "conversation_id is required for action=status"}
                return get_background_chat(cid)
            return {"ok": False, "error": f"Unknown bg_chat action: {action}"}

        if name == "brain_sync":
            self.cfg = load_config(self.cfg.home)
            sync_report = sync_all(self.cfg, self.store)
            return {"sync": sync_report, "stats": self.store.stats()}

        raise ValueError(f"Unknown tool: {name}")

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any] | None:
        method = req.get("method", "")
        req_id = req.get("id")
        params = req.get("params") or {}

        # Notifications have no id and expect no response
        if req_id is None:
            return None

        if method == "initialize":
            proto = params.get("protocolVersion") or "2024-11-05"
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": proto,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "omnibrain", "version": __version__},
                },
            }

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}

        if method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments") or {}
            try:
                result_obj = self.handle_tool_call(tool_name, tool_args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {"type": "text", "text": json.dumps(result_obj, ensure_ascii=False, indent=2)}
                        ],
                        "isError": False,
                    },
                }
            except Exception as exc:  # noqa: BLE001
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error: {exc}"}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def run_stdio(self) -> None:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except ValueError:
                continue
            resp = self.handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
