# OmniBrain — Architecture (v2.0.0)

## Design Principles
1. **Zero-Idle Event-Driven Execution:** No background daemons, polling loops, or scheduled LLM jobs. Runs exclusively on MCP calls, `PreInvocation` (`invocationNum == 0`), and `Stop` (`fullyIdle == true`) boundaries.
2. **Zero Context Bloat:** Exposes only 5 lean MCP tools; automatic recall is gated by strict character budget (`max_inject_chars = 1200`), trivial-prompt filtering, and per-conversation deduplication.
3. **Two-Way Obsidian Vault:** SQLite FTS5 is mirrored cleanly to `~/.omni-brain/vault/` (YAML frontmatter, `[[wikilinks]]`, `00-Dashboard.md`, project hubs, `.obsidian/` graph config). User edits and new notes in Obsidian sync back into SQLite incrementally via SHA-1 hash checks with 0 LLM tokens.
4. **Zero External Dependencies:** Pure Python 3.11+ stdlib (`sqlite3` FTS5, `json`, `urllib`, `pathlib`).
5. **Strict Data Isolation:** Source code lives in the git repository; personal data (`memory.sqlite3`, `vault/`, `notes/`, `config.json`) lives strictly in `~/.omni-brain/` (`OMNIBRAIN_HOME`).
6. **Stale Protection:** Curated records support `status` (`active`/`superseded`/`archived`) and `supersedes` to retire outdated decisions automatically across both SQLite and Obsidian.

## Module Layout
- `omnibrain/config.py`: Private data path management, auto-recall budget settings, and auto-discovery of local AI client history stores.
- `omnibrain/textnorm.py`: Turkish/English diacritic folding, conservative suffix stemming, and safe FTS5 MATCH query builder.
- `omnibrain/store.py`: SQLite WAL + FTS5 storage for `memories` and `history_items`, with vault hash tracking and automatic Obsidian mirroring.
- `omnibrain/vault.py`: Two-way Obsidian Vault engine (folder bootstrap, `.obsidian/` graph presets, `[[wikilinks]]`, `00-Dashboard.md` MOC, `obsidian.json` registration, hash-gated reverse sync).
- `omnibrain/hooks.py`: Zero-idle Antigravity lifecycle hook handlers (`PreInvocation` smart recall + dedup; `Stop` fast single-conversation & vault sync).
- `omnibrain/hook_entry.py`: Cross-platform zero-env entry point invoked by `~/.gemini/config/hooks.json`.
- `omnibrain/indexer.py`: Read-only zero-token miners for Antigravity, Codex, single-conversation incremental updates, project docs, and Obsidian vault sync.
- `omnibrain/bg_agent.py`: Local HTTP+JSON client for spawning and monitoring background conversations.
- `omnibrain/mcp_server.py`: Pure-stdlib JSON-RPC 2.0 MCP stdio server (with fast vault check before `memory_search`).
- `omnibrain/installer.py`: Idempotent, backup-first installer/uninstaller for MCP configs, Antigravity `hooks.json`, Obsidian vault registry, and compact global rules.
- `omnibrain/cli.py`: CLI entry point (`python -m omnibrain ...`).
- `tests/test_omnibrain.py`: Automated unit and integration tests (7 test suites).
