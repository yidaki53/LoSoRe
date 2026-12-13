#!/usr/bin/env python3
"""
MCPFS Bridge Server for Cascade-Zero
Exposes the project filesystem via MCP for online/offline agent transfer.

Usage:
    python3 workflow/mcpfs_server.py                    # stdio transport
    python3 workflow/mcpfs_server.py --transport http   # HTTP on port 8765
    python3 workflow/mcpfs_server.py --read-only        # Read-only mode
"""
import asyncio, json, sys, argparse, hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any

from mcp.server import MCPServer
from mcp.server import stdio as stdio_transport

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
HANDOFF_LOG = PROJECT_ROOT / "workflow" / "handoff_log.jsonl"
DEFAULT_ALLOWED = ["Assets", "blender", "ai-pipeline", "docs", "Tests", "Build", "shared", "workflow"]
READ_ONLY_DIRS = ["Library", "Packages", "ProjectSettings", "UserSettings", "Logs"]


class HandoffLogger:
    def __init__(self, log_path: Path):
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, operation: str, path: str, agent_type: str, details: Dict[str, Any] = None):
        entry = {"timestamp": datetime.now(timezone.utc).isoformat(), "operation": operation,
                 "path": path, "agent_type": agent_type, "details": details or {}}
        with open(self.log_path, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def get_recent(self, count: int = 20) -> List[Dict[str, Any]]:
        if not self.log_path.exists():
            return []
        lines = self.log_path.read_text().strip().split("\n")
        return [json.loads(line) for line in lines[-count:]]


class MCPFSServer:
    def __init__(self, allowed_dirs: List[str], read_only: bool = False):
        self.mcp = MCPServer("cascade-zero-mcpfs")
        self.allowed_dirs = [PROJECT_ROOT / d for d in allowed_dirs if (PROJECT_ROOT / d).exists()]
        self.read_only = read_only
        self.logger = HandoffLogger(HANDOFF_LOG)
        self._register_tools()

    def _is_allowed(self, path: Path, write: bool = False) -> bool:
        path = path.resolve()
        if write and self.read_only:
            return False
        if write:
            for ro in READ_ONLY_DIRS:
                if str(path).startswith(str(PROJECT_ROOT / ro)):
                    return False
        return any(str(path).startswith(str(d)) for d in self.allowed_dirs)

    def _rel(self, path: Path) -> str:
        return str(path.relative_to(PROJECT_ROOT))

    def _register_tools(self):
        @self.mcp.tool()
        def read_file(path: str, agent_type: str = "online") -> str:
            """Read a file from the Cascade-Zero project."""
            full = (PROJECT_ROOT / path).resolve()
            if not self._is_allowed(full):
                return f"ERROR: Access denied to {path}"
            if not full.is_file():
                return f"ERROR: File not found: {path}"
            content = full.read_text(encoding="utf-8", errors="replace")
            self.logger.log("read", path, agent_type, {"size": len(content)})
            return content

        @self.mcp.tool()
        def write_file(path: str, content: str, agent_type: str = "offline") -> str:
            """Write a file to the Cascade-Zero project."""
            full = (PROJECT_ROOT / path).resolve()
            if not self._is_allowed(full, write=True):
                return f"ERROR: Write denied to {path}"
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text(content, encoding="utf-8")
            h = hashlib.sha256(content.encode()).hexdigest()[:16]
            self.logger.log("write", path, agent_type, {"size": len(content), "hash": h})
            return f"OK: Written {path} ({len(content)} bytes, sha256:{h})"

        @self.mcp.tool()
        def list_directory(path: str, agent_type: str = "online") -> str:
            """List directory contents as JSON."""
            full = (PROJECT_ROOT / path).resolve()
            if not self._is_allowed(full) or not full.is_dir():
                return f"ERROR: Directory not accessible: {path}"
            entries = []
            for e in sorted(full.iterdir()):
                entries.append({"name": e.name, "type": "directory" if e.is_dir() else "file",
                    "size": e.stat().st_size if e.is_file() else 0,
                    "modified": datetime.fromtimestamp(e.stat().st_mtime, tz=timezone.utc).isoformat(),
                    "path": self._rel(e)})
            self.logger.log("list", path, agent_type, {"count": len(entries)})
            return json.dumps(entries, indent=2)

        @self.mcp.tool()
        def search_files(pattern: str, agent_type: str = "online") -> str:
            """Search for files matching a glob pattern."""
            matches = []
            for allowed in self.allowed_dirs:
                for m in allowed.rglob(pattern):
                    if m.is_file():
                        matches.append(self._rel(m))
            return json.dumps(sorted(matches), indent=2)

        @self.mcp.tool()
        def get_project_status(agent_type: str = "online") -> str:
            """Get current project status and recent handoffs."""
            status = {"project": "cascade-zero", "timestamp": datetime.now(timezone.utc).isoformat(),
                "milestone": "M0: First Push (complete)", "next_milestone": "M1: Graybox",
                "key_files": {}, "recent_handoffs": self.logger.get_recent(10)}
            for f in ["docs/GAME_DESIGN.md", "ai-pipeline/game_qa.py", "build.sh", "qa_report.json"]:
                p = PROJECT_ROOT / f
                status["key_files"][f] = {"exists": p.exists(), "size": p.stat().st_size if p.exists() else 0}
            return json.dumps(status, indent=2)

        @self.mcp.tool()
        def create_handoff(title: str, summary: str, files: str, next_steps: str, agent_type: str = "online") -> str:
            """Create a structured handoff between agents."""
            hid = hashlib.sha256(f"{title}{datetime.now(timezone.utc).isoformat()}".encode()).hexdigest()[:12]
            handoff = {"id": hid, "timestamp": datetime.now(timezone.utc).isoformat(),
                "from_agent": agent_type, "to_agent": "offline" if agent_type == "online" else "online",
                "title": title, "summary": summary,
                "files": [f.strip() for f in files.split(",") if f.strip()],
                "next_steps": next_steps, "status": "pending"}
            d = PROJECT_ROOT / "workflow" / "handoffs"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{hid}.json").write_text(json.dumps(handoff, indent=2))
            self.logger.log("handoff", hid, agent_type, {"title": title})
            return json.dumps({"id": hid, "status": "created", "message": f"Handoff '{title}' created"})

        @self.mcp.tool()
        def list_handoffs(status: str = "pending", agent_type: str = "online") -> str:
            """List handoffs between agents."""
            d = PROJECT_ROOT / "workflow" / "handoffs"
            if not d.exists():
                return "[]"
            handoffs = []
            for f in sorted(d.glob("*.json")):
                h = json.loads(f.read_text())
                if status == "all" or h.get("status") == status:
                    handoffs.append(h)
            return json.dumps(handoffs, indent=2)

        @self.mcp.tool()
        def complete_handoff(handoff_id: str, result: str, agent_type: str = "offline") -> str:
            """Mark a handoff as completed."""
            f = PROJECT_ROOT / "workflow" / "handoffs" / f"{handoff_id}.json"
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
            """Get SHA256 hash of a file."""
            full = (PROJECT_ROOT / path).resolve()
            if not self._is_allowed(full) or not full.exists():
                return f"ERROR: File not accessible: {path}"
            return hashlib.sha256(full.read_bytes()).hexdigest()

        @self.mcp.tool()
        def get_allowed_dirs() -> str:
            """Get allowed directories for this server."""
            return json.dumps({"allowed": [str(d.relative_to(PROJECT_ROOT)) for d in self.allowed_dirs],
                "read_only": self.read_only, "read_only_dirs": READ_ONLY_DIRS}, indent=2)


def main():
    parser = argparse.ArgumentParser(description="MCPFS Bridge Server for Cascade-Zero")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--read-only", action="store_true")
    parser.add_argument("--allowed-dirs", nargs="*", default=DEFAULT_ALLOWED)
    args = parser.parse_args()

    print(f"MCPFS Bridge: project={PROJECT_ROOT}, transport={args.transport}, read_only={args.read_only}", file=sys.stderr)
    server = MCPFSServer(allowed_dirs=args.allowed_dirs, read_only=args.read_only)

    if args.transport == "stdio":
        asyncio.run(server.mcp.run_stdio_async())
    else:
        asyncio.run(server.mcp.run_streamable_http_async(host="0.0.0.0", port=args.port))


if __name__ == "__main__":
    main()
