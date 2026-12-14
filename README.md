# OmniBrain

**Folderless, zero-bloat local memory and multi-agent context engine for AI coding agents.**

Works globally across **Google Antigravity**, **OpenAI Codex**, and **Claude Code** without locking you into a single workspace folder, requiring external API keys, or running heavy background services. Built with pure Python 3.11+ and SQLite FTS5.

## Core Principles

1. **Workspace-Independent Global Memory:** Runs as a lightweight local MCP server accessible from any project directory — or with no workspace open at all.
2. **Zero Prompt Bloat:** Exposes only 5 focused tools and retrieves context strictly on demand instead of injecting noisy passages into every turn.
3. **Automatic Local History Discovery:** Automatically discovers and incrementally indexes your active and archived local agent conversations, artifacts, and registered project documentation with zero LLM token cost.
4. **Stale-Proof Decision Tracking:** Saved rules, architectural decisions, and bug fixes support `supersedes`, automatically retiring outdated records from default recall.
5. **Asynchronous Background Delegation (`bg_chat`):** Spawn and monitor background conversations natively so heavy tasks stay out of your primary chat.
6. **Private & Local by Design:** All personal state, SQLite indexes, and Markdown mirrors are stored locally in `~/.omni-brain/` (`OMNIBRAIN_HOME`), completely separate from your repositories.

## Quickstart

**Requirements:** Python 3.11+ (zero external packages).

```bash
git clone https://github.com/tufan4/omni-brain.git
cd omni-brain

# 1. Discover and index local conversation history (read-only, 0 LLM tokens)
python -m omnibrain sync

# 2. Register the MCP server globally for your AI clients
python -m omnibrain install --clients antigravity codex
# Optional: include Claude Code -> --clients antigravity codex claude

# 3. Verify installation and index health
python -m omnibrain doctor
```

Restart your AI client once to load the `omnibrain` MCP server.

## CLI Reference

```bash
# Incremental zero-token sync of local history and registered project docs
python -m omnibrain sync

# Search curated rules, decisions, and bug fixes
python -m omnibrain search "deploy" --kind decision

# Search past conversations and artifacts across clients
python -m omnibrain history "authentication"

# Save a persistent decision (optionally retiring an older record)
python -m omnibrain save --kind decision --title "Auth strategy" --body "Use OAuth2 PKCE." --project myapp

# Register an external project directory (read-only doc sync)
python -m omnibrain add-project "/path/to/project"

# Run health diagnostics
python -m omnibrain doctor

# Cleanly remove global MCP registrations
python -m omnibrain uninstall --clients antigravity codex
```

## MCP Tools

| Tool | Purpose |
| :--- | :--- |
| `memory_search` | BM25 search with Turkish/English normalization over active memories and decisions |
| `memory_save` | Persist a rule, decision, fix, or note with Markdown mirror and `supersedes` support |
| `history_search` | On-demand recall over active and archived local conversations, artifacts, and project docs |
| `bg_chat` | Spawn (`create`), list (`list`), or inspect (`status`) background conversations |
| `brain_sync` | Trigger fast incremental re-index and return health statistics |

## Testing

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
