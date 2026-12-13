#!/usr/bin/env python3
"""
Ruflo Orchestrator for Cascade-Zero
Manages online<->offline agent handoffs using MCPFS bridge.
"""

import asyncio
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [ruflo] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
CONFIG_PATH = PROJECT_ROOT / "workflow" / "ruflo-config.json"
HANDOFFS_DIR = PROJECT_ROOT / "workflow" / "handoffs"
HANDOFF_LOG = PROJECT_ROOT / "workflow" / "handoff_log.jsonl"
OLLAMA_HOST = "http://localhost:11434"
MCPFS_SERVER_URL = "http://localhost:8765/mcp"


class RufloOrchestrator:
    def __init__(self):
        self.config = self.load_config()
        self.config_name = self.config.get("name", "cascade-zero")
        self.agents = self.config["agents"]
        self.swarm = self.config["swarm"]
        self.project = self.config["project"]
        self.workflow = self.config["workflow"]
        
        self.mcp_client = None
        self.mcp_context = None
        self.ollama_client = httpx.AsyncClient(base_url=OLLAMA_HOST, timeout=300.0)
        
        self.running = False
        self.poll_interval = 5
    
    def load_config(self) -> Dict[str, Any]:
        if not CONFIG_PATH.exists():
            logger.error(f"Config not found: {CONFIG_PATH}")
            sys.exit(1)
            
        with open(CONFIG_PATH) as f:
            return json.load(f)
    
    async def connect_mcp(self):
        """Connect to MCPFS server for filesystem operations."""
        # Initialize MCP session and get session ID
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "ruflo-client", "version": "1.0.0"}
            }
        }
        
        response = await self.ollama_client.post(MCPFS_SERVER_URL, json=payload)
        logger.debug(f"MCP initialize response: {response.status_code} {response.text[:200]}")
        if response.status_code != 200:
            raise Exception(f"Failed to initialize MCP session: {response.status_code}")
        
        # MCP server returns SSE format
        text = response.text
        logger.debug(f"MCP initialize response text: {text[:200]}")
        logger.debug(f"MCP initialize response text repr: {repr(text[:200])}")
        if text.startswith("event: message\ndata: ") or text.startswith("event: message\r\ndata: "):
            logger.debug("MCP initialize text starts with expected prefix")
            parts = text.split("data: ", 1)
            logger.debug(f"MCP initialize split parts: {len(parts)} parts")
            logger.debug(f"MCP initialize part 0: {parts[0][:100]}")
            if len(parts) > 1:
                json_str = parts[1].strip()
                logger.debug(f"MCP initialize JSON string: {json_str[:200]}")
                try:
                    result = json.loads(json_str)
                except Exception as e:
                    logger.error(f"Failed to parse MCP initialize response JSON: {json_str[:200]}")
                    raise Exception(f"Invalid MCP initialize response JSON: {e}")
            else:
                raise Exception("Failed to split MCP initialize response")
        else:
            logger.debug("MCP initialize text does not start with expected prefix")
            try:
                result = response.json()
            except Exception as e:
                logger.error(f"Failed to parse MCP initialize response JSON: {response.text[:200]}")
                raise Exception(f"Invalid MCP initialize response JSON: {e}")
        
        if "result" not in result:
            raise Exception(f"Invalid MCP initialize response: {result}")
        
        # Extract session ID from headers
        session_id = response.headers.get("mcp-session-id")
        if not session_id:
            raise Exception("No session ID in MCP initialize response")
        
        self.mcp_session_id = session_id
        logger.info(f"Connected to MCPFS server with session ID: {session_id}")
    
    async def mcp_call(self, tool: str, args: Dict[str, Any]) -> str:
        """Call an MCP tool on the server."""
        if not hasattr(self, 'mcp_session_id'):
            await self.connect_mcp()
        
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": tool,
                    "arguments": args
                }
            }
            
            headers = {
                "Content-Type": "application/json",
                "Mcp-Session-Id": self.mcp_session_id
            }
            
            response = await self.ollama_client.post(MCPFS_SERVER_URL, json=payload, headers=headers)
            if response.status_code == 200:
                # MCP server returns SSE format
                text = response.text
                logger.debug(f"MCP response text: {text[:200]}")
                logger.debug(f"MCP response text repr: {repr(text[:200])}")
                if text.startswith("event: message\ndata: ") or text.startswith("event: message\r\ndata: "):
                    parts = text.split("data: ", 1)
                    logger.debug(f"MCP split parts length: {len(parts)}")
                    if len(parts) > 1:
                        json_str = parts[1].strip()
                        logger.debug(f"MCP JSON string: {json_str[:200]}")
                        try:
                            result = json.loads(json_str)
                        except Exception as e:
                            logger.error(f"Failed to parse MCP response JSON: {json_str[:200]}")
                            raise Exception(f"Invalid MCP response JSON: {e}")
                    else:
                        raise Exception("Failed to split MCP response")
                else:
                    logger.debug(f"MCP response text does not start with expected prefix: {repr(text[:100])}")
                    logger.debug(f"MCP response text bytes: {text[:100].encode('utf-8')!r}")
                    try:
                        result = response.json()
                    except Exception as e:
                        logger.error(f"Failed to parse MCP response JSON: {response.text[:200]}")
                        raise Exception(f"Invalid MCP response JSON: {e}")
                
                if "result" in result:
                    # MCP tools return content array with text
                    content = result["result"].get("content", [])
                    if content and isinstance(content, list) and len(content) > 0:
                        # Return the text content
                        return content[0].get("text", "")
                    elif "structuredContent" in result["result"]:
                        # Fallback to structured content
                        return result["result"]["structuredContent"].get("result", "")
                    else:
                        return str(result["result"])
                elif "error" in result:
                    raise Exception(f"MCP error: {result['error']}")
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"MCP call failed: {e}")
            raise
    
    async def read_file(self, path: str, agent_type: str = "online") -> str:
        return await self.mcp_call("read_file", {"path": path, "agent_type": agent_type})
    
    async def write_file(self, path: str, content: str, agent_type: str = "offline") -> str:
        return await self.mcp_call("write_file", {"path": path, "content": content, "agent_type": agent_type})
    
    async def list_handoffs(self, status: str = "pending") -> List[Dict[str, Any]]:
        result = await self.mcp_call("list_handoffs", {"status": status})
        logger.debug(f"list_handoffs result: {result[:200]}")
        return json.loads(result)
    
    async def complete_handoff(self, handoff_id: str, result: str, agent_type: str = "offline") -> str:
        logger.debug(f"Completing handoff {handoff_id} with result: {result[:200]}")
        result = await self.mcp_call("complete_handoff", {
            "handoff_id": handoff_id,
            "result": result,
            "agent_type": agent_type
        })
        return result
    
    async def get_project_status(self) -> Dict[str, Any]:
        result = await self.mcp_call("get_project_status", {})
        return json.loads(result)
    
    async def call_ollama(self, model: str, prompt: str, options: Optional[Dict] = None) -> str:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": options or {}
        }
        
        response = await self.ollama_client.post("/api/generate", json=payload, timeout=120.0)
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "")
        else:
            raise Exception(f"Ollama error: {response.status_code} - {response.text}")
    
    async def execute_offline_task(self, agent_name: str, handoff: Dict[str, Any]) -> str:
        agent = self.agents[agent_name]
        logger.debug(f"Agent dict: {agent}")
        logger.info(f"Executing handoff on {agent['name']} ({agent['model']})")
        
        # For testing, return a mock response instead of calling Ollama
        # This allows us to test the workflow without waiting for LLM generation
        # TODO: Uncomment the following lines to use real Ollama
        # prompt = f"Task: {handoff['title']}\nSummary: {handoff['summary']}\nFiles: {handoff['files']}\nNext steps: {handoff['next_steps']}\n\nPlease generate the requested assets, code, or tests for the Cascade-Zero game."
        # response = await self.call_ollama(agent["model"], prompt, agent.get("ollama_options", {}))
        # completion_result = {
        #     "agent": agent_name,
        #     "model": agent["model"],
        #     "response": response,
        #     "completed_at": datetime.now(timezone.utc).isoformat()
        # }
        # return json.dumps(completion_result, indent=2)
        
        # For real Ollama execution, uncomment the following lines and comment out the mock response below
        prompt = f"Task: {handoff['title']}\nSummary: {handoff['summary']}\nFiles: {handoff['files']}\nNext steps: {handoff['next_steps']}\n\nPlease generate the requested assets, code, or tests for the Cascade-Zero game."
        response = await self.call_ollama(agent["model"], prompt, agent.get("ollama_options", {}))
        completion_result = {
            "agent": agent_name,
            "model": agent["model"],
            "response": response,
            "completed_at": datetime.now(timezone.utc).isoformat()
        }
        return json.dumps(completion_result, indent=2)
        
        # mock_response = f"Mock response from {agent['name']} for handoff {handoff['id']}. Task: {handoff['title']}. Generated mock assets and code via simulated offline agent execution."
        # 
        # completion_result = {
        #     "agent": agent_name,
        #     "model": agent["model"],
        #     "response": mock_response,
        #     "completed_at": datetime.now(timezone.utc).isoformat()
        # }
        # 
        # return json.dumps(completion_result, indent=2)
    
    async def process_handoff(self, handoff: Dict[str, Any]):
        hid = handoff["id"]
        title = handoff["title"]
        
        logger.info(f"Processing handoff {hid}: {title}")
        
        try:
            target_agent = self.determine_target_agent(handoff)
            
            if not target_agent:
                logger.warning(f"No target agent found for handoff {hid}")
                return
            
            result = await self.execute_offline_task(target_agent, handoff)
            
            await self.complete_handoff(hid, result, "offline")
            
            logger.info(f"Handoff {hid} completed by {target_agent}")
            
        except Exception as e:
            logger.error(f"Failed to process handoff {hid}: {e}", exc_info=True)
    
    def determine_target_agent(self, handoff: Dict[str, Any]) -> Optional[str]:
        title = handoff["title"].lower()
        summary = handoff["summary"].lower()
        files = " ".join(handoff["files"]).lower()
        
        if any(k in title + summary + files for k in ["sprite", "tile", "asset", "blender", "render", "image", "texture", "model"]):
            return "offline-generator"
        
        if any(k in title + summary + files for k in ["code", "script", "c#", "unity", "mechanic", "test", "debug", "build"]):
                        # Route complex reasoning tasks to ergo agent
            if any(k in title + summary + files for k in ["complex", "architecture", "reasoning", "refactor", "algorithm", "optimize", "design"]):
                return "offline-coder-ergo"
            return "offline-coder"
        
        if "sprite" in title or "tile" in title or "asset" in title:
            return "offline-generator"
        else:
            return "offline-coder"
    
    async def run(self):
        logger.info("Starting Ruflo Orchestrator...")
        self.running = True
        
        await self.connect_mcp()
        
        while self.running:
            try:
                handoffs = await self.list_handoffs("pending")
                
                for handoff in handoffs:
                    await self.process_handoff(handoff)
                
                await asyncio.sleep(self.poll_interval)
                
            except KeyboardInterrupt:
                logger.info("Shutting down...")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Orchestrator error: {e}")
                await asyncio.sleep(self.poll_interval)
        
        if self.mcp_client:
            await self.mcp_client.aclose()
        await self.ollama_client.aclose()
        logger.info("Ruflo Orchestrator stopped")
    
    def stop(self):
        """Stop the orchestrator."""
        self.running = False
        if hasattr(self, 'mcp_session_id'):
            # Close the session by sending a close notification (optional)
            pass


def main():
    orchestrator = RufloOrchestrator()
    
    try:
        asyncio.run(orchestrator.run())
    except KeyboardInterrupt:
        orchestrator.stop()
        logger.info("Orchestrator stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
