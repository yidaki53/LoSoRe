#!/usr/bin/env python3
"""
Cascade Zero Visual QA Pipeline - Validates sprite and tile assets using AI models.
Uses Colibri models for visual inspection and traditional checks for technical specs.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from PIL import Image
import numpy as np

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Try to import QA gates from shared framework
try:
    from shared.qa_framework.qa_gates import QAGate, QAGateResult, GateResult
except ImportError:
    # Fallback if shared framework not available
    class GateResult(Enum):
        PASS = "pass"
        FAIL = "fail"
        WARNING = "warning"
        SKIP = "skip"

    @dataclass
    class QAGateResult:
        gate_name: str
        result: GateResult
        message: str
        details: Dict[str, Any] = field(default_factory=dict)
        artifacts: List[str] = field(default_factory=list)

    class QAGate:
        def __init__(self, name: str, description: str):
            self.name = name
            self.description = description

        def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
            return QAGateResult(self.name, GateResult.SKIP, "Base QAGate not implemented")

        def _pass(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.PASS, message, details or {}, artifacts or [])

        def _fail(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.FAIL, message, details or {}, artifacts or [])

        def _warn(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.WARNING, message, details or {}, artifacts or [])

        def _skip(self, message: str, details: Dict = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.SKIP, message, details or {})


class VisualQualityGate(QAGate):
    """AI-powered visual quality assessment using Colibri models."""
    
    def __init__(self, model_name: str = "qwen-image-2.1", threshold: float = 0.7):
        super().__init__("VisualQuality", "AI visual inspection of sprite quality and character consistency")
        self.model_name = model_name
        self.threshold = threshold
        self.colibri_client = self._setup_colibri()
        # Check if image model is available
        self.has_image_model = self._check_image_model()
        
    def _setup_colibri(self):
        """Setup connection to Colibri server."""
        try:
            import openai
            colibri_url = os.getenv("COLIBRI_URL", "http://127.0.0.1:8000/v1")
            client = openai.OpenAI(
                base_url=colibri_url,
                api_key="not-needed"  # Colibri doesn't require auth
            )
            return client
        except Exception as e:
            print(f"⚠️  Colibri not available: {e}")
            return None
            
    def _check_image_model(self) -> bool:
        """Check if an image generation/understanding model is available."""
        if not self.colibri_client:
            return False
        try:
            models = self.colibri_client.models.list()
            for model in models.data:
                if "image" in model.id.lower() or "vision" in model.id.lower() or "flux" in model.id.lower():
                    return True
            return False
        except:
            return False
            
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if not self.colibri_client:
            return self._skip("Colibri not available - skipping AI visual inspection")
            
        if asset_path.suffix.lower() not in [".png", ".jpg", ".jpeg"]:
            return self._skip("Not an image file")
            
        # If no image model available, fall back to traditional checks
        if not self.has_image_model:
            # Basic technical checks
            try:
                img = Image.open(asset_path)
                width, height = img.size
                # Check if dimensions are reasonable
                if width >= 32 and height >= 32:
                    return self._pass(f"Traditional check: {width}x{height} pixels", {"width": width, "height": height})
                else:
                    return self._fail(f"Too small: {width}x{height} pixels", {"width": width, "height": height})
            except Exception as e:
                return self._fail(f"Image load error: {e}", {"error": str(e)})
            
        try:
            # Determine what type of asset this is
            asset_type = context.get("asset_type", "sprite")
            expected_description = context.get("description", "")
            
            # Load and prepare image
            img = Image.open(asset_path)
            
            # Create prompt based on asset type
            if "ember" in asset_path.name.lower():
                prompt = self._get_ember_prompt(asset_path.name)
            elif "tile" in asset_path.name.lower() or any(t in asset_path.name.lower() for t in [
                "prime", "anchor", "nova", "spring", "bridge", "echo", "vector", 
                "polar", "ghost", "fork", "gate", "seed", "zero"
            ]):
                prompt = self._get_tile_prompt(asset_path.name)
            else:
                prompt = f"Describe this {asset_type} sprite for a puzzle-platformer game. Is it high quality pixel art?"
                
            # Encode image to base64
            import base64
            from io import BytesIO
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            # Call Colibri
            response = self.colibri_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}
                        ]
                    }
                ],
                max_tokens=200,
                temperature=0.1
            )
            
            response_text = response.choices[0].message.content.lower()
            
            # Analyze response for quality indicators
            quality_indicators = {
                "pixel art": "pixel art" in response_text,
                "clean edges": "clean" in response_text or "sharp" in response_text,
                "consistent": "consistent" in response_text or "uniform" in response_text,
                "readable": "readable" in response_text or "clear" in response_text,
                "32x32": "32x32" in response_text or "32x48" in response_text,
            }
            
            # Calculate quality score
            score = sum(quality_indicators.values()) / len(quality_indicators)
            
            if score >= self.threshold:
                return self._pass(
                    f"AI visual quality: {score:.2f} - {response_text[:100]}",
                    {
                        "quality_score": score,
                        "indicators": quality_indicators,
                        "ai_response": response_text[:200]
                    },
                    [str(asset_path)]
                )
            else:
                return self._fail(
                    f"AI visual quality low: {score:.2f} - {response_text[:100]}",
                    {
                        "quality_score": score,
                        "indicators": quality_indicators,
                        "ai_response": response_text[:200]
                    },
                    [str(asset_path)]
                )
                
        except Exception as e:
            return self._fail(f"AI visual inspection failed: {e}", {"error": str(e)})
            
    def _get_ember_prompt(self, filename: str) -> str:
        """Get prompt for Ember sprite validation."""
        prompts = {
            "ember_idle": "Is this a cute determined red panda character in idle pose? Check for russet fur, cream face mask, ringed tail, large amber eyes, glowing gauntlet on left paw. 32x48px pixel art.",
            "ember_walk": "Is this a red panda walking animation? Check for 4-frame walk cycle, tail counter-balance, proper leg movement. 32x48px pixel art.",
            "ember_jump": "Is this a red panda jumping? Check for anticipation -> rise -> fall -> land, tail poof on landing. 32x48px pixel art.",
            "ember_push": "Is this a red panda pushing a tile? Check for 3-frame push/pull, gauntlet glowing, strain in posture. 32x48px pixel art.",
            "ember_phase": "Is this a red panda phase shifting? Check for 4-frame phase shift, reality shimmer effect. 32x48px pixel art."
        }
        base = filename.replace("_", "").replace(".png", "").replace(".jpg", "")
        for key, prompt in prompts.items():
            if key in base:
                return prompt
        return "Is this a red panda character sprite for a puzzle-platformer? Check for quality pixel art, 32x48px size, cute determined expression, glowing gauntlet."
        
    def _get_tile_prompt(self, filename: str) -> str:
        """Get prompt for tile validation."""
        tile_type = filename.replace(".png", "").replace(".jpg", "")
        prompts = {
            "prime": "Clean 32x32 Prime tile: simple geometric lines, central pulse, 16-color palette, clean edges, seamless.",
            "anchor": "Heavy 32x32 Anchor tile: dense hatch marks, heavy base appearance, crushes tiles below.",
            "nova": "Expanding 32x32 Nova tile: ring motif, radius-2 destruction on topple, no friendly fire.",
            "spring": "Coiled 32x32 Spring tile: spiral coil, compressed visual, launches upward.",
            "bridge": "Flat 32x32 Bridge tile: interlocking edges, becomes solid after topple.",
            "echo": "Concentric rings 32x32 Echo tile: number visible, falls after delay.",
            "vector": "Arrow glyph 32x32 Vector tile: directional glow, falls only in faced direction.",
            "polar": "Pole field lines 32x32 Polar tile: +- poles, attracts metal tiles.",
            "ghost": "Semi-transparent 32x32 Ghost tile: phase shimmer, passes through other Ghost tiles.",
            "fork": "Y-branch 32x32 Fork tile: dual pulses, splits cascade perpendicularly.",
            "gate": "Portal frame 32x32 Gate tile: linked partner glows, bidirectional.",
            "seed": "Dormant sprout 32x32 Seed tile: grows vine over 3s, climbable when grown.",
            "zero": "Ember silhouette 32x32 Zero tile: unique pulse, Ember can ride during cascade."
        }
        for key, prompt in prompts.items():
            if key in tile_type:
                return prompt
        return f"Is this a 32x32 Resonance tile of type {tile_type}? Check for clean pixel art, proper design, seamless edges."


class PaletteConsistencyGate(QAGate):
    """Extended palette validation with AI checking."""
    
    def __init__(self, palette_path: Path, max_colors: int = 20):
        super().__init__("PaletteConsistency", "Asset uses approved palette with ≤20 colors")
        self.palette_path = palette_path
        self.max_colors = max_colors
        self.approved_colors = self._load_palette()
        
    def _load_palette(self) -> set:
        if self.palette_path.exists():
            with open(self.palette_path) as f:
                data = json.load(f)
                colors = data.get("colors", [])
                return {tuple(c) for c in colors}
        return set()
        
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if not self.approved_colors:
            return self._warn("No approved palette loaded, skipping palette check")
            
        if asset_path.suffix.lower() == ".png":
            try:
                img = Image.open(asset_path)
                if img.mode == "P":
                    palette = img.getpalette()
                    used_colors = set()
                    for i in range(0, len(palette), 3):
                        if i + 2 < len(palette):
                            used_colors.add((palette[i], palette[i+1], palette[i+2]))
                    
                    unauthorized = used_colors - self.approved_colors
                    if unauthorized:
                        return self._fail(
                            f"Found {len(unauthorized)} unauthorized colors",
                            {"unauthorized_count": len(unauthorized), "sample": list(unauthorized)[:10]}
                        )
                    
                    # Check color count limit
                    if len(used_colors) > self.max_colors:
                        return self._fail(
                            f"Too many colors: {len(used_colors)} > {self.max_colors}",
                            {"color_count": len(used_colors), "max_allowed": self.max_colors}
                        )
                    
                    return self._pass(
                        f"All {len(used_colors)} colors in approved palette",
                        {"color_count": len(used_colors), "unique_colors": list(used_colors)[:10]}
                    )
                else:
                    return self._warn("Image not in palette mode, skipping palette check")
            except Exception as e:
                return self._fail(f"Palette check error: {e}", {"error": str(e)})
        
        return self._skip("Not a PNG file")


class TileSeamlessGate(QAGate):
    """Tile seamless edge validation."""
    
    def __init__(self, tile_size: int = 32):
        super().__init__("TileSeamless", "Tile edges match for seamless tiling")
        self.tile_size = tile_size
        
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() != ".png":
            return self._skip("Not a PNG file")
        
        # Only check tile assets
        # Only check tile assets
        if "tiles" not in str(asset_path).lower() and "tile" not in asset_path.name.lower():
            return self._skip("Not a tile asset")
            
        try:
            from PIL import Image
            import numpy as np
            
            img = Image.open(asset_path)
            arr = np.array(img)
            
            if arr.shape[0] != self.tile_size or arr.shape[1] != self.tile_size:
                return self._warn(f"Image not {self.tile_size}x{self.tile_size}, skipping seam check")
                
            left_edge = arr[:, 0]
            right_edge = arr[:, -1]
            h_match = np.array_equal(left_edge, right_edge)
            
            top_edge = arr[0, :]
            bottom_edge = arr[-1, :]
            v_match = np.array_equal(top_edge, bottom_edge)
            
            if h_match and v_match:
                return self._pass("Tile is seamless on all edges")
            else:
                details = {"horizontal_seam": h_match, "vertical_seam": v_match}
                if not h_match and not v_match:
                    return self._fail("Tile edges don't match horizontally or vertically", details)
                elif not h_match:
                    return self._fail("Tile horizontal edges don't match (left != right)", details)
                else:
                    return self._fail("Tile vertical edges don't match (top != bottom)", details)
        except Exception as e:
            return self._fail(f"Seam check error: {e}", {"error": str(e)})


class ReadabilityGate(QAGate):
    """Check if tile is recognizable at small size (16px)."""
    
    def __init__(self, test_size: int = 16):
        super().__init__("Readability", "Tile recognizable at 16px")
        self.test_size = test_size
        
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() != ".png":
            return self._skip("Not a PNG file")
        

            
        try:
            from PIL import Image
            
            img = Image.open(asset_path)
            # Downscale to 16px with nearest neighbor
            small = img.resize((self.test_size, self.test_size), Image.NEAREST)
            # Upscale back to compare
            upscaled = small.resize(img.size, Image.NEAREST)
            
            # Calculate difference
            from PIL import ImageChops
            diff = ImageChops.difference(img, upscaled)
            diff_array = np.array(diff)
            diff_score = np.mean(diff_array) / 255.0
            
            if diff_score < 0.3:
                return self._pass(f"Readable at {self.test_size}px (diff: {diff_score:.2f})", 
                                {"diff_score": diff_score})
            else:
                return self._fail(f"Unreadable at {self.test_size}px (diff: {diff_score:.2f})", 
                                {"diff_score": diff_score})
        except Exception as e:
            return self._fail(f"Readability check error: {e}", {"error": str(e)})


def find_assets() -> List[Tuple[Path, Dict[str, Any]]]:
    """Find all generated assets to validate."""
    assets = []
    generated_dir = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"
    
    if not generated_dir.exists():
        return assets
    
    # Tiles - use rglob to find files in nested directories
    tiles_dir = generated_dir / "Tiles"
    if tiles_dir.exists():
        for tile_file in tiles_dir.rglob("*.png"):
            assets.append((tile_file, {
                "asset_type": "tile",
                "description": f"Resonance tile: {tile_file.parent.name}"
            }))
    
    # Ember sprites - use rglob to find files in nested directories (anim/direction/frame_XXX.png)
    ember_dir = generated_dir / "Sprites" / "Ember"
    if ember_dir.exists():
        for frame_file in ember_dir.rglob("*.png"):
            # Extract animation name from path (e.g., idle, walk, jump)
            rel_path = frame_file.relative_to(ember_dir)
            anim_name = rel_path.parts[0] if len(rel_path.parts) > 0 else "unknown"
            assets.append((frame_file, {
                "asset_type": "sprite",
                "description": f"Ember {anim_name} animation frame"
            }))
    
    # Effects - use rglob to find files in nested directories
    effects_dir = generated_dir / "Sprites" / "Effects"
    if effects_dir.exists():
        for effect_file in effects_dir.rglob("*.png"):
            assets.append((effect_file, {
                "asset_type": "effect",
                "description": f"Effect sprite: {effect_file.name}"
            }))
        
    return assets


def run_visual_qa() -> Dict[str, Any]:
    """Run all visual QA checks on generated assets."""
    print("=" * 60)
    print("Cascade Zero - Visual QA Pipeline")
    print("=" * 60)
    
    assets = find_assets()
    if not assets:
        print("⚠️  No assets found to validate")
        return {"passed": 0, "failed": 0, "warnings": 0, "total": 0, "results": []}
    
    print(f"🔍 Found {len(assets)} assets to validate\n")
    
    # Load palette if exists
    palette_path = PROJECT_ROOT / "shared" / "assets" / "palettes" / "apoc_palette.json"
    
    # Initialize gates
    gates = [
        VisualQualityGate(),
        PaletteConsistencyGate(palette_path, max_colors=20),
        TileSeamlessGate(tile_size=32),
        ReadabilityGate(test_size=16)
    ]
    
    results = []
    passed = failed = warnings = 0
    
    for asset_path, context in assets:
        print(f"🎨 Validating: {asset_path.relative_to(PROJECT_ROOT)}")
        
        for gate in gates:
            try:
                result = gate.run(asset_path, context)
                results.append({
                    "asset": str(asset_path.relative_to(PROJECT_ROOT)),
                    "gate": result.gate_name,
                    "result": result.result.value,
                    "message": result.message,
                    "details": result.details
                })
                
                if result.result == GateResult.PASS:
                    print(f"  ✅ {result.gate_name}: {result.message}")
                    passed += 1
                elif result.result == GateResult.FAIL:
                    print(f"  ❌ {result.gate_name}: {result.message}")
                    failed += 1
                elif result.result == GateResult.WARNING:
                    print(f"  ⚠️  {result.gate_name}: {result.message}")
                    warnings += 1
                else:
                    print(f"  ⏭️  {result.gate_name}: {result.message}")
                    
            except Exception as e:
                print(f"  💥 {gate.name} crashed: {e}")
                results.append({
                    "asset": str(asset_path.relative_to(PROJECT_ROOT)),
                    "gate": gate.name,
                    "result": "error",
                    "message": str(e)
                })
                failed += 1
    
    print("=" * 60)
    print(f"Summary: {passed} passed, {failed} failed, {warnings} warnings (Total: {passed + failed + warnings})")
    print("=" * 60)
    
    return {
        "passed": passed,
        "failed": failed,
        "warnings": warnings,
        "total": passed + failed + warnings,
        "results": results
    }


if __name__ == "__main__":
    result = run_visual_qa()
    sys.exit(0 if result["failed"] == 0 else 1)
