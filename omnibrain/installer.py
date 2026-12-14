"""Safe, idempotent multi-client MCP installer for Antigravity, GPT Codex, and Claude Code."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _python_exe() -> str:
    return str(Path(sys.executable).resolve())


def _backup(path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        bak = path.with_suffix(path.suffix + ".omnibrain.bak")
        if not bak.exists():
            shutil.copy2(path, bak)


def install_antigravity(config_path: Path | None = None, repo_root: Path | None = None) -> dict[str, Any]:
    """Register omnibrain stdio MCP server in ~/.gemini/config/mcp_config.json."""
    target = config_path or (Path.home() / ".gemini" / "config" / "mcp_config.json")
    root = (repo_root or _repo_root()).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    _backup(target)

    data: dict[str, Any] = {}
    if target.exists():
        raw = target.read_text(encoding="utf-8", errors="replace").strip()
        if raw:
            try:
                data = json.loads(raw)
            except ValueError:
                data = {}

    servers = data.setdefault("mcpServers", {})
    servers["omnibrain"] = {
        "command": _python_exe(),
        "args": ["-m", "omnibrain", "mcp"],
        "env": {
            "PYTHONPATH": str(root),
            "PYTHONUTF8": "1",
        },
    }
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"client": "antigravity", "status": "installed", "path": str(target)}


def uninstall_antigravity(config_path: Path | None = None) -> dict[str, Any]:
    target = config_path or (Path.home() / ".gemini" / "config" / "mcp_config.json")
    if not target.exists():
        return {"client": "antigravity", "status": "not_found", "path": str(target)}
    raw = target.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return {"client": "antigravity", "status": "empty", "path": str(target)}
    data = json.loads(raw)
    removed = bool(data.get("mcpServers", {}).pop("omnibrain", None))
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"client": "antigravity", "status": "removed" if removed else "absent", "path": str(target)}


_CODEX_BLOCK_RE = re.compile(
    r"\n?# BEGIN OMNIBRAIN MCP\n.*?# END OMNIBRAIN MCP\n?",
    re.DOTALL,
)


def _toml_str(val: str) -> str:
    return json.dumps(val)


def install_codex(config_path: Path | None = None, repo_root: Path | None = None) -> dict[str, Any]:
    """Register omnibrain stdio MCP server in ~/.codex/config.toml without disturbing existing settings."""
    target = config_path or (Path.home() / ".codex" / "config.toml")
    root = (repo_root or _repo_root()).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    _backup(target)

    existing = target.read_text(encoding="utf-8", errors="replace") if target.exists() else ""
    cleaned = _CODEX_BLOCK_RE.sub("\n", existing).rstrip()

    block = "\n".join([
        "# BEGIN OMNIBRAIN MCP",
        "[mcp_servers.omnibrain]",
        f"command = {_toml_str(_python_exe())}",
        'args = ["-m", "omnibrain", "mcp"]',
        "",
        "[mcp_servers.omnibrain.env]",
        f"PYTHONPATH = {_toml_str(str(root))}",
        'PYTHONUTF8 = "1"',
        "# END OMNIBRAIN MCP",
    ])
    new_text = (cleaned + "\n\n" + block + "\n") if cleaned else (block + "\n")
    target.write_text(new_text, encoding="utf-8")
    return {"client": "codex", "status": "installed", "path": str(target)}


def uninstall_codex(config_path: Path | None = None) -> dict[str, Any]:
    target = config_path or (Path.home() / ".codex" / "config.toml")
    if not target.exists():
        return {"client": "codex", "status": "not_found", "path": str(target)}
    existing = target.read_text(encoding="utf-8", errors="replace")
    cleaned, count = _CODEX_BLOCK_RE.subn("\n", existing)
    if count:
        target.write_text(cleaned.rstrip() + "\n", encoding="utf-8")
    return {"client": "codex", "status": "removed" if count else "absent", "path": str(target)}


def install_claude(config_path: Path | None = None, repo_root: Path | None = None) -> dict[str, Any]:
    """Register omnibrain stdio MCP server in ~/.claude.json (Claude Code user scope)."""
    target = config_path or (Path.home() / ".claude.json")
    root = (repo_root or _repo_root()).resolve()
    _backup(target)

    data: dict[str, Any] = {}
    if target.exists():
        raw = target.read_text(encoding="utf-8", errors="replace").strip()
        if raw:
            try:
                data = json.loads(raw)
            except ValueError:
                data = {}

    servers = data.setdefault("mcpServers", {})
    servers["omnibrain"] = {
        "command": _python_exe(),
        "args": ["-m", "omnibrain", "mcp"],
        "env": {
            "PYTHONPATH": str(root),
            "PYTHONUTF8": "1",
        },
    }
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"client": "claude", "status": "installed", "path": str(target)}


def install_clients(clients: list[str], repo_root: Path | None = None) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for c in clients:
        cl = c.lower().strip()
        if cl == "antigravity":
            results.append(install_antigravity(repo_root=repo_root))
        elif cl == "codex":
            results.append(install_codex(repo_root=repo_root))
        elif cl == "claude":
            results.append(install_claude(repo_root=repo_root))
    return results
