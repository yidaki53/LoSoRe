#!/usr/bin/env python3
"""
MCPFS Bridge Server for the Liero reverse-engineering target.

Exposes a scoped view of the LoSoRe repository to online (cloud) and offline
(local Ollama/Colibri) agents over MCP, so they can hand off recovery work the
same way the Cascade-Zero project does.

Adapted from ``original-games/cascade-zero/workflow/mcpfs_server.py`` with three
Liero-specific changes:

1. Project root is ``targets/liero``; the MCP view is rooted at the LoSoRe repo
   so agents can also *read* the shared recovery method docs and evidence.
2. Write access is restricted to the Liero working set (src, docs, tests,
   config, pascal, tools, workflow). Evidence and references are read-only.
3. Extra tools ``get_recovery_status`` / ``get_project_status`` report the
   295-routine ledger from ``recovery.json`` instead of game milestones.

Usage:
    python3 workflow/mcpfs_server.py                    # stdio transport
    python3 workflow/mcpfs_server.py --transport http   # HTTP on port 8766
    python3 workflow/mcpfs_server.py --read-only        # read-only mode
"""

import argparse
import asyncio
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from mcp.server import MCPServer

# LoSoRe repo root: workflow -> liero -> targets -> repo root
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PROJECT_ROOT = REPO_ROOT / "targets" / "liero"
HANDOFF_LOG = PROJECT_ROOT / "workflow" / "handoff_log.jsonl"
HANDOFFS_DIR = PROJECT_ROOT / "workflow" / "handoffs"

# Relative to REPO_ROOT. Writable dirs are the Liero working set; everything
# else that is readable is evidence/reference/tooling and must stay read-only.
WRITABLE_DIRS = [
    "targets/liero/src",
    "targets/liero/docs",
    "targets/liero/tests",
    "targets/liero/config",
    "targets/liero/pascal",
    "targets/liero/tools",
    "targets/liero/workflow",
]

# Readable (but not writable) dirs: the whole target for references, plus the
# shared recovery method/oracle docs, verified-source ledger, navigation graphs,
# toolchain, probe tooling and the frozen original evidence.
READONLY_DIRS = [
    "targets/liero",
    "docs",
    "knowledge",
    "graphify",
    "graphify-out",
    "compilers",
    "tools",
    "engine",
    "extracted/liero",
]

# Never reachable over MCPFS: credentials, caches, VCS, unrelated games/packs.
DENY_DIRS = [
    ".ai-memory",
    ".git",
    ".venv",
    ".github",
    ".lsr",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "mlruns",
    "original-games",
    "corpus",
    "rnl",
    "kraft",
    "PAGE",
    "omnicode",
    "infographic-gen",
    "pascal-games",
    "pascal-games-collection",
    "TurboPascal-Games-Pack",
    "and",
    "such",
    "sources",
    "targets",
]


