# Mnemik 3 · Local memory across agents

[Türkçe](https://github.com/tufan4/mnemik-tr) · [How it works](ARCHITECTURE.md) · [Recovery and troubleshooting](STATE.md) · [MIT](LICENSE)

Record a project decision in Antigravity and look it up in Codex the next day. Mnemik connects selected clients to a shared SQLite index and Markdown vault. You can pick up earlier work without pasting a whole conversation into every new session.

**Mnemik sends no data to its developer.** There is no telemetry, advertising, account sign-in or remote model call in the memory service. It reads local files and returns results to the requesting agent. A cloud agent may send that text to its provider. [See privacy and data boundaries](#privacy).

## 1. Ask an agent to install it

Paste this message into an agent with terminal and file access.

> Install Mnemik from https://github.com/tufan4/mnemik using the agent procedure in the README. Connect every detected supported agent and verify each one. Preserve my settings. Skip optional archives. Report what passed, what could not be verified and which clients need a reload.

For one client, replace “every detected supported agent” with “only Codex”. For a pair, use “only Codex and Antigravity”. Either agent can perform the installation for both. Install just one language edition.

### Agent procedure

1. Check Python 3.11+, SQLite FTS5 and Git. Respect the requested client list. Otherwise use the supported profiles below. A directory can remain after an application has been removed.
2. Clone into a stable user-owned folder. If the checkout exists, verify the remote and preserve local changes. Keep personal data outside Git.
3. Run the commands below from the checkout. For selected clients pass the same `--clients` list to both `install` and `verify`. Use defaults without asking routine setup questions. Respect any required client trust prompts and host permissions.
4. Check `stdio: true`, version, rule and hook fields for each selected profile. If an actual in-client MCP lookup is available, test with a known benign note. State exactly which checks ran.
5. Report the `doctor` summary. Do not import optional archives, initiate chats or upload data without a request.

## 2. Manual installation and verification

```sh
git clone https://github.com/tufan4/mnemik.git
cd mnemik
python -c "import sys,sqlite3; assert sys.version_info >= (3,11); sqlite3.connect(':memory:').execute('CREATE VIRTUAL TABLE t USING fts5(x)')"
python -m mnemik install
python -m mnemik verify
python -m mnemik doctor
```

If needed, substitute `py -3.11` on Windows or `python3` on macOS/Linux. Runtime dependencies are all in the Python standard library. Run commands from the repository. Optionally use `python -m pip install -e .` for a global `mnemik` command in that environment. Keep the checkout and Python environment at their registered paths.

For a **limited installation**, replace the general install and verify commands with these two lines.

```sh
python -m mnemik install --clients codex antigravity
python -m mnemik verify --clients codex antigravity
```

| Client identifier | User configuration | Integration |
|---|---|---|
| `codex` | `~/.codex/config.toml` | MCP, AGENTS.md and local session indexing |
| `antigravity` | `~/.gemini/config/mcp_config.json` | MCP, GEMINI.md, local history, PreInvocation and Stop |
| `claude` | `~/.claude.json` | Claude Code MCP and CLAUDE.md |
| `cursor` | `~/.cursor/mcp.json` | MCP |
| `windsurf` | `~/.codeium/windsurf/mcp_config.json` | MCP for versions using this legacy path |

See the client guides for [Codex](https://developers.openai.com/codex/mcp/), [Claude Code](https://code.claude.com/docs/en/mcp) and [Cursor](https://cursor.com/docs/context/mcp). Profiles using different paths may require manual configuration.

- `--no-rules` skips global instructions. `--no-hooks` skips Antigravity events. `--no-obsidian` skips registration with the Obsidian desktop app. The local Markdown vault still works. These flags leave earlier registrations intact.
- The installer checks and backs up client configuration, adds the managed sections, indexes sources and tests the server. Run the same command later with another client to add it. Existing connections remain.
- `verify` checks the registered interpreter, MCP initialization, tool list and ping. An open application may still have the previous configuration in memory. Reconnect MCP or reopen that client once if it shows old tools. Some clients require enabling the server in their UI.

## 3. Try a handoff

1. Run `python -m mnemik vault path`. Obsidian is optional. If the vault does not appear in its list, open the folder manually.
2. Tell one agent “Remember our Atlas export decision to use CSV” or run the save command below.
3. Ask the other agent “Which export format did we pick for Atlas?” Use a fictional example for this check.
4. Create and save a Markdown note in `06-Inbox`. While a Mnemik server is connected, the watcher checks for changes roughly once per second. The next search can retrieve the updated note.

```sh
python -m mnemik save --kind decision --project Atlas --title "Export format" --body "Use CSV"
python -m mnemik search CSV --project Atlas
python -m mnemik history --source antigravity --limit 2
python -m mnemik usage
```

For “Continue where we left off in Antigravity”, the agent can search short notes and then recent transcript excerpts. Include a project name when several are in progress. Mnemik cannot rewrite a running conversation, guarantee that an agent will call a tool or read messages the host has yet to write to disk.

## 4. Add optional archives

No external data is needed for setup. To add your own exports, give the agent a **local path** and ask it to “Import this folder locally with Mnemik, keep raw data out of chat and report counts only.” Substitute your own paths below.

```sh
python -m mnemik import-takeout "/data/Takeout" --watch
python -m mnemik import-text "/data/transcripts"
python -m mnemik add-project "/data/Atlas"
python -m mnemik history "old idea" --deep
python -m mnemik history "editing" --source google_search
```

| Source | What gets indexed |
|---|---|
| Google Takeout | Gemini Apps, AI Mode and Search. English and Turkish activity JSON/HTML, folders and ZIP files. No account access. `--watch` remembers that location for future local changes. |
| Conversation and media archives | `import-text` indexes UTF-8 TXT, MD, SRT and VTT files once. Rerun after changes. Provide transcripts for audio and video. Images and binary media are ignored. |
| Project | `add-project` registers README, STATE, ARCHITECTURE, AGENTS and GEMINI Markdown files in the project root. |
| Obsidian | Notes in the dedicated vault’s `06-Inbox` become searchable. Keep personal notes out of the generated `00-Dashboard.md`. |

Takeout conversations split after six hours of inactivity. Only recurring or research-oriented Google Search groups enter the index. Other searches stay in your original export. Ordinary history searches exclude these archives. Use `--deep` or a specific `--source` to search them. Pasting entire archives into chat consumes model context.

**Keep independent backups.** The index holds shortened and filtered text. Keep the original media, exports and full conversations elsewhere. Reimporting the same data updates stable IDs. Removing a file does not automatically erase past indexed excerpts.

## Automatic recall gate and per-prompt switch

The `PreInvocation` hook injects notes only when they are statistically relevant: a note must cover at least 35% of the prompt's IDF-weighted concepts (at least 2 distinct concepts) and score at least one standard deviation above the mean of the whole live memory pool. Coincidental one-word overlaps inject nothing.

For original work with no past context, start a prompt with `beyni kullanma` (or `no brain`). Recall is then silent for that **workspace folder and conversation only**, and workspace docs are not indexed, until you send `beyni kullan` (or `brain on`). Other folders and conversations are unaffected.

## Privacy

- Mnemik makes no outbound calls to Google, social platforms, analytics services or its developer. Cloning the repository contacts the Git host.
- Local inputs can include selected Codex and Antigravity histories, discovered older Antigravity profiles, vault notes, supported files in the active Antigravity workspace and paths you register. All agents sharing this store can query the same records. Tiers control retrieval, not access permissions.
- `~/.mnemik` holds readable text, SQLite data, source paths and configuration backups. Backups may contain other services’ secrets. Restrict access and keep the directory out of source control and public folders. Pattern-based redaction can miss secrets.
- Tool results, automatically inserted text, attachments supplied directly to an AI and Obsidian sync are subject to the corresponding services’ policies. Local indexing invokes no model. Text delivered to a model can consume context and quota.

[Retrieval, layers and usage](ARCHITECTURE.md) · [Updates, removal and recovery](STATE.md)
