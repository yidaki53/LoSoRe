# Cascade-Zero Workflow: Ruflo + MCPFS

## Overview
This workflow enables transfer of work between **online agents** (cloud-based like Cline, Claude Code) and **offline agents** (local Ollama + Colibri) using the Model Context Protocol (MCP).

## Architecture
```
Online Agent (Cline/Claude) <--MCP--> MCPFS Server <--filesystem--> Cascade-Zero Project
Offline Agent (Ollama/Colibri) <--MCP--> MCPFS Server <--filesystem--> Cascade-Zero Project
```

## Components
- **`mcpfs_server.py`** - MCP filesystem server exposing project files with access control
- **`ruflo-config.json`** - Ruflo multi-agent configuration (3 agents: online-researcher, offline-generator, offline-coder)
- **`run_workflow.sh`** - CLI for managing the workflow

## Quick Start

```bash
cd original-games/cascade-zero

# Run tests
./workflow/run_workflow.sh test

# Start MCPFS server
./workflow/run_workflow.sh start

# Check status
./workflow/run_workflow.sh status

# Create a handoff (online -> offline)
./workflow/run_workflow.sh handoff create "Generate Sector 1 sprites" \
  "Create 10 tile sprites for Rootward sector" \
  "blender/scripts/render_tiles.py,Assets/Sprites/tiles/" \
  "Run visual QA on generated sprites"

# List handoffs
./workflow/run_workflow.sh handoff list

# Complete a handoff (offline -> online)
./workflow/run_workflow.sh handoff complete <handoff_id> "Generated 10 sprites, all passed QA"

# Stop server
./workflow/run_workflow.sh stop
```

## Agent Roles

| Agent | Model | Role | Tools |
|-------|-------|------|-------|
| Online Researcher | Claude Sonnet | Research, design, planning | MCPFS (read), web search, ai-memory |
| Offline Generator | qwen3.8:27b (Ollama) | Asset generation, rendering | MCPFS (full), Blender, Colibri |
| Offline Coder | qwen2.5-coder:14b (Ollama) | Code generation, mechanics | MCPFS (full), Python, Unity CLI |

## Handoff Flow
1. Online agent creates handoff with task definition
2. Offline agent picks up handoff via MCPFS
3. Offline agent executes task using local models
4. Offline agent writes results via MCPFS
5. Offline agent marks handoff complete
6. Online agent reviews results and updates memory

## MCPFS Tools
- `read_file(path)` - Read a project file
- `write_file(path, content)` - Write a project file
- `list_directory(path)` - List directory contents
- `search_files(pattern)` - Search files by glob
- `get_project_status()` - Get project status
- `create_handoff(title, summary, files, next_steps)` - Create handoff
- `list_handoffs(status)` - List handoffs
- `complete_handoff(id, result)` - Complete handoff
- `get_file_hash(path)` - Get file hash
- `get_allowed_dirs()` - Get allowed directories

## Security
- Read-only directories: Library, Packages, ProjectSettings, UserSettings, Logs
- All operations logged to `workflow/handoff_log.jsonl`
- File hashes tracked for integrity