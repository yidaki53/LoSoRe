"""Core RL engine for lost-source recovery."""

from __future__ import annotations

import torch
import numpy as np

import json
import pathlib
import random
import re
from collections import deque
from dataclasses import dataclass, field
from typing import Any

import knowledge
from engine.knowledge import compiler_key


RL_STORE = pathlib.Path("knowledge/knowledge.json")
SCHEMA_VERSION = 1

# Q-learning hyperparameters
ALPHA = 0.2
GAMMA = 0.9
EPSILON = 0.15
EPSILON_DECAY = 0.995
EPSILON_MIN = 0.05
DEFAULT_LANG_KEY = "pascal|turbo-pascal-7"
REPLAY_BUFFER_SIZE = 2000
REPLAY_BATCH = 64
UPDATE_EVERY = 10
GENERIC_FUNCTION_TYPES = {
    "transfer": ("MOV", "LEA", "XCHG", "PUSH", "POP", "MOVS", "LODS", "STOS"),
    "arithmetic": ("ADD", "SUB", "ADC", "SBB", "MUL", "IMUL", "DIV", "IDIV", "AND", "OR", "XOR"),
    "control": ("JMP", "JE", "JNE", "JZ", "JNZ", "CALL", "RET", "RETF"),
    "service": ("INT", "IN", "OUT", "IRET"),
    "compare": ("CMP", "CMPS", "SCAS", "TEST"),
}

# Discretization buckets
COVERAGE_BUCKETS = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
SUCCESS_RATE_BUCKETS = [0.0, 0.3, 0.6, 0.8, 1.0]
COMPLEXITY_BUCKETS = [0.0, 0.25, 0.5, 0.75, 1.0]
EXAMPLES_BUCKETS = [0, 1, 3, 6, 20]

# Game-semantic function type patterns
GAME_FUNCTION_TYPES = {
    "movement": {
        "keywords": ["move", "walk", "run", "dx", "dy", "xpos", "ypos", "pos", "speed", "velocity"],
        "patterns": ["horizontal movement", "vertical movement", "direction change"],
        "typical_sig": "procedure MoveCharacter;",
    },
    "shooting": {
        "keywords": ["shoot", "fire", "bullet", "projectile", "shot", "weapon", "fireball", "laser"],
        "patterns": ["fire bullet", "shoot projectile", "spawn bullet"],
        "typical_sig": "procedure FireWeapon;",
    },
    "physics": {
        "keywords": ["gravity", "physics", "collision", "collide", "boundary", "wall", "explode", "damage"],
        "patterns": ["gravity effect", "collision detection", "boundary check"],
        "typical_sig": "procedure ApplyPhysics;",
    },
    "aiming": {
        "keywords": ["aim", "target", "angle", "direction", "vec", "vec2", "rotate", "turn"],
        "patterns": ["aim at target", "calculate angle", "rotate towards"],
        "typical_sig": "procedure AimAtTarget;",
    },
    "game_state": {
        "keywords": ["state", "game", "level", "timer", "score", "health", "ammo", "lives"],
        "patterns": ["update game state", "check conditions"],
        "typical_sig": "procedure UpdateGameState;",
    },
    "effect": {
        "keywords": ["effect", "particle", "explosion", "smoke", "decal"],
        "patterns": ["spawn effect", "create particle"],
        "typical_sig": "procedure SpawnEffect;",
    },
}



# Q-Network for action selection
class QNetwork(torch.nn.Module):
    """Simple MLP that maps state -> Q-values over actions."""
    def __init__(self, state_dim, action_dim, hidden=64):
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Linear(state_dim, hidden),
            torch.nn.ReLU(),
            torch.nn.Linear(hidden, action_dim)
        )
    def forward(self, x):
        return self.net(x)

# Experience replay buffer
REPLAY_BUFFER: deque[tuple] = deque(maxlen=2000)

# Sample from buffer and train the network (very lightweight)
def train_q_network(model, optimizer, loss_fn, batch_size=32):
    if len(REPLAY_BUFFER) < batch_size:
        return
    batch = random.sample(REPLAY_BUFFER, batch_size)
    states, actions, rewards, next_states = zip(*batch)
    # convert to tensors
    st = torch.tensor(states, dtype=torch.float32)
    rt = torch.tensor(rewards, dtype=torch.float32).unsqueeze(1)
    nst = torch.tensor(next_states, dtype=torch.float32)
    # current Q
    q_vals = model(st)
    # target Q
    with torch.no_grad():
        target = rt + 0.9 * model(nst).max(1)[0].unsqueeze(1)
    # mask for padded
    # simple L2 loss
    loss = loss_fn(q_vals, target)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
