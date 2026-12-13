#!/usr/bin/env python3
"""
Ruflo Orchestrator for the Liero reverse-engineering target.

Polls the MCPFS handoff directory and dispatches pending handoffs to local
Ollama agents (decompiler/coder) or the deterministic verifier, mirroring the
Cascade-Zero ``ruflo.py`` but adapted for Pascal routine recovery.

Key discipline differences from Cascade-Zero:

* LLM agents produce *proposals* only. Candidates are written to
  ``targets/liero/workflow/proposals/``, never into ``src/`` and never marked
  verified. Promotion stays a separate, oracle-backed step for the online
  researcher (see ``agents.md`` and ``targets/liero/AGENTS.md``).
* The verifier agent runs a deterministic command (``make test-runtime`` by
  default) instead of generating text, and reports return code + tail of output.

Uses the MCP Python SDK's HTTP client and stdlib urllib, so it runs in the
project venv without an ``httpx`` dependency.

Usage:
    python3 targets/liero/workflow/ruflo.py            # poll once per 5s
    python3 targets/liero/workflow/ruflo.py --once      # process pending, then exit
"""

import argparse
import asyncio
import json
import logging
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [ruflo] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("ruflo")

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PROJECT_ROOT = REPO_ROOT / "targets" / "liero"
CONFIG_PATH = PROJECT_ROOT / "workflow" / "ruflo-config.json"
PROPOSALS_DIR = PROJECT_ROOT / "workflow" / "proposals"
OLLAMA_HOST = "http://localhost:11434"
MCPFS_SERVER_URL = "http://localhost:8766/mcp"

READ_CONTEXT_LIMIT = 24000  # bytes of reference material to feed the model


def extract_text(result: Any) -> str:
    """Extract text from an MCP CallToolResult."""
    if getattr(result, "isError", False):
        raise RuntimeError(f"MCP tool error: {result}")
    content = getattr(result, "content", None) or []
    parts = []
    for block in content:
        text = getattr(block, "text", None)
        if text is None:
            dump = getattr(block, "model_dump", None)
            text = dump() if dump else str(block)
        parts.append(text if isinstance(text, str) else str(text))
    return "\n".join(parts)


