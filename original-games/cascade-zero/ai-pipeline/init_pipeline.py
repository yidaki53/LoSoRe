#!/usr/bin/env python3
"""
AI Pipeline initialization for cascade-zero.
Run this after scaffolding to set up Colibri models and QA gates.
Models are stored on /mnt/ollama/colibri/ to save space on the main disk.
Symlinks are created in this directory for easy access.

Existing models (linked from Ollama drive):
- qwen3-14b-ollama.gguf (LLM for code generation)
- llm4decompile-22b-v2.Q4_K_M.gguf (decompilation)
- llm4decompile-33b.Q4_K_M.gguf (decompilation)
- Qwen3-Coder-480B-A35B-Instruct-Q4_K_M-*.gguf (code generation, sharded)
- Qwen3.8-Flash-Next-UD-IQ2_XS-*.gguf (fast inference, sharded)
- mtp-Qwen3.8-Flash-Next-Q8_0.gguf (multi-token prediction)

Missing models (need to be downloaded separately):
- flux.1-dev-Q4_K_M.gguf (image generation)
- flux.1-schnell-Q4_K_M.gguf (fast image generation)
- sdxl-base-Q4_K_M.gguf (SDXL image generation)
- controlnet-*.gguf (controlnet variants)
- deepseek-v4-flash-Q4_K_M.gguf (code generation)
- glm-5.3-Q4_K_M.gguf (chat/completion)
"""

import subprocess
import sys
from pathlib import Path

# Models are stored on the Ollama drive to save space on the main disk
OLLAMA_COLIBRI_DIR = Path("/mnt/ollama/colibri")
PROJECT_MODELS_DIR = Path(__file__).parent / "models"

def setup_colibri_models():
    """Link existing Colibri models from Ollama drive."""
    print("Setting up Colibri models from Ollama drive...")
    print(f"Source: {OLLAMA_COLIBRI_DIR}")
    print(f"Target: {PROJECT_MODELS_DIR}")
    
    # Create project models directory
    PROJECT_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Find all GGUF files in colibri directory
    gguf_files = list(OLLAMA_COLIBRI_DIR.rglob("*.gguf"))
    
    if not gguf_files:
        print("⚠ No GGUF models found on Ollama drive")
        return
    
    print(f"\nFound {len(gguf_files)} GGUF model(s):")
    
    for model in gguf_files:
        print(f"  - {model.name}")
        link = PROJECT_MODELS_DIR / model.name
        if not link.exists():
            try:
                link.symlink_to(model)
                print(f"    ✓ Linked: {model.name}")
            except FileExistsError:
                print(f"    ⚠ Already exists: {model.name}")
    
    # List missing models that need to be downloaded
    missing_models = [
        "flux.1-dev-Q4_K_M.gguf",
        "flux.1-schnell-Q4_K_M.gguf",
        "sdxl-base-Q4_K_M.gguf",
        "controlnet-canny-Q4_K_M.gguf",
        "controlnet-depth-Q4_K_M.gguf",
        "controlnet-openpose-Q4_K_M.gguf",
        "controlnet-tile-Q4_K_M.gguf",
        "deepseek-v4-flash-Q4_K_M.gguf",
        "glm-5.3-Q4_K_M.gguf",
    ]
    
    print("\nMissing models (need to be downloaded separately):")
    for model in missing_models:
        print(f"  - {model}")
    
    print(f"\n✅ Linked {len(gguf_files)} existing model(s)")
    print(f"💡 To download missing models, run: coli import <model-name>")
    print(f"   or use: python3 {Path(__file__).parent.parent.parent / 'shared' / 'models' / 'download_models.py'}")


def setup_audio_models():
    """Install AudioCraft for music/SFX generation."""
    print("Installing AudioCraft...")
    # Use the venv Python to avoid externally-managed-environment error
    venv_python = Path(__file__).parent.parent.parent.parent / ".venv" / "bin" / "python3"
    if not venv_python.exists():
        venv_python = Path(sys.executable)
    
    result = subprocess.run([
        str(venv_python), "-m", "pip", "install",
        "-U", "git+https://github.com/facebookresearch/audiocraft"
    ], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Warning: AudioCraft install failed: {result.stderr[:200]}")
        print("💡 To install manually, run: .venv/bin/pip install git+https://github.com/facebookresearch/audiocraft")


def setup_qa_gates():
    """Initialize QA framework."""
    print("Setting up QA gates...")
    # QA gates are in ../shared/qa-framework/
    # They're imported as a Unity package


if __name__ == "__main__":
    print("Setting up AI pipeline for cascade-zero...")
    setup_colibri_models()
    setup_audio_models()
    setup_qa_gates()
    print("Done! Start Colibri server: coli serve --model flux.1-dev-Q4_K_M.gguf --port 8000")