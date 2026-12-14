"""Command-line interface for OmniBrain."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .indexer import sync_all
from .installer import install_clients, uninstall_antigravity, uninstall_codex
from .mcp_server import OmniBrainMCPServer
from .store import BrainStore


def _print_json(data: object) -> None:
    sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="omnibrain",
        description="Folderless, zero-bloat local memory and multi-agent history engine.",
    )
    parser.add_argument("--version", action="version", version=f"omnibrain {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync", help="Incrementally index Antigravity, Codex, and registered project docs.")
    sub.add_parser("doctor", help="Inspect health, rule budget, and discovered sources.")
    sub.add_parser("mcp", help="Run JSON-RPC 2.0 MCP stdio server.")

    p_search = sub.add_parser("search", help="Search curated memories and decisions.")
    p_search.add_argument("query", nargs="*", help="Search query")
    p_search.add_argument("--kind", default="", help="rule | decision | fix | project | note")
    p_search.add_argument("--project", default="", help="Project filter")
    p_search.add_argument("--limit", type=int, default=8)
    p_search.add_argument("--include-retired", action="store_true")

    p_hist = sub.add_parser("history", help="Search past Antigravity/Codex conversations and artifacts.")
    p_hist.add_argument("query", nargs="*", help="Search query")
    p_hist.add_argument("--source", default="", help="Source filter")
    p_hist.add_argument("--limit", type=int, default=8)

    p_save = sub.add_parser("save", help="Save a structured memory/rule/decision.")
    p_save.add_argument("--title", required=True)
    p_save.add_argument("--body", required=True)
    p_save.add_argument("--kind", default="note", choices=["rule", "decision", "fix", "project", "note"])
    p_save.add_argument("--project", default="")
    p_save.add_argument("--tags", default="", help="Comma-separated tags")
    p_save.add_argument("--supersedes", default="", help="Old record ID to retire")

    p_proj = sub.add_parser("add-project", help="Register an external project folder (read-only doc sync).")
    p_proj.add_argument("path", help="Absolute or relative path to project directory")

    p_inst = sub.add_parser("install", help="Install global MCP server config for AI clients.")
    p_inst.add_argument(
        "--clients",
        nargs="+",
        default=["antigravity", "codex"],
        choices=["antigravity", "codex", "claude"],
    )

    p_uninst = sub.add_parser("uninstall", help="Remove global MCP server config from AI clients.")
    p_uninst.add_argument(
        "--clients",
        nargs="+",
        default=["antigravity", "codex"],
        choices=["antigravity", "codex"],
    )

    args = parser.parse_args(argv)

    if args.cmd == "mcp":
        OmniBrainMCPServer().run_stdio()
        return 0

    cfg = load_config()
    store = BrainStore(cfg.db_path, cfg.notes_dir)

    if args.cmd == "sync":
        report = sync_all(cfg, store)
        _print_json({"sync": report, "stats": store.stats()})
        return 0

    if args.cmd == "doctor":
        st = store.stats()
        warnings: list[str] = []
        if st["active_rules_chars"] > 8000:
            warnings.append(
                f"Active rules total {st['active_rules_chars']} chars (>8000). Retire stale rules to avoid context bloat."
            )
        if not cfg.antigravity_roots and not cfg.codex_roots:
            warnings.append("No Antigravity or Codex history directories discovered.")
        _print_json({
            "version": __version__,
            "home": str(cfg.home),
            "config": cfg.to_dict(),
            "stats": st,
            "warnings": warnings,
            "healthy": len(warnings) == 0,
        })
        return 0

    if args.cmd == "search":
        q = " ".join(args.query).strip()
        rows = store.search_memories(
            q,
            kind=args.kind,
            project=args.project,
            include_retired=args.include_retired,
            limit=args.limit,
        )
        _print_json({"query": q, "count": len(rows), "results": rows})
        return 0

    if args.cmd == "history":
        q = " ".join(args.query).strip()
        rows = store.search_history(q, source_client=args.source, limit=args.limit)
        _print_json({"query": q, "count": len(rows), "results": rows})
        return 0

    if args.cmd == "save":
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        rec = store.save_memory(
            title=args.title,
            body=args.body,
            kind=args.kind,
            project=args.project,
            tags=tags,
            supersedes=args.supersedes,
        )
        _print_json({"saved": True, "record": rec})
        return 0

    if args.cmd == "add-project":
        p = str(Path(args.path).expanduser().resolve())
        if not Path(p).is_dir():
            sys.stderr.write(f"Directory not found: {p}\n")
            return 1
        if p not in cfg.project_roots:
            cfg.project_roots.append(p)
            cfg.save()
        report = sync_all(cfg, store)
        _print_json({"added": p, "projects_sync": report["projects"]})
        return 0

    if args.cmd == "install":
        res = install_clients(args.clients)
        _print_json({"installed": res})
        return 0

    if args.cmd == "uninstall":
        res = []
        for c in args.clients:
            if c == "antigravity":
                res.append(uninstall_antigravity())
            elif c == "codex":
                res.append(uninstall_codex())
        _print_json({"uninstalled": res})
        return 0

    return 0
