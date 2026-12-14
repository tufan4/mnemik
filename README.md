# OmniBrain

**Zero-idle, zero-bloat local memory, two-way Obsidian Vault, and multi-agent context engine for AI coding agents.**

Works globally across **Google Antigravity**, **OpenAI Codex**, and **Claude Code** with **0 background daemons**, **0 idle CPU/RAM**, **0 LLM token overhead while indexing**, and automatic event-driven recall. Built with pure Python 3.11+ stdlib and SQLite FTS5.

> 🇹🇷 **Türkçe sürüm / Turkish edition:** [tufan4/omni-brain-tr](https://github.com/tufan4/omni-brain-tr)

## Why OmniBrain v2.0?

1. **Zero-Idle, Event-Driven Lifecycle (No Background Loops, No Quota Burn):**
   - Runs **strictly** when you actually talk to an AI (`PreInvocation` once per user prompt with `invocationNum == 0`, and `Stop` when a turn finishes).
   - When you are not messaging an AI, **nothing runs** — 0% CPU, 0 MB RAM, 0 API tokens.
2. **Automatic Smart Recall Without Prompt Bloat:**
   - Local SQLite FTS5 + BM25 search injects only relevant, deduplicated context capped at `1,200` chars (~250–300 tokens max).
   - Skips trivial messages (`ok`, `yes`, `tamam`, `devam`) and never injects the same memory twice in a conversation.
   - If nothing matches, injects **0 tokens**.
3. **Two-Way Obsidian Vault (`~/.omni-brain/vault`):**
   - Automatically maintains a Graph-View-ready Obsidian Vault with YAML frontmatter, `[[wikilinks]]`, `00-Dashboard.md` (Map of Content), color-coded folders (`01-Rules`, `02-Decisions`, `03-Fixes`, `04-Projects`, `05-Notes`, `06-Inbox`), and auto-generated project hubs.
   - **Write or edit any note directly in Obsidian** (`06-Inbox/` or anywhere in the vault) and OmniBrain automatically indexes it into SQLite FTS5 on the next prompt (hash-gated, <5ms, 0 tokens).
4. **Automatic Multi-Agent History Discovery:**
   - Incrementally indexes active and archived local Antigravity conversations, artifacts, GPT Codex sessions, and registered project documentation (`STATE.md`, `ARCHITECTURE.md`, `README.md`) with 0 LLM calls.
5. **Stale-Proof Decision Tracking:**
   - Saved rules, architectural decisions, and bug fixes support `supersedes`, automatically retiring outdated records from default recall and updating their Obsidian notes.
6. **Private & Local by Design:**
   - Code lives in the repo; all personal state, SQLite indexes, and your Obsidian Vault live strictly in `~/.omni-brain/` (`OMNIBRAIN_HOME`).

## Quickstart

**Requirements:** Python 3.11+ (zero pip dependencies). Optional: [Obsidian](https://obsidian.md/) to browse the visual Graph View and Dashboard.

```bash
git clone https://github.com/tufan4/omni-brain.git
cd omni-brain

# 1. Discover and index local conversation history & Obsidian vault (read-only, 0 LLM tokens)
python -m omnibrain sync

# 2. Register MCP server + zero-idle Antigravity hooks + Obsidian vault + compact memory rule
python -m omnibrain install --clients antigravity codex --rules
# Optional: include Claude Code -> --clients antigravity codex claude

# 3. Verify installation, vault, hooks, and index health
python -m omnibrain doctor
```

Restart your AI client once to activate the `omnibrain` MCP server and lifecycle hooks.

## How Zero-Idle Automation Works

```text
You send a prompt
   └──▶ PreInvocation hook (only invocationNum == 0, ~140ms, 0 LLM tokens)
          ├── Hash-checks Obsidian vault for manual edits (<5ms)
          ├── Searches SQLite FTS5 for relevant rules/decisions/history
          ├── Deduplicates per conversation + enforces 1,200-char cap
          └── Injects compact recall (or {} if nothing relevant)

AI finishes turn
   └──▶ Stop hook (only when fullyIdle == true, ~130ms, 0 LLM tokens)
          ├── Incrementally indexes ONLY the current conversation & artifacts
          ├── Syncs active workspace docs (STATE.md / ARCHITECTURE.md)
          └── Returns {"decision": "allow"} — zero background processes remain
```

## CLI Reference

```bash
# Incremental zero-token sync (Antigravity, Codex, project docs, Obsidian vault)
python -m omnibrain sync

# Search curated rules, decisions, and bug fixes
python -m omnibrain search "deploy" --kind decision

# Search past conversations and artifacts across clients
python -m omnibrain history "authentication"

# Save a persistent decision (mirrors immediately to Obsidian Vault & Dashboard)
python -m omnibrain save --kind decision --title "Auth strategy" --body "Use OAuth2 PKCE." --project myapp

# Manage the two-way Obsidian Vault
python -m omnibrain vault path
python -m omnibrain vault sync
python -m omnibrain vault export
python -m omnibrain vault register

# Register an external project directory (read-only doc sync)
python -m omnibrain add-project "/path/to/project"

# Run health diagnostics
python -m omnibrain doctor

# Cleanly remove global MCP registrations and hooks
python -m omnibrain uninstall --clients antigravity codex
```

## MCP Tools

| Tool | Purpose |
| :--- | :--- |
| `memory_search` | BM25 search with Turkish/English normalization over active memories and Obsidian notes |
| `memory_save` | Persist a rule, decision, fix, or note with instant Obsidian Vault mirror and `supersedes` support |
| `history_search` | On-demand recall over active and archived local conversations, artifacts, and project docs |
| `bg_chat` | Spawn (`create`), list (`list`), or inspect (`status`) background conversations |
| `brain_sync` | Trigger fast incremental re-index (including Obsidian vault) and return health stats |

## Testing

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