def _classify_function_type(fn_name: str, pascal_body: str, assembly_snippet: str) -> str:
    """Classify a routine from instruction semantics rather than target vocabulary."""
    del fn_name, pascal_body
    upper = assembly_snippet.upper()
    scores = {
        name: sum(len(re.findall(rf"\b{re.escape(mnemonic)}\w*\b", upper)) for mnemonic in mnemonics)
        for name, mnemonics in GENERIC_FUNCTION_TYPES.items()
    }
    if not any(scores.values()):
        return "general"
    return max(scores, key=lambda key: scores[key])

def _extract_state_transitions(pascal_body: str, assembly_snippet: str) -> list:
    transitions = []
    assignment_patterns = re.findall(
        r"(?i)(?:var|local|AX|BX|DX|SI|DI)\s*(?::=|=)\s*(?:[A-Za-z_]\w*|[0-9]+|[A-Fa-f0-9]+)",
        pascal_body)
    transitions.extend(assignment_patterns[:5])
    conditional_patterns = re.findall(
        r"(?i)if\s+[A-Za-z_]\w*(?:<>|==|>=|<=|<|>)\s*(?:[A-Za-z_]\w*|[0-9]+)",
        pascal_body)
    transitions.extend(conditional_patterns[:3])
    call_patterns = re.findall(
        r"(?i)call\s+[A-Za-z_]\w*", assembly_snippet)
    transitions.extend([f"call_{c}" for c in call_patterns[:3]])
    return list(set(transitions))

def _extract_action_effect_patterns(pascal_body: str, assembly_snippet: str) -> list:
    patterns = []
    effect_segments = re.split(r"(?i)(?:begin|end)", pascal_body)
    for segment in effect_segments[:5]:
        segment = segment.strip()
        if len(segment) > 20 and len(segment) < 200:
            if any(kw in segment.lower() for kw in ["if", "then", "call", "set", "mov"]):
                patterns.append(segment[:150])
    return patterns

@dataclass
class SemanticPattern:
    function_type: str
    instruction_count: int
    callee_resolved: bool
    state_transitions: list
    action_effect_patterns: list
    confidence: float = 1.0

@dataclass
class RLActionResult:
    action: str
    model: str
    temperature: float
    few_shot: int
    generated_code: str
    function_type: str
    semantic_similarity: float
    compile_success: bool
    oracle_result: str

def _produce_pascal_code(function_type: str, fn_name: str, semantic_patterns: dict,
                 model: str, temperature: float, few_shot: int) -> str:
    """Render an unverified Pascal skeleton from evidence-derived semantics."""
    del function_type, model, temperature, few_shot
    declaration = semantic_patterns.get("declaration")
    if not isinstance(declaration, str) or not declaration.strip():
        identifier = re.sub(r"[^A-Za-z0-9_]", "_", fn_name).strip("_") or "rt_unnamed"
        declaration = f"procedure {identifier};"
    return f"{declaration.strip()}\nbegin\nend;\n"

def produce_code_from_semantic_pattern(fn_name, pascal_body, assembly_snippet,
                                model, temperature, few_shot) -> RLActionResult:
    function_type = _classify_function_type(fn_name, pascal_body, assembly_snippet)
    semantic_patterns = {
        "state_transitions": _extract_state_transitions(pascal_body, assembly_snippet),
        "action_effects": _extract_action_effect_patterns(pascal_body, assembly_snippet),
    }
    code = _produce_pascal_code(
        function_type, fn_name, semantic_patterns, model, temperature, few_shot
    )
    return RLActionResult(action=f"{model}|{temperature}|{few_shot}",
               model=model, temperature=temperature, few_shot=few_shot,
               generated_code=code, function_type=function_type,
               semantic_similarity=0.0, compile_success=False, oracle_result="not_run")

def run_rl_recovery_round(target, max_iterations=10, progress_callback=None) -> dict:
    """Reject the old parallel RL path in favor of the shared recovery loop."""
    del target, max_iterations, progress_callback
    return {
        "status": "unsupported",
        "reason": "use engine.recovery_loop.run_recovery for real oracle-backed outcomes",
        "total_attempts": 0,
        "total_verified": 0,
        "function_types": [],
    }



