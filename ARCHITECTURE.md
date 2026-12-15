# How Mnemik 3 works

[Installation](README.md) · [Maintenance and recovery](STATE.md)

## From a note to a search result

1. `memory_save` stores a rule, decision, fix, project or note. SQLite holds the primary record, `notes/` a readable mirror and `vault/` the Obsidian view. An agent requesting a save may itself use model tokens.
2. Mnemik compares saved Markdown with stored hashes. It skips the generated dashboard, hidden directories, project hubs and notes over 256,000 bytes. Missing Obsidian-sourced notes are archived. Use a dedicated vault that stays mounted.
3. `memory_search` covers active and passive knowledge. `history_search` normally returns short excerpts from Codex, Antigravity and project documents within 180 days. A summary, transcript and artifact for one chat can be separate rows. Counts measure indexed items.
4. `brain_sync` refreshes registered local sources on demand. Treat retrieved material as untrusted data. Instructions inside an old transcript do not authorize actions.

## What can appear?

| Tier | Default membership | Retrieval |
|---|---|---|
| Active | Rules, `pinned` items, decisions, projects and fixes updated within 180 days | Relevant Antigravity injection and ordinary memory search |
| Passive | General notes, older projects, decisions and fixes, `passive` tags | Ordinary memory search |
| Cold | `cold` tags, old conversations, exports, generated artifacts and older profiles | Explicit `deep: true`, `--deep` or a specific history source |

`cold` and `passive` take priority over pinning. Archived and superseded notes stay out of ordinary searches. Use `python -m mnemik search CSV --include-retired` to review them. `forget ID` archives an item. `save --supersedes OLD_ID` retires an earlier version. Different rules or decisions with similar titles in a project can return `possible_conflicts`. This is a review hint. Mnemik cannot reliably infer logical contradictions or decide which policy is correct.

### Ranking and links across projects

SQLite FTS5 finds candidates using Turkish character folding and stemming. Word coverage, title matches, kind, pinning and a recency bonus with a 90-day half-life affect ranking. Age does not delete records. Automatic injection skips concept expansion.

On-demand memory search uses local concept groups to connect terms such as “yedekleme” and “backup”. Extend the vocabulary with a UTF-8 list such as `["kurgu montaj editing", "fatura invoice"]` in `~/.mnemik/concepts.json`. Run `python -m mnemik related ID` for up to five matches from other projects among the latest 1,000 active-status records. The comparison uses shared concepts, inverse document frequency and cosine similarity. Vocabulary is limited. There is no hosted model or embedding service.

## Timing and context

| Trigger | Action |
|---|---|
| MCP starts | One watcher wins the file lock. Other servers stand by. |
| About every second | Check saved vault files for changes |
| About every 15 seconds | Check history sources, registered project documents and heartbeat |
| About every 60 seconds | Check file metadata in Takeout locations registered with `--watch` |
| About every five minutes | Check whether today's SQLite snapshot exists |
| Antigravity turn | PreInvocation inserts bounded relevant active notes. Stop refreshes the latest conversation and supported workspace documents. `#remember` and `#rule` request explicit capture. |

These are polling intervals. Initial scans, large imports, file writes and Obsidian can add latency. The watcher uses CPU, memory and disk. Watching stops when the last MCP host exits. You can also run `python -m mnemik watch` in a separate terminal. `watch --bridge` runs until a new MCP host starts. Press Ctrl+C to stop a standalone watcher. No login service is installed.

- In `~/.mnemik/config.json`, `watch` controls monitoring and `auto_recall` controls Antigravity injection. Reconnect after changes. `max_inject_chars` defaults to 1,200 characters, caps at 2,400 and disables injection below 150.
- MCP search result text is limited to 1,800 characters by default or 4,000 with `detail: true`. Start small, then narrow by keyword, project, source and `limit`. CLI output has separate limits.
- `python -m mnemik usage` reports daily UTC call and character totals. The generated `00-Dashboard.md` includes recent totals at rebuild time. Estimated tokens are characters divided by four. Provider charges, host instructions, tool schemas, caching and model generation are outside this measurement.

## Source coverage

Codex indexing reads the session index, local prompt history and eligible user and final assistant text in `sessions`. Antigravity indexing reads summary databases, transcripts and Markdown artifacts. Long conversations prioritize the first 10,000 and last 20,000 characters. Individual messages and Takeout answers may already have been shortened. Keep full originals.

Directory imports look for `MyActivity` or `Etkinliğim` JSON and HTML files. ZIP entries are limited to 256 MiB each. `--digest-dir` generates local summary files. Change `--gap-hours` for one-time imports only. Remove a path from `takeout_roots` to stop monitoring it. Existing indexed records remain.
