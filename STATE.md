# Updates, removal and recovery

[Installation](README.md) · [Data flow and limits](ARCHITECTURE.md)

## Upgrade

1. Find the data folder and client registrations with `python -m mnemik doctor`. Refresh today's SQLite copy with `python -m mnemik backup`. Back up private notes, settings and original exports separately.
2. Run `git status --short` in the checkout. Protect local edits. On a clean checkout use `git pull --ff-only`.
3. If you installed an editable package, run `python -m pip install -e .` in the same environment. Repeat `install` and `verify` with the same client selection.
4. Reconnect open applications. Version 3 exposes `memory_save`, `memory_search`, `history_search` and `brain_sync`. The previous `bg_chat` tool was removed. A stale tool list can remain visible until reconnection.

## When you ask to delete the brain

For “delete the brain”, the agent should ask why, explain the affected files and wait for separate approval. Cancel by withholding confirmation. For performance concerns you can turn off `watch` or `auto_recall` instead.

| Preview | Effect after confirmation |
|---|---|
| `python -m mnemik uninstall --clients codex` | Disconnect just Codex and keep the shared store. |
| `python -m mnemik uninstall` | Remove managed registrations. Keep the database, notes and backups in place. |
| `python -m mnemik uninstall --retire` | Disconnect all managed clients and move the standard `~/.mnemik` folder to the recovery location in the preview. |

**Preview makes no removals.** Review `change` for affected configuration files, `disconnect` for registrations, `home_contents` for items moving and `recoverable_at` for the destination. A file created by Mnemik may be removed if it was never changed. After separate user approval, append `--reason "short reason" --confirm CODE` to the same command. Replace CODE with the current preview’s `confirmation` value. Avoid sensitive information in shell history.

Run full retirement from a separate terminal. Close connected hosts and watchers first. If a temporary `--bridge` watcher is active, set `"watch": false` in `config.json` and wait for it to exit. Preview again. An active lock, a modified managed section or a damaged backup can block removal.

### What stays behind?

- `installation.json` and `restore/` track managed configuration. Unchanged files revert to the original bytes. If other settings changed, only recognized sections are removed. Review manual edits to Mnemik blocks. Never replace invalid JSON or TOML with an empty file.
- During migration from 2.x, recognized old blocks are detached. A matching `.mnemik.bak` can supply the baseline. Missing historical backups, host internals and information already sent to a model cannot be reconstructed or recalled.
- Retirement is recoverable. The recovery directory stays intact. External vaults, original chats, Takeout exports, the checkout and Python installation stay in place. For custom `MNEMIK_HOME` paths use disconnection only. If you installed the package separately, you may run `python -m pip uninstall mnemik` after disconnecting.
- Disconnecting a client keeps its previously indexed information. If another agent still runs the watcher, remove unwanted paths from `codex_roots` or `antigravity_roots` too.

## Recover from backup

`backups/` rotates across three UTC-day slots. SQLite copies are checked with `PRAGMA quick_check`. Days with no running watcher may have no snapshot. A second copy on the same drive cannot protect against loss of the drive.

1. Close every agent and watcher. Make a separate copy of the current data directory.
2. To undo full retirement, restore the recovery folder to its former name only if that target does not exist. Never overwrite a live vault.
3. To recover only SQLite, move the current `memory.sqlite3` and any matching `-wal` and `-shm` files aside together. Copy the verified snapshot into place as `memory.sqlite3`. Compare notes from the same date before syncing.
4. Run `install` again if needed. Check `doctor`, `verify` and a known search.

## Troubleshooting

- **Missing recent conversation.** Wait for the application to save it. Run `python -m mnemik sync` and select the right source. For archives add `--deep`.
- **Watcher appears stale.** Inspect `watch_heartbeat_utc` and `last_watch_error` in `doctor`. A healthy registration alone cannot prove the running application reloaded it.
- **Server fails to start.** Check `python -m mnemik --version` in the same environment. Reinstall for a moved checkout or interpreter. Isolate the client with `verify --clients codex`.
- **Development check.** Run `python -m unittest discover -s tests -v` for temporary-profile installation, rollback, offline operation, retrieval and sync tests.