def rl_lang_key(target: str, root: pathlib.Path | str | None = None) -> str:
    """Return a language|compiler key derived from a generated target profile."""
    workspace = pathlib.Path(root) if root is not None else pathlib.Path.cwd()
    config = workspace / "targets" / target / "config"
    language = "unknown"
    compiler = "unknown"
    profile_path = config / "profile.json"
    if profile_path.is_file():
        try:
            profile = json.loads(profile_path.read_text(errors="replace"))
            toolchain = profile.get("toolchain", {}) if isinstance(profile, dict) else {}
            language = str(toolchain.get("language", language))
            compiler = str(toolchain.get("compiler", compiler))
        except (OSError, ValueError, TypeError):
            pass
    path = config / "toolchain.yaml"
    if path.is_file():
        for line in path.read_text(errors="replace").splitlines():
            if line.startswith("language:"):
                language = line.split(":", 1)[1].strip() or language
            elif line.startswith("compiler:"):
                compiler = line.split(":", 1)[1].strip() or compiler
    if language == "unknown" and compiler == "unknown":
        return DEFAULT_LANG_KEY
    if language == "unknown":
        lowered = compiler.lower()
        if "pascal" in lowered or "borland" in lowered:
            language = "pascal"
        elif "gcc" in lowered or "clang" in lowered:
            language = "c"
    return f"{language}|{compiler}"


def is_pascal(lang_key: str) -> bool:
    """Check if the language key refers to Pascal."""
    return "pascal" in lang_key.lower()


def select_recovery_action(data, lang_key, instruction_count=None, callee_resolved=None,
                           blocker=None, available_models=None, state: str | None = None):
    """Select an epsilon-greedy action from the shared Q-table."""
    models = list(available_models or ["ollama"])
    epsilon = float(data.get("epsilon", EPSILON))
    data["last_epsilon"] = epsilon
    q_table = data.setdefault("q_table", {}).setdefault(lang_key, {})

    candidates = [
        action for action in q_table.get(state, {})
        if action.split("|", 1)[0] in models
    ] if state else []
    if candidates and random.random() >= epsilon:
        action = max(candidates, key=lambda item: q_table[state][item])
    else:
        model = random.choice(models)
        action = f"{model}|{random.choice([0.0, 0.2, 0.4])}|{random.choice([0, 1, 3])}"

    parts = action.split("|")
    model = parts[0] if parts[0] in models else models[0]
    if len(parts) != 3:
        parts = [model, "0.4", "3"]
        action = "|".join(parts)
    temperature = float(parts[1])
    few_shot = int(parts[2])
    q_table.setdefault(state or encode_state(lang_key, 0.0, 0.0), {}).setdefault(action, 0.0)

    fn_name = data.get("current_function", "")
    function_type = _classify_function_type(fn_name, "", "") if fn_name else "general"
    type_tags = {
        "movement": "mov", "shooting": "sht", "physics": "phs",
        "aiming": "aim", "game_state": "gst", "effect": "eff", "general": "gen",
    }
    data["last_type"] = type_tags.get(function_type, "gen")
    data["last_coverage"] = coverage_for_target(data.get("current_target", "unknown"), data)
    return {
        "action": action,
        "model": model,
        "temperature": temperature,
        "few_shot": few_shot,
        "state": state,
        "epsilon": epsilon,
    }
def coverage_for_target(target: str, data: dict) -> float:
    """Compute coverage percentage for target based on verified functions."""
    verified = data.get("targets", {}).get(target, {}).get("verified", {})
    total_fns = data.get("targets", {}).get(target, {}).get("num_functions", 0)
    count = 0
    for oracle in verified:
        count += len(verified[oracle])
    if total_fns == 0:
        return 0.0
    return count / total_fns


def compute_reward(outcome: str, coverage_before: float, coverage_after: float, milestones_hit: set, new_milestones: set) -> float:
    """Compute reward for a verification outcome."""
    if outcome == "verified":
        return 1.0 + 0.01 * (coverage_after - coverage_before)
    elif outcome == "failed":
        return -0.5
    else:
        return 0.0


def recent_success_rate(data: dict, lang_key: str) -> float:
    """Compute the observed success rate from replayed gate outcomes."""
    replay = data.get("experience_buffer", {}).get(lang_key, [])
    if not replay:
        return 0.0
    successes = sum(1 for item in replay if isinstance(item, dict) and float(item.get("reward", 0.0)) > 0.0)
    return successes / len(replay)


def example_quality_for_toolchain(data: dict, lang_key: str) -> dict:
    """Return observed verified-example counts for a toolchain."""
    examples = data.get("verified_pascal_examples", {}).get(lang_key, [])
    return {
        "epsilon": float(data.get("epsilon", EPSILON)),
        "example_count": len(examples),
    }


