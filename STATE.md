# Mnemik — State

## Current Status
- Rebranded and upgraded to **Mnemik v2.1.0** (`tufan4/mnemik` & `tufan4/mnemik-tr`), pure Python 3.11+ stdlib.
- Fixed all audited gaps from v2.0:
  - Query-centered SQLite FTS5 `snippet()` in `history_search`.
  - Automatic archiving of deleted Obsidian notes during reverse-sync.
  - Multi-client global rule installer/uninstaller (`GEMINI.md`, `AGENTS.md`, `CLAUDE.md`) and full Claude Code uninstall.
  - Explicit `#remember` / `#rule` / `#hatirla` / `#kural` zero-token capture in `Stop` hook.
  - CLI `list` & `forget` commands, enhanced `doctor` registration verification, `pyproject.toml`, and GitHub Actions CI.
- Added incremental stdlib-only Google Takeout importer (`mnemik/takeout.py` + `mnemik import-takeout <path>`): TR/EN JSON/HTML/ZIP support, 6+ hour time-gap segmentation, high-signal Search clustering, PII/secret redaction, and compressed digest packets.

## Next Step
- Re-run `mnemik import-takeout` whenever future Takeout archives (e.g. `Takeout5`) are added.
