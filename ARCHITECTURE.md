# OmniBrain — Architecture

## Design Principles
1. **Folderless Global Access:** Runs as a global stdio MCP server so agents can query or persist context from any workspace or without any workspace.
2. **Zero Context Bloat:** Exposes only 5 focused tools; never injects bulk unsolicited text on every turn.
3. **Zero External Dependencies:** Pure Python 3.11+ stdlib (`sqlite3` FTS5, `json`, `urllib`, `pathlib`).
4. **Strict Data Isolation:** Code lives in the git repository; personal data (`memory.sqlite3`, `notes/`, `config.json`) lives strictly in `~/.omni-brain/` (`OMNIBRAIN_HOME`).
5. **Stale Protection:** Curated records support `status` (`active`/`superseded`/`archived`) and `supersedes` to retire outdated decisions automatically.

## Module Layout
- `omnibrain/config.py`: Private data path management and automatic discovery of local AI client history stores.
- `omnibrain/textnorm.py`: Turkish/English diacritic folding, conservative suffix stemming, and safe FTS5 MATCH query builder.
- `omnibrain/store.py`: SQLite WAL + FTS5 storage for `memories` (with Markdown mirror) and `history_items`.
- `omnibrain/indexer.py`: Read-only zero-token miners for local conversation databases, transcripts, artifacts, and registered project documentation.
- `omnibrain/bg_agent.py`: Local HTTP+JSON client for spawning and monitoring background conversations.
- `omnibrain/mcp_server.py`: Pure-stdlib JSON-RPC 2.0 MCP stdio server.
- `omnibrain/installer.py`: Idempotent, backup-first installer/uninstaller for supported AI clients.
- `omnibrain/cli.py`: CLI entry point (`python -m omnibrain ...`).
- `tests/test_omnibrain.py`: Automated unit and integration tests.