def encode_state(lang_key: str, coverage: float, recent_success_rate: float, instruction_count: int = 0, callee_resolved: bool = True, blocker: str | None = None, verified_examples: int = 0, example_quality: dict | None = None, capabilities: list[str] | None = None, gap_priority: float = 0.0) -> str:
    """Encode the current state for the RL agent."""
    parts = [f"lang={lang_key}", f"coverage={coverage:.2f}", f"recent_sr={recent_success_rate:.2f}", f"inst={instruction_count}", f"callee={callee_resolved}", f"blocker={blocker}", f"ver={verified_examples}"]
    if example_quality is not None:
        parts.append(f"exq={example_quality}")
    if capabilities:
        parts.append(f"caps={','.join(sorted(capabilities))}")
    if gap_priority:
        parts.append(f"gap={gap_priority:.2f}")
    return "|".join(parts)



def record_recovery_outcome(data: dict, lang_key: str, fn: str, outcome: str,
                            reward: float, done: bool, action: str,
                            state: str | None = None,
                            next_state: str | None = None) -> None:
    """Update the shared Q-table, replay buffer and per-function history."""
    target = str(data.get("current_target", "unknown"))
    state = state or encode_state(lang_key, coverage_for_target(target, data), 0.0)
    next_state = next_state or state
    q_table = data.setdefault("q_table", {}).setdefault(lang_key, {})
    state_values = q_table.setdefault(state, {})
    current = float(state_values.get(action, 0.0))
    future = max(q_table.get(next_state, {}).values(), default=0.0)
    state_values[action] = round(current + ALPHA * (reward + GAMMA * future - current), 6)

    replay = data.setdefault("experience_buffer", {}).setdefault(lang_key, [])
    replay.append({
        "state": state, "action": action, "reward": reward,
        "next_state": next_state, "done": done,
    })
    del replay[:-REPLAY_BUFFER_SIZE]

    stats = data.setdefault("_experience_buffer", {}).setdefault(
        "experience_buffer", {}).setdefault(action, {"attempts": 0, "successes": 0})
    stats["attempts"] += 1
    if outcome == "verified":
        stats["successes"] += 1

    target = data.get("current_target", "unknown")
    history = data.setdefault("function_history", {}).setdefault(target, {}).setdefault(
        fn, {"attempts": 0, "verified": 0})
    history["attempts"] += 1
    history["last_result"] = outcome
    if outcome == "verified":
        history["verified"] += 1

    data["epsilon"] = max(EPSILON_MIN, float(data.get("epsilon", EPSILON)) * EPSILON_DECAY)
    data["total_attempts"] = data.get("total_attempts", 0) + 1
    data["cumulative_reward"] = data.get("cumulative_reward", 0.0) + reward
    if outcome == "verified":
        data["total_verified"] = data.get("total_verified", 0) + 1
    elif outcome == "failed":
        data["total_failed"] = data.get("total_failed", 0) + 1


def get_stats(data: dict, target: str | None = None) -> dict:
    """Return statistics about the recovery process."""
    target = target or str(data.get("current_target", "unknown"))
    verified = data.get("targets", {}).get(target, {}).get("verified", {})
    total = data.get("targets", {}).get(target, {}).get("num_functions", 0)
    count = 0
    for oracle in verified:
        count += len(verified[oracle])
    return {
        "total_functions": total,
        "verified": count,
        "coverage": count / total if total else 0.0,
        "total_attempts": data.get("total_attempts", 0),
        "total_reward": data.get("total_reward", 0.0)
    }


def verify_pascal_isolation(data: dict, lang_key: str | None = None) -> bool:
    """Check that Pascal examples and Q-values are scoped to their language key."""
    key = lang_key or str(data.get("current_lang_key", "unknown|unknown"))
    if not key.startswith("pascal|"):
        return True
    examples = data.get("verified_pascal_examples", {})
    q_table = data.get("q_table", {})
    return key in examples or key in q_table or not examples

def refine_with_ollama(draft_body: str, diff_areas: list, language: str = "pascal",
                       model: str = "losore-llm4decompile-22b-v2:Q4_K_M") -> str:
    """Refine a draft body using an explicitly named local model."""
    areas_str = ", ".join(str(area) for area in diff_areas)
    prompt = f"""You are recovering {language} source from binary-derived evidence.
The following candidate was generated automatically and did not match the oracle.

--- Generated candidate ---------------------------------
{draft_body}

--- Oracle-flagged problem areas -----------------
{areas_str}

--- Task ---------------------------------
Return one corrected {language} candidate with the same signature and no new
external dependencies. Do not include explanations."""
    import subprocess
    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        return draft_body
    return result.stdout.strip()
