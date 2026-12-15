"""Command-line interface for Mnemik."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .hooks import run_hook_cli
from .indexer import sync_all
from .installer import (
    inspect_install_status,
    install_clients,
    install_obsidian_vault,
    uninstall_antigravity,
    uninstall_antigravity_hooks,
    uninstall_claude,
    uninstall_codex,
    uninstall_memory_rule,
)
from .mcp_server import MnemikMCPServer
from .store import BrainStore
from .takeout import import_takeout_path
from .vault import export_all_memories_to_vault, sync_vault_to_store


def _print_json(data: object) -> None:
    sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mnemik",
        description="Zero-idle, zero-bloat local memory, two-way Obsidian Vault, and multi-agent context engine.",
    )
    parser.add_argument("--version", action="version", version=f"mnemik {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync", help="Incrementally index Antigravity, Codex, project docs, and Obsidian Vault.")
    sub.add_parser("doctor", help="Inspect health, registrations, rule budget, and discovered sources.")
    sub.add_parser("mcp", help="Run JSON-RPC 2.0 MCP stdio server.")

    p_search = sub.add_parser("search", help="Search curated memories and decisions.")
    p_search.add_argument("query", nargs="*", help="Search query")
    p_search.add_argument("--kind", default="", help="rule | decision | fix | project | note")
    p_search.add_argument("--project", default="", help="Project filter")
    p_search.add_argument("--limit", type=int, default=8)
    p_search.add_argument("--include-retired", action="store_true")

    p_list = sub.add_parser("list", help="List stored memories.")
    p_list.add_argument("--kind", default="", help="rule | decision | fix | project | note")
    p_list.add_argument("--project", default="", help="Project filter")
    p_list.add_argument("--status", default="active", choices=["active", "superseded", "archived", "all"])
    p_list.add_argument("--limit", type=int, default=30)

    p_forget = sub.add_parser("forget", help="Archive a memory record by ID.")
    p_forget.add_argument("id", help="Memory record ID to archive")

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

    p_inst = sub.add_parser("install", help="Install global MCP server, zero-idle hooks, rules, and Obsidian Vault.")
    p_inst.add_argument(
        "--clients",
        nargs="+",
        default=["antigravity", "codex"],
        choices=["antigravity", "codex", "claude"],
    )
    p_inst.add_argument("--no-hooks", action="store_true", help="Skip Antigravity lifecycle hooks installation.")
    p_inst.add_argument("--no-obsidian", action="store_true", help="Skip Obsidian Vault registration.")
    p_inst.add_argument("--rules", action="store_true", help="Install compact Mnemik protocol into client instruction files.")

    p_uninst = sub.add_parser("uninstall", help="Remove global MCP server, hooks, and rules from AI clients.")
    p_uninst.add_argument(
        "--clients",
        nargs="+",
        default=["antigravity", "codex"],
        choices=["antigravity", "codex", "claude"],
    )
    p_uninst.add_argument("--keep-hooks", action="store_true", help="Keep Antigravity lifecycle hooks.")
    p_uninst.add_argument("--keep-rules", action="store_true", help="Keep client global memory rules.")

    p_hook = sub.add_parser("hook", help="Run an Antigravity lifecycle hook reading JSON from stdin.")
    p_hook.add_argument("event", choices=["pre-invocation", "stop"])

    p_vault = sub.add_parser("vault", help="Manage the two-way Obsidian Vault.")
    p_vault.add_argument("action", choices=["sync", "export", "register", "path"])

    p_takeout = sub.add_parser(
        "import-takeout",
        help="Incrementally import Google Takeout (Gemini, AI Mode, Search) into FTS5 history.",
    )
    p_takeout.add_argument("path", help="Directory, JSON, HTML, or ZIP file containing Takeout exports")
    p_takeout.add_argument("--gap-hours", type=float, default=6.0, help="Time-gap threshold in hours to split topics (default: 6.0)")
    p_takeout.add_argument("--digest-dir", default="", help="Optional directory to write 30-40KB compressed digest packets")

    args = parser.parse_args(argv)

    if args.cmd == "mcp":
        MnemikMCPServer().run_stdio()
        return 0

    if args.cmd == "hook":
        return run_hook_cli(args.event)

    cfg = load_config()
    store = BrainStore(cfg.db_path, cfg.notes_dir, cfg.vault_dir)

    if args.cmd == "sync":
        report = sync_all(cfg, store)
        _print_json({"sync": report, "stats": store.stats()})
        return 0

    if args.cmd == "doctor":
        st = store.stats()
        inst = inspect_install_status(cfg.vault_dir)
        warnings: list[str] = []
        if st["active_rules_chars"] > 8000:
            warnings.append(
                f"Active rules total {st['active_rules_chars']} chars (>8000). Retire stale rules to avoid context bloat."
            )
        if not cfg.antigravity_roots and not cfg.codex_roots:
            warnings.append("No Antigravity or Codex history directories discovered.")
        if not any((inst["antigravity_mcp"], inst["codex_mcp"], inst["claude_mcp"])):
            warnings.append("No AI client MCP registration detected. Run `python -m mnemik install`.")
        _print_json({
            "version": __version__,
            "home": str(cfg.home),
            "config": cfg.to_dict(),
            "registrations": inst,
            "stats": st,
            "warnings": warnings,
            "healthy": len(warnings) == 0,
        })
        return 0

    if args.cmd == "search":
        sync_vault_to_store(store, cfg.vault_dir)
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

    if args.cmd == "list":
        status_filter = "" if args.status == "all" else args.status
        rows = store.list_memories(status=status_filter, kind=args.kind, project=args.project, limit=args.limit)
        _print_json({"count": len(rows), "results": rows})
        return 0

    if args.cmd == "forget":
        rec = store.archive_memory(args.id)
        if not rec:
            _print_json({"archived": False, "error": f"Record not found: {args.id}"})
            return 1
        _print_json({"archived": True, "record": rec})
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
        res = install_clients(
            args.clients,
            with_hooks=not args.no_hooks,
            with_obsidian=not args.no_obsidian,
            with_rules=args.rules,
            vault_dir=cfg.vault_dir,
        )
        export_all_memories_to_vault(store, cfg.vault_dir)
        _print_json({"installed": res})
        return 0

    if args.cmd == "uninstall":
        res = []
        for c in args.clients:
            if c == "antigravity":
                res.append(uninstall_antigravity())
                if not args.keep_hooks:
                    res.append(uninstall_antigravity_hooks())
                if not args.keep_rules:
                    res.append(uninstall_memory_rule("antigravity"))
            elif c == "codex":
                res.append(uninstall_codex())
                if not args.keep_rules:
                    res.append(uninstall_memory_rule("codex"))
            elif c == "claude":
                res.append(uninstall_claude())
                if not args.keep_rules:
                    res.append(uninstall_memory_rule("claude"))
        _print_json({"uninstalled": res})
        return 0

    if args.cmd == "vault":
        if args.action == "path":
            _print_json({"vault_dir": str(cfg.vault_dir)})
        elif args.action == "register":
            _print_json(install_obsidian_vault(cfg.vault_dir))
        elif args.action == "export":
            n = export_all_memories_to_vault(store, cfg.vault_dir)
            _print_json({"exported": n, "vault_dir": str(cfg.vault_dir)})
        elif args.action == "sync":
            rep = sync_vault_to_store(store, cfg.vault_dir)
            _print_json({"vault_sync": rep, "vault_dir": str(cfg.vault_dir)})
        return 0

    if args.cmd == "import-takeout":
        try:
            rep = import_takeout_path(
                store,
                Path(args.path),
                gap_hours=args.gap_hours,
                digest_dir=Path(args.digest_dir) if args.digest_dir else None,
            )
        except FileNotFoundError as exc:
            sys.stderr.write(f"{exc}\n")
            return 1
        _print_json({"takeout": rep, "stats": store.stats()})
        return 0

    return 0
