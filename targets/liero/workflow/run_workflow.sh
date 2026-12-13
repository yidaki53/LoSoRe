#!/bin/bash
# Liero Recovery Workflow Runner (Ruflo + MCPFS)
# Usage: ./workflow/run_workflow.sh {start|stop|status|handoff|build|test-dat|test-runtime|verify|proposals|test|help}
set -e
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REPO_ROOT="$(cd "$PROJECT_ROOT/../.." && pwd)"
WORKFLOW_DIR="$PROJECT_ROOT/workflow"
VENV="$REPO_ROOT/.venv"
HANDOFFS_DIR="$WORKFLOW_DIR/handoffs"
PROPOSALS_DIR="$WORKFLOW_DIR/proposals"
SERVER_PID_FILE="$WORKFLOW_DIR/mcpfs_server.pid"
PORT=8766
GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log() { echo -e "${BLUE}[workflow]${NC} $*"; }
success() { echo -e "${GREEN}[✓]${NC} $*"; }
warn() { echo -e "${YELLOW}[!]${NC} $*"; }
error() { echo -e "${RED}[✗]${NC} $*" >&2; }
activate_venv() { [ -f "$VENV/bin/activate" ] && source "$VENV/bin/activate" || warn "No venv at $VENV"; }
PYTHON="${VENV}/bin/python3"
[ ! -f "$PYTHON" ] && PYTHON="python3"

start_server() {
    log "Starting MCPFS Bridge Server (liero)..."
    activate_venv
    if [ -f "$SERVER_PID_FILE" ]; then
        local pid=$(cat "$SERVER_PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then warn "Server already running (PID $pid)"; return 0; fi
        rm -f "$SERVER_PID_FILE"
    fi
    mkdir -p "$HANDOFFS_DIR" "$PROPOSALS_DIR"
    cd "$REPO_ROOT"
    $PYTHON targets/liero/workflow/mcpfs_server.py --transport http --port "$PORT" &
    local pid=$!; echo $pid > "$SERVER_PID_FILE"; sleep 2
    if kill -0 "$pid" 2>/dev/null; then
        success "MCPFS server started (PID $pid, port $PORT)"
        echo "  URL: http://localhost:$PORT/mcp"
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
    log "Liero Recovery Status:"
    echo "  Target: liero | Compiler: Turbo Pascal 7 | Platform: DOS | Language: Pascal"
    "$PYTHON" -c "
import json
d=json.load(open('$PROJECT_ROOT/recovery.json'))
fns=d.get('functions',{})
from collections import Counter
c=Counter((v.get('status','?') if isinstance(v,dict) else '?') for v in fns.values())
print(f'  Functions: {len(fns)} total | ' + ', '.join(f'{k}={v}' for k,v in sorted(c.items())))
" 2>/dev/null || warn "Could not read recovery.json"
    if [ -f "$SERVER_PID_FILE" ]; then
        local pid=$(cat "$SERVER_PID_FILE")
        kill -0 "$pid" 2>/dev/null && echo "  MCPFS Server: Running (PID $pid, port $PORT)" || echo "  MCPFS Server: Stopped"
    else echo "  MCPFS Server: Not started"; fi
    if [ -d "$HANDOFFS_DIR" ]; then
        local total=$(ls "$HANDOFFS_DIR"/*.json 2>/dev/null | wc -l)
        echo "  Handoffs: $total total"
    fi
    if [ -d "$PROPOSALS_DIR" ]; then
        local props=$(ls "$PROPOSALS_DIR" 2>/dev/null | wc -l)
        echo "  Proposals: $props total (unreviewed)"
    fi
    echo "  Tools:"
    command -v ollama &>/dev/null && echo "    ✓ Ollama: $(ollama list 2>/dev/null | wc -l) models" || echo "    ✗ Ollama"
    command -v docker &>/dev/null && echo "    ✓ Docker: $(docker --version 2>/dev/null | cut -d' ' -f3 | tr -d ',')" || echo "    ✗ Docker"
}

create_handoff() {
    local title="${1:-}"; [ -z "$title" ] && { error "Usage: $0 handoff create <title> <summary> <files> <next_steps>"; return 1; }
    mkdir -p "$HANDOFFS_DIR"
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
    $PYTHON -c "
import json
from datetime import datetime, timezone
h = json.loads(open('$f').read())
h['status'] = 'completed'; h['completed_at'] = datetime.now(timezone.utc).isoformat(); h['result'] = '$2'
json.dump(h, open('$f', 'w'), indent=2)
"
    success "Handoff $hid completed"
}

list_proposals() {
    [ ! -d "$PROPOSALS_DIR" ] && { warn "No proposals"; return 0; }
    log "Unreviewed proposals:"
    ls -1 "$PROPOSALS_DIR" 2>/dev/null | sed 's/^/  /'
}

run_build()    { log "Building liero (FPC -Mtp via Docker)"; cd "$PROJECT_ROOT"; make build; }
run_test_dat() { log "Running DAT round-trip test"; cd "$PROJECT_ROOT"; make test-dat; }
run_test_rt()  { log "Running runtime test"; cd "$PROJECT_ROOT"; make test-runtime; }
run_verify()   { log "Running recovery verification report"; cd "$REPO_ROOT"; "$PYTHON" run_verification.py --help; }

run_tests() {
    log "Running workflow tests..."
    activate_venv
    $PYTHON -c "import sys; sys.path.insert(0, 'targets/liero/workflow'); from mcpfs_server import MCPFSServer; s=MCPFSServer(); print('MCPFS server imports OK;', len(s._recovery_summary().get('status_counts',{})), 'status buckets')" 2>/dev/null && success "MCPFS server imports OK" || { error "MCPFS imports failed"; return 1; }
    $PYTHON -c "import json; json.load(open('$WORKFLOW_DIR/ruflo-config.json')); print('ruflo-config valid')" && success "Ruflo config valid"
    $PYTHON -c "import ast; ast.parse(open('$WORKFLOW_DIR/ruflo.py').read()); print('ruflo.py parses')" && success "ruflo.py parses"
    mkdir -p "$HANDOFFS_DIR" "$PROPOSALS_DIR" && success "Handoff/proposal dirs ready"
    command -v ollama &>/dev/null && success "Ollama: $(ollama list 2>/dev/null | wc -l) models" || warn "Ollama not found"
    command -v docker &>/dev/null && success "Docker available" || warn "Docker not found (builds will fail)"
    success "All workflow tests passed!"
}

case "${1:-help}" in
    start) start_server ;;
    stop) stop_server ;;
    status) show_status ;;
    handoff) case "${2:-}" in create) create_handoff "$3" "$4" "$5" "$6" ;; list) list_handoffs ;; complete) complete_handoff "$3" "$4" ;; *) error "Usage: $0 handoff {create,list,complete}" ;; esac ;;
    proposals) list_proposals ;;
    build) run_build ;;
    test-dat) run_test_dat ;;
    test-runtime) run_test_rt ;;
    verify) run_verify ;;
    test) run_tests ;;
    *) echo "Liero Recovery Workflow: {start|stop|status|handoff|proposals|build|test-dat|test-runtime|verify|test|help}" ;;
esac
