# Mnemik

[![CI](https://github.com/tufan4/mnemik/actions/workflows/ci.yml/badge.svg)](https://github.com/tufan4/mnemik/actions/workflows/ci.yml)

**Zero-idle, zero-bloat local memory, two-way Obsidian Vault, and multi-agent context engine for AI coding agents.**

Works globally across **Google Antigravity**, **OpenAI Codex**, and **Claude Code** with **0 background daemons**, **0 idle CPU/RAM**, **0 LLM token overhead while indexing**, and automatic event-driven recall. Built with pure Python 3.11+ stdlib and SQLite FTS5.

> 🇹🇷 **Türkçe sürüm / Turkish edition:** [tufan4/mnemik-tr](https://github.com/tufan4/mnemik-tr)

## Why Mnemik?

1. **Zero-Idle, Event-Driven Lifecycle (No Background Loops, No Quota Burn):**
   - Runs **strictly** when you actually talk to an AI (`PreInvocation` once per user prompt with `invocationNum == 0`, and `Stop` when a turn finishes).
   - When you are not messaging an AI, **nothing runs** — 0% CPU, 0 MB RAM, 0 API tokens.
2. **Automatic Smart Recall Without Prompt Bloat:**
   - Local SQLite FTS5 + BM25 search with query-centered snippets injects only relevant, deduplicated context capped at `1,200` chars (~250–300 tokens max).
   - Skips trivial messages (`ok`, `yes`, `tamam`, `devam`) and never injects the same memory twice in a conversation.
   - If nothing matches, injects **0 tokens**.
3. **Two-Way Obsidian Vault (`~/.mnemik/vault`):**
   - Automatically maintains a Graph-View-ready Obsidian Vault with YAML frontmatter, `[[wikilinks]]`, `00-Dashboard.md` (Map of Content), color-coded folders (`01-Rules`, `02-Decisions`, `03-Fixes`, `04-Projects`, `05-Notes`, `06-Inbox`), and auto-generated project hubs.
   - **Write, edit, or delete notes directly in Obsidian:** Mnemik automatically syncs additions/edits into SQLite FTS5 and archives deleted notes on the next prompt (SHA-1 hash-gated, <5 ms, 0 tokens).
4. **Instant Zero-Token `#remember` / `#rule` Capture:**
   - Prefix any prompt note with `#remember`, `#rule`, `#hatirla`, or `#kural` and Mnemik persists it automatically to SQLite + Obsidian on turn completion with 0 LLM tool calls.
5. **Multi-Agent History Discovery & Stale-Proof Tracking:**
   - Incrementally indexes active and archived Antigravity chats, artifacts, GPT Codex sessions, and project docs (`STATE.md`, `ARCHITECTURE.md`, `README.md`) with 0 LLM tokens.
   - Supports `supersedes` and `forget` to retire outdated decisions cleanly across both SQLite and Obsidian.
6. **Private & Local by Design:**
   - Code lives in the repo; all personal data (`memory.sqlite3`, `vault/`, `notes/`, `config.json`) lives strictly in `~/.mnemik/` (`MNEMIK_HOME`).

## Quickstart

**Requirements:** Python 3.11+ (zero pip dependencies). Optional: [Obsidian](https://obsidian.md/) to browse the visual Graph View and Dashboard.

```bash
git clone https://github.com/tufan4/mnemik.git
cd mnemik

# Optional: install `mnemik` CLI command globally (zero external packages)
pip install -e . --no-deps

# 1. Discover and index local conversation history & Obsidian Vault (0 LLM tokens)
python -m mnemik sync

# 2. Register MCP server + zero-idle Antigravity hooks + Obsidian Vault + compact client rules
python -m mnemik install --clients antigravity codex --rules
# Include Claude Code as well: --clients antigravity codex claude --rules

# 3. Verify installation, hooks, Obsidian registration, rules, and index health
python -m mnemik doctor
```

Restart your AI client once to activate the `mnemik` MCP server and lifecycle hooks.

## How Zero-Idle Automation Works

```text
You send a prompt
   └──▶ PreInvocation hook (only invocationNum == 0, ~140ms, 0 LLM tokens)
          ├── SHA-1 hash check on Obsidian Vault (<5ms; imports edits, archives deletions)
          ├── BM25 search over SQLite FTS5 for relevant rules/decisions/history snippets
          ├── Per-conversation deduplication + 1,200-char hard cap
          └── Injects compact recall (or {} if nothing relevant)

AI finishes turn
   └──▶ Stop hook (only when fullyIdle == true, ~130ms, 0 LLM tokens)
          ├── Captures explicit #remember / #rule / #hatirla / #kural tags
          ├── Incrementally indexes ONLY the current conversation & artifacts
          ├── Syncs active workspace docs (STATE.md / ARCHITECTURE.md)
          └── Returns {"decision": "allow"} — zero background processes remain
```

## CLI Reference

```bash
# Incremental zero-token sync (Antigravity, Codex, project docs, Obsidian Vault)
python -m mnemik sync

# Search curated rules, decisions, and bug fixes
python -m mnemik search "deploy" --kind decision

# List or archive memories
python -m mnemik list --kind rule
python -m mnemik forget rule-a1b2c3d4e5

# Search past conversations and artifacts with query-centered FTS5 snippets
python -m mnemik history "authentication"

# Save a persistent decision (mirrors immediately to Obsidian Vault & Dashboard)
python -m mnemik save --kind decision --title "Auth strategy" --body "Use OAuth2 PKCE." --project myapp

# Manage the two-way Obsidian Vault
python -m mnemik vault path
python -m mnemik vault sync
python -m mnemik vault export
python -m mnemik vault register

# Register an external project directory (read-only doc sync)
python -m mnemik add-project "/path/to/project"

# Run full health diagnostics (MCP, hooks, Obsidian, rules, DB stats)
python -m mnemik doctor

# Cleanly remove global MCP registrations, hooks, and rules
python -m mnemik uninstall --clients antigravity codex claude
```

## MCP Tools

| Tool | Purpose |
| :--- | :--- |
| `memory_search` | BM25 search with Turkish/English normalization over active memories and Obsidian notes |
| `memory_save` | Persist a rule, decision, fix, or note with instant Obsidian Vault mirror and `supersedes` support |
| `history_search` | On-demand recall over active/archived chats, artifacts, and project docs with FTS5 snippets |
| `bg_chat` | Spawn (`create`), list (`list`), or inspect (`status`) background Antigravity conversations |
| `brain_sync` | Trigger fast incremental re-index (including Obsidian Vault) and return health stats |

## Testing

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