class RufloOrchestrator:
    def __init__(self):
        self.config = json.loads(CONFIG_PATH.read_text())
        self.agents = self.config["agents"]
        self.poll_interval = 5

    # ---- Ollama (stdlib, no httpx) --------------------------------------
    def _ollama_generate(self, model: str, prompt: str, options: Optional[Dict]) -> str:
        payload = json.dumps({
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": options or {},
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{OLLAMA_HOST}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read()).get("response", "")

    # ---- MCPFS bridge ----------------------------------------------------
    async def _list_pending(self, session: ClientSession):
        result = await session.call_tool("list_handoffs", {"status": "pending", "agent_type": "offline"})
        return json.loads(extract_text(result))

    async def _complete(self, session: ClientSession, handoff_id: str, result: str):
        await session.call_tool("complete_handoff", {
            "handoff_id": handoff_id,
            "result": result,
            "agent_type": "offline",
        })

    async def _read_file(self, session: ClientSession, path: str) -> str:
        result = await session.call_tool("read_file", {"path": path, "agent_type": "offline"})
        return extract_text(result)

    async def _write_proposal(self, session: ClientSession, hid: str, ext: str, content: str) -> str:
        rel = f"targets/liero/workflow/proposals/{hid}.{ext}"
        header = (
            f"(* UNREVIEWED MODEL PROPOSAL for handoff {hid} — {datetime.now(timezone.utc).isoformat()}\n"
            f"   Not promoted to src/ and not verified. Review + oracle-backed parity required. *)\n\n"
        )
        result = await session.call_tool("write_file", {
            "path": rel,
            "content": header + content,
            "agent_type": "offline",
        })
        return extract_text(result)

    # ---- routing ---------------------------------------------------------
    def determine_target_agent(self, handoff: Dict[str, Any]) -> str:
        blob = " ".join([
            handoff.get("title", ""),
            handoff.get("summary", ""),
            " ".join(handoff.get("files", [])),
        ]).lower()

        if any(k in blob for k in ["verify", "verif", "parity", "compile", "build", "test", "probe", "oracle", "accept", "review"]):
            return "offline-verifier"
        if any(k in blob for k in ["decompile", "asm", "assembly", "disassembl", "instruction", "llm4decompile", "candidate"]):
            return "offline-decompiler"
        if any(k in blob for k in ["complex", "architecture", "reasoning", "refactor", "dependency", "mutual", "group"]):
            return "offline-coder-ergo"
        if any(k in blob for k in ["recover", "routine", "pascal", "abi", "contract", "callee", "caller", "signature", "reconstruction", "function"]):
            return "offline-coder"
        return "offline-coder"

    def _routine_name(self, handoff: Dict[str, Any]) -> Optional[str]:
        blob = f"{handoff.get('title','')} {handoff.get('summary','')} " + " ".join(handoff.get("files", []))
        m = re.search(r"FUN_[0-9a-fA-F]{4}_[0-9a-fA-F]{4}", blob)
        return m.group(0) if m else None

    # ---- context building ------------------------------------------------
    async def _build_context(self, session: ClientSession, handoff: Dict[str, Any]) -> str:
        chunks = []
        routine = self._routine_name(handoff)
        if routine:
            result = await session.call_tool("get_recovery_status", {"function": routine, "agent_type": "offline"})
            chunks.append(f"Recovery ledger entry for {routine}:\n{extract_text(result)}")

        for rel in handoff.get("files", [])[:3]:
            rel = rel.strip()
            if not rel:
                continue
            # Only read existing references (asm/decomp/inc/pas under the target).
            text = await self._read_file(session, rel)
            if text.startswith("ERROR:"):
                chunks.append(f"Reference {rel}: {text}")
            else:
                chunks.append(f"Reference {rel}:\n{text[:READ_CONTEXT_LIMIT]}")
        return "\n\n".join(chunks)

    # ---- agents ----------------------------------------------------------
    async def _run_llm_agent(self, session: ClientSession, agent_name: str, handoff: Dict[str, Any]) -> str:
        agent = self.agents[agent_name]
        logger.info("Dispatching handoff %s to %s (%s)", handoff["id"], agent["name"], agent["model"])
        context = await self._build_context(session, handoff)

        routine = self._routine_name(handoff)
        prompt = (
            f"You are the {agent['name']} for the Liero Turbo Pascal 7 reverse-engineering target.\n"
            f"Handoff: {handoff['title']}\n"
            f"Summary: {handoff['summary']}\n"
            f"Files: {', '.join(handoff.get('files', []))}\n"
            f"Next steps: {handoff['next_steps']}\n\n"
            f"Reference material:\n{context or '(none provided)'}\n\n"
            "Produce a Pascal recovery *proposal* (a candidate body for the named routine). "
            "This is a proposal only; do not claim it is verified or promote it. "
            "Preserve the observed 16-bit Turbo Pascal calling convention, register and memory effects."
        )
        response = await asyncio.to_thread(
            self._ollama_generate, agent["model"], prompt, agent.get("ollama_options", {})
        )

        # Persist the proposal under workflow/proposals/, never into src/.
        ext = "inc" if routine else "pas"
        write_result = await self._write_proposal(session, handoff["id"], ext, response)

        return json.dumps({
            "agent": agent_name,
            "model": agent["model"],
            "routine": routine,
            "proposal_file": f"targets/liero/workflow/proposals/{handoff['id']}.{ext}",
            "write_result": write_result,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }, indent=2)

    async def _run_verifier(self, session: ClientSession, handoff: Dict[str, Any]) -> str:
        agent = self.agents["offline-verifier"]
        cmd = agent.get("verify_command") or ["make", "-C", "targets/liero", "test-runtime"]
        logger.info("Running verifier for handoff %s: %s", handoff["id"], " ".join(cmd))

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=REPO_ROOT,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        out, err = await proc.communicate()
        return json.dumps({
            "agent": "offline-verifier",
            "command": cmd,
            "returncode": proc.returncode,
            "stdout_tail": out.decode("utf-8", "replace")[-4000:],
            "stderr_tail": err.decode("utf-8", "replace")[-4000:],
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }, indent=2)

    async def _process_handoff(self, session: ClientSession, handoff: Dict[str, Any]):
        hid = handoff.get("id")
        try:
            agent_name = self.determine_target_agent(handoff)
            if agent_name == "offline-verifier":
                result = await self._run_verifier(session, handoff)
            else:
                result = await self._run_llm_agent(session, agent_name, handoff)
            await self._complete(session, hid, result)
            logger.info("Handoff %s completed by %s", hid, agent_name)
        except Exception as e:
            logger.error("Failed to process handoff %s: %s", hid, e, exc_info=True)

    async def _cycle(self):
        async with streamable_http_client(MCPFS_SERVER_URL) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                handoffs = await self._list_pending(session)
                for handoff in handoffs:
                    await self._process_handoff(session, handoff)

    async def run(self, once: bool = False):
        logger.info("Starting Liero Ruflo Orchestrator (MCPFS %s)...", MCPFS_SERVER_URL)
        while True:
            try:
                await self._cycle()
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error("Orchestrator cycle error: %s", e)
            if once:
                break
            await asyncio.sleep(self.poll_interval)
        logger.info("Liero Ruflo Orchestrator stopped")


def main():
    parser = argparse.ArgumentParser(description="Liero Ruflo Orchestrator")
    parser.add_argument("--once", action="store_true", help="Process pending handoffs once and exit")
    args = parser.parse_args()
    orchestrator = RufloOrchestrator()
    try:
        asyncio.run(orchestrator.run(once=args.once))
    except KeyboardInterrupt:
        logger.info("Stopped by user")


if __name__ == "__main__":
    main()
