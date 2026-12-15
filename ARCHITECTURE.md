# Mnemik — Architecture (v2.1.0)

## Design Principles
1. **Zero-Idle Event-Driven Execution:** No background daemons, polling loops, or scheduled LLM jobs. Runs exclusively on MCP calls, `PreInvocation` (`invocationNum == 0`), and `Stop` (`fullyIdle == true`) boundaries.
2. **Zero Context Bloat:** Exposes only 5 lean MCP tools; automatic recall is gated by strict character budget (`max_inject_chars = 1200`), trivial-prompt filtering, and per-conversation deduplication.
3. **Two-Way Obsidian Vault:** SQLite FTS5 mirrors cleanly to `~/.mnemik/vault/` (YAML frontmatter, `[[wikilinks]]`, `00-Dashboard.md`, project hubs, `.obsidian/` graph config). User additions, edits, and deletions in Obsidian sync back to SQLite incrementally via SHA-1 hash checks with 0 LLM tokens.
4. **Zero External Dependencies:** Pure Python 3.11+ stdlib (`sqlite3` FTS5, `json`, `urllib`, `pathlib`).
5. **Strict Data Isolation:** Source code lives in git; personal data (`memory.sqlite3`, `vault/`, `notes/`, `config.json`) lives strictly in `~/.mnemik/` (`MNEMIK_HOME`).
6. **Stale Protection:** Supports `status` (`active`/`superseded`/`archived`), `supersedes`, `forget`, and deleted-Obsidian-note pruning.

## Module Layout
- `mnemik/config.py`: Private data path management (`~/.mnemik`), auto-recall budget settings, and auto-discovery of local AI client stores.
- `mnemik/textnorm.py`: Turkish/English diacritic folding, conservative suffix stemming, and safe FTS5 MATCH query builder.
- `mnemik/store.py`: SQLite WAL + FTS5 storage (`memories`, `history_items` with query-centered FTS5 `snippet()`), archive/pruning, and vault mirroring.
- `mnemik/vault.py`: Two-way Obsidian Vault engine (folder bootstrap, `.obsidian/` graph presets, `[[wikilinks]]`, `00-Dashboard.md`, `obsidian.json` registration, hash-gated reverse sync + deletion archiving).
- `mnemik/hooks.py`: Zero-idle Antigravity lifecycle hooks (`PreInvocation` smart recall + dedup; `Stop` fast single-conversation sync + explicit `#remember`/`#rule`/`#hatirla`/`#kural` capture).
- `mnemik/hook_entry.py`: Cross-platform zero-env entry point invoked by `~/.gemini/config/hooks.json`.
- `mnemik/indexer.py`: Zero-token read-only miners for Antigravity, Codex, single-conversation incremental updates, project docs, and Obsidian Vault sync.
- `mnemik/takeout.py`: Stdlib-only incremental Google Takeout parser (TR/EN JSON, HTML, ZIP) with 6+ hour time-gap topic segmentation, high-signal Search clustering, secret redaction, and 30-40 KB compressed digest generation (`mnemik import-takeout`).
- `mnemik/bg_agent.py`: Local HTTP+JSON client for spawning and monitoring background Antigravity conversations.
- `mnemik/mcp_server.py`: Pure-stdlib JSON-RPC 2.0 MCP stdio server.
- `mnemik/installer.py`: Idempotent, backup-first installer/uninstaller and status inspector for MCP configs, Antigravity `hooks.json`, Obsidian registry, and compact global rules (`GEMINI.md`, `AGENTS.md`, `CLAUDE.md`).
- `mnemik/cli.py`: CLI entry point (`python -m mnemik ...` or `mnemik ...`).
- `tests/test_mnemik.py`: Automated unit and integration tests.
