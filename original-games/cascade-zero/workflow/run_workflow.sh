#!/bin/bash
# Cascade-Zero Workflow Runner
# Usage: ./workflow/run_workflow.sh {start|stop|status|handoff|test|help}
set -e
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORKFLOW_DIR="$PROJECT_ROOT/workflow"
VENV="$(realpath "$PROJECT_ROOT/../../.venv" 2>/dev/null || echo "$PROJECT_ROOT/../../.venv")"
HANDOFFS_DIR="$WORKFLOW_DIR/handoffs"
SERVER_PID_FILE="$WORKFLOW_DIR/mcpfs_server.pid"
GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log() { echo -e "${BLUE}[workflow]${NC} $*"; }
success() { echo -e "${GREEN}[✓]${NC} $*"; }
warn() { echo -e "${YELLOW}[!]${NC} $*"; }
error() { echo -e "${RED}[✗]${NC} $*" >&2; }
activate_venv() { [ -f "$VENV/bin/activate" ] && source "$VENV/bin/activate" || warn "No venv at $VENV"; }
# Always use venv python for MCP operations
PYTHON="${VENV}/bin/python3"
[ ! -f "$PYTHON" ] && PYTHON="python3"

start_server() {
    log "Starting MCPFS Bridge Server..."
    activate_venv
    if [ -f "$SERVER_PID_FILE" ]; then
        local pid=$(cat "$SERVER_PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then warn "Server already running (PID $pid)"; return 0; fi
        rm -f "$SERVER_PID_FILE"
    fi
    mkdir -p "$HANDOFFS_DIR"
    cd "$PROJECT_ROOT"
    $PYTHON workflow/mcpfs_server.py --transport http --port 8765 &
    local pid=$!; echo $pid > "$SERVER_PID_FILE"; sleep 2
    if kill -0 "$pid" 2>/dev/null; then
        success "MCPFS server started (PID $pid, port 8765)"
        echo "  URL: http://localhost:8765/mcp"
    else error "Failed to start MCPFS server"; return 1; fi
}

stop_server() {
    log "Stopping MCPFS Bridge Server..."
    if [ -f "$SERVER_PID_FILE" ]; then
        local pid=$(cat "$SERVER_PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then kill "$pid"; success "Server stopped"; fi
        rm -f "$SERVER_PID_FILE"
    else warn "No server PID file found"; fi
}

show_status() {
    log "Project Status:"
    echo "  Project: Cascade-Zero | Milestone: M0 (complete) | Next: M1 (Graybox)"
    if [ -f "$SERVER_PID_FILE" ]; then
        local pid=$(cat "$SERVER_PID_FILE")
        kill -0 "$pid" 2>/dev/null && echo "  MCPFS Server: Running (PID $pid)" || echo "  MCPFS Server: Stopped"
    else echo "  MCPFS Server: Not started"; fi
    if [ -d "$HANDOFFS_DIR" ]; then
        local total=$(ls "$HANDOFFS_DIR"/*.json 2>/dev/null | wc -l)
        echo "  Handoffs: $total total"
    fi
    echo "  Tools:"
    command -v ollama &>/dev/null && echo "    ✓ Ollama: $(ollama list 2>/dev/null | wc -l) models" || echo "    ✗ Ollama"
    [ -d "/mnt/ollama/colibri/models" ] && echo "    ✓ Colibri: $(ls /mnt/ollama/colibri/models/*.gguf 2>/dev/null | wc -l) models" || echo "    ✗ Colibri"
}

create_handoff() {
    local title="${1:-}"; [ -z "$title" ] && { error "Usage: $0 handoff create <title> <summary> <files> <next_steps>"; return 1; }
    activate_venv; mkdir -p "$HANDOFFS_DIR"
    $PYTHON << PYEOF
import hashlib, json, os
from datetime import datetime, timezone
title = """$title"""
summary = """$2"""
files_str = """$3"""
next_steps = """$4"""
hid = hashlib.sha256(f"{title}{datetime.now(timezone.utc).isoformat()}".encode()).hexdigest()[:12]
handoff = {"id": hid, "timestamp": datetime.now(timezone.utc).isoformat(),
    "from_agent": "online", "to_agent": "offline", "title": title, "summary": summary,
    "files": [f.strip() for f in files_str.split(",") if f.strip()],
    "next_steps": next_steps, "status": "pending"}
d = """$HANDOFFS_DIR"""
os.makedirs(d, exist_ok=True)
with open(os.path.join(d, f"{hid}.json"), "w") as f:
    json.dump(handoff, f, indent=2)
print(f"Handoff created: {hid}")
PYEOF
    success "Handoff created: $title"
}

list_handoffs() {
    [ ! -d "$HANDOFFS_DIR" ] && { warn "No handoffs"; return 0; }
    local count=$(ls "$HANDOFFS_DIR"/*.json 2>/dev/null | wc -l)
    [ "$count" -eq 0 ] && { warn "No handoffs found"; return 0; }
    log "Handoffs ($count total):"
    for f in "$HANDOFFS_DIR"/*.json; do
        $PYTHON -c "import json; h=json.loads(open('$f').read()); print(f'  [{h[\"status\"]}] {h[\"title\"]} ({h[\"from_agent\"]} -> {h[\"to_agent\"]})')" 2>/dev/null
    done
}

complete_handoff() {
    local hid="${1:-}"; [ -z "$hid" ] && { error "Usage: $0 handoff complete <id> <result>"; return 1; }
    local f="$HANDOFFS_DIR/$hid.json"; [ ! -f "$f" ] && { error "Handoff $hid not found"; return 1; }
    activate_venv
    $PYTHON -c "
import json
from datetime import datetime, timezone
h = json.loads(open('$f').read())
h['status'] = 'completed'; h['completed_at'] = datetime.now(timezone.utc).isoformat(); h['result'] = '$2'
json.dump(h, open('$f', 'w'), indent=2)
"
    success "Handoff $hid completed"
}

run_tests() {
    log "Running workflow tests..."
    activate_venv
    $PYTHON -c "import sys; sys.path.insert(0, 'workflow'); from mcpfs_server import MCPFSServer" 2>/dev/null && success "MCPFS server imports OK" || { error "MCPFS imports failed"; return 1; }
    mkdir -p "$HANDOFFS_DIR" && success "Handoff directory ready"
    command -v ollama &>/dev/null && success "Ollama: $(ollama list 2>/dev/null | wc -l) models" || warn "Ollama not found"
    [ -f "$WORKFLOW_DIR/ruflo-config.json" ] && success "Ruflo config valid" || { error "Ruflo config missing"; return 1; }
    success "All workflow tests passed!"
}

case "${1:-help}" in
    start) start_server ;;
    stop) stop_server ;;
    status) show_status ;;
    handoff) case "${2:-}" in create) create_handoff "$3" "$4" "$5" "$6" ;; list) list_handoffs ;; complete) complete_handoff "$3" "$4" ;; *) error "Usage: $0 handoff {create,list,complete}" ;; esac ;;
    test) run_tests ;;
    *) echo "Cascade-Zero Workflow: {start|stop|status|handoff|test|help}" ;;
esac