class HandoffLogger:
    def __init__(self, log_path: Path):
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, operation: str, path: str, agent_type: str, details: Dict[str, Any] | None = None):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "operation": operation,
            "path": path,
            "agent_type": agent_type,
            "details": details or {},
        }
        with open(self.log_path, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def get_recent(self, count: int = 20) -> List[Dict[str, Any]]:
        if not self.log_path.exists():
            return []
        lines = self.log_path.read_text().strip().split("\n")
        return [json.loads(line) for line in lines[-count:] if line.strip()]


class MCPFSServer:
    def __init__(self, read_only: bool = False):
        self.mcp = MCPServer("liero-mcpfs")
        self.read_only = read_only
        self.logger = HandoffLogger(HANDOFF_LOG)
        self._register_tools()

    # ---- path policy -----------------------------------------------------
    def _resolve(self, path: str) -> Path:
        """Resolve a repo-relative path and reject escape attempts."""
        raw = path or "."
        p = (REPO_ROOT / raw).resolve()
        try:
            p.relative_to(REPO_ROOT)
        except ValueError:
            raise PermissionError(f"Path escapes repository root: {path}")
        return p

    def _denied(self, p: Path) -> bool:
        for d in DENY_DIRS:
            if p.is_relative_to(REPO_ROOT / d):
                return True
        return False

    def _readable(self, p: Path) -> bool:
        if self._denied(p):
            return False
        return any(p.is_relative_to(REPO_ROOT / d) for d in READONLY_DIRS + WRITABLE_DIRS)

    def _writable(self, p: Path) -> bool:
        if self._denied(p) or self.read_only:
            return False
        return any(p.is_relative_to(REPO_ROOT / d) for d in WRITABLE_DIRS)

    def _rel(self, p: Path) -> str:
        return str(p.relative_to(REPO_ROOT))

    # ---- recovery ledger helpers ----------------------------------------
    def _recovery_summary(self) -> Dict[str, Any]:
        rp = PROJECT_ROOT / "recovery.json"
        if not rp.exists():
            return {"error": f"missing {rp.name}"}
        data = json.loads(rp.read_text())
        fns = data.get("functions", {})
        counts = dict(Counter(
            (v.get("status", "?") if isinstance(v, dict) else "?") for v in fns.values()
        ))
        return {
            "total_functions": len(fns),
            "status_counts": counts,
            "schema_version": data.get("schema_version"),
        }

    def _function_status(self, name: str) -> Dict[str, Any]:
        rp = PROJECT_ROOT / "recovery.json"
        if not rp.exists():
            return {"error": "recovery.json missing"}
        data = json.loads(rp.read_text())
        fns = data.get("functions", {})
        if name not in fns:
            return {"error": f"unknown function {name}", "known_count": len(fns)}
        entry = fns[name]
        src_name = entry.get("source_file", "")
        return {
            "name": name,
            "status": entry.get("status"),
            "source_file": src_name,
            "source_sha256": entry.get("source_sha256", ""),
            "reviewer": entry.get("reviewer", ""),
            "review_notes": entry.get("review_notes", ""),
            "unrecoverable_reason": entry.get("unrecoverable_reason", ""),
            "verification": entry.get("verification", {}),
            "evidence": {k: len(v) if isinstance(v, list) else v for k, v in entry.get("evidence", {}).items()},
            "inc_exists": bool(src_name) and (PROJECT_ROOT / "src" / src_name).exists(),
            "pas_exists": (PROJECT_ROOT / "src" / f"{name.replace('_', '').lower()}.pas").exists() or False,
        }

    # ---- MCP tools -------------------------------------------------------
    def _register_tools(self):
        @self.mcp.tool()
        def read_file(path: str, agent_type: str = "online") -> str:
            """Read a file from the Liero project or shared recovery docs."""
            try:
                full = self._resolve(path)
            except PermissionError as e:
                return f"ERROR: {e}"
            if not self._readable(full):
                return f"ERROR: Access denied to {path}"
            if not full.is_file():
                return f"ERROR: File not found: {path}"
            content = full.read_text(encoding="utf-8", errors="replace")
            self.logger.log("read", path, agent_type, {"size": len(content)})
            return content

        @self.mcp.tool()
        def write_file(path: str, content: str, agent_type: str = "offline") -> str:
            """Write a file into the Liero working set (src/docs/tests/config/pascal/tools/workflow)."""
            try:
                full = self._resolve(path)
            except PermissionError as e:
                return f"ERROR: {e}"
            if not self._writable(full):
                return f"ERROR: Write denied to {path}"
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text(content, encoding="utf-8")
            h = hashlib.sha256(content.encode()).hexdigest()[:16]
            self.logger.log("write", path, agent_type, {"size": len(content), "hash": h})
            return f"OK: Written {path} ({len(content)} bytes, sha256:{h})"

        @self.mcp.tool()
        def list_directory(path: str, agent_type: str = "online") -> str:
            """List directory contents as JSON."""
            try:
                full = self._resolve(path)
            except PermissionError as e:
                return f"ERROR: {e}"
            if not self._readable(full) or not full.is_dir():
                return f"ERROR: Directory not accessible: {path}"
            entries = []
            for e in sorted(full.iterdir()):
                entries.append({
                    "name": e.name,
                    "type": "directory" if e.is_dir() else "file",
                    "size": e.stat().st_size if e.is_file() else 0,
                    "modified": datetime.fromtimestamp(e.stat().st_mtime, tz=timezone.utc).isoformat(),
                    "path": self._rel(e),
                })
            self.logger.log("list", path, agent_type, {"count": len(entries)})
            return json.dumps(entries, indent=2)

        @self.mcp.tool()
        def search_files(pattern: str, agent_type: str = "online") -> str:
            """Search readable dirs for files matching a glob pattern."""
            matches = []
            seen = set()
            for d in READONLY_DIRS + WRITABLE_DIRS:
                base = REPO_ROOT / d
                if not base.exists():
                    continue
                for m in base.rglob(pattern):
                    if m.is_file() and not self._denied(m):
                        rel = self._rel(m)
                        if rel not in seen:
                            seen.add(rel)
                            matches.append(rel)
            return json.dumps(sorted(matches), indent=2)

        @self.mcp.tool()
        def get_project_status(agent_type: str = "online") -> str:
            """Report Liero recovery progress from the 295-function ledger."""
            status = {
                "project": "liero",
                "kind": "reverse-engineering",
                "compiler": "turbo-pascal-7",
                "language": "pascal",
                "platform": "dos",
                "oracle": "dat-parity / routine-trace-parity",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "recovery": self._recovery_summary(),
                "key_files": {},
                "recent_handoffs": self.logger.get_recent(10),
            }
            for f in [
                "targets/liero/src/liero.pas",
                "targets/liero/recovery.json",
                "targets/liero/functions.json",
                "targets/liero/docs/RECONSTRUCTION.md",
                "knowledge/knowledge.json",
                "docs/RECOVERY_TODO.md",
            ]:
                p = REPO_ROOT / f
                status["key_files"][f] = {"exists": p.exists(), "size": p.stat().st_size if p.exists() else 0}
            return json.dumps(status, indent=2)

        @self.mcp.tool()
        def get_recovery_status(function: str, agent_type: str = "online") -> str:
            """Get the recovery.json entry for a single routine (e.g. FUN_24dd_1190)."""
            return json.dumps(self._function_status(function), indent=2)

        @self.mcp.tool()
        def create_handoff(title: str, summary: str, files: str, next_steps: str, agent_type: str = "online") -> str:
            """Create a structured handoff between agents (files is a CSV list)."""
            hid = hashlib.sha256(f"{title}{datetime.now(timezone.utc).isoformat()}".encode()).hexdigest()[:12]
            handoff = {
                "id": hid,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "from_agent": agent_type,
                "to_agent": "offline" if agent_type == "online" else "online",
                "title": title,
                "summary": summary,
                "files": [f.strip() for f in files.split(",") if f.strip()],
                "next_steps": next_steps,
                "status": "pending",
            }
            HANDOFFS_DIR.mkdir(parents=True, exist_ok=True)
            (HANDOFFS_DIR / f"{hid}.json").write_text(json.dumps(handoff, indent=2))
            self.logger.log("handoff", hid, agent_type, {"title": title})
            return json.dumps({"id": hid, "status": "created", "message": f"Handoff '{title}' created"})

        @self.mcp.tool()
        def list_handoffs(status: str = "pending", agent_type: str = "online") -> str:
            """List handoffs between agents (status: pending|completed|all)."""
            if not HANDOFFS_DIR.exists():
                return "[]"
            handoffs = []
            for f in sorted(HANDOFFS_DIR.glob("*.json")):
                h = json.loads(f.read_text())
                if status == "all" or h.get("status") == status:
                    handoffs.append(h)
            return json.dumps(handoffs, indent=2)

        @self.mcp.tool()
        def complete_handoff(handoff_id: str, result: str, agent_type: str = "offline") -> str:
            """Mark a handoff as completed with its result text."""
            f = HANDOFFS_DIR / f"{handoff_id}.json"
            if not f.exists():
                return f"ERROR: Handoff {handoff_id} not found"
            h = json.loads(f.read_text())
            h["status"] = "completed"
            h["completed_at"] = datetime.now(timezone.utc).isoformat()
            h["result"] = result
            f.write_text(json.dumps(h, indent=2))
            return json.dumps({"status": "completed", "id": handoff_id})

        @self.mcp.tool()
        def get_file_hash(path: str, agent_type: str = "online") -> str:
            """Get the SHA256 hash of a readable file."""
            try:
                full = self._resolve(path)
            except PermissionError as e:
                return f"ERROR: {e}"
            if not self._readable(full) or not full.is_file():
                return f"ERROR: File not accessible: {path}"
            return hashlib.sha256(full.read_bytes()).hexdigest()

        @self.mcp.tool()
        def get_allowed_dirs() -> str:
            """Get the writable and read-only directory policy for this server."""
            return json.dumps({
                "writable": WRITABLE_DIRS,
                "read_only": READONLY_DIRS,
                "denied": DENY_DIRS,
                "read_only_mode": self.read_only,
            }, indent=2)


def main():
    parser = argparse.ArgumentParser(description="MCPFS Bridge Server for the Liero target")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--read-only", action="store_true")
    args = parser.parse_args()

    print(f"MCPFS Bridge: project=liero, root={PROJECT_ROOT}, transport={args.transport}, read_only={args.read_only}", file=sys.stderr)
    server = MCPFSServer(read_only=args.read_only)

    if args.transport == "stdio":
        asyncio.run(server.mcp.run_stdio_async())
    else:
        asyncio.run(server.mcp.run_streamable_http_async(host="0.0.0.0", port=args.port))


if __name__ == "__main__":
    main()
