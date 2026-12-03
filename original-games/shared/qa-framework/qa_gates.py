#!/usr/bin/env python3
"""
QA Gates Framework for AI-Generated Game Assets - Core Classes.
"""

from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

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

@dataclass
class QASessionResult:
    asset_type: str
    asset_name: str
    results: List[QAGateResult]
    overall: GateResult
    
    @property
    def passed(self) -> bool:
        return self.overall == GateResult.PASS
    
    @property
    def failures(self) -> List[QAGateResult]:
        return [r for r in self.results if r.result == GateResult.FAIL]
    
    @property
    def warnings(self) -> List[QAGateResult]:
        return [r for r in self.results if r.result == GateResult.WARNING]

class QAGate(ABC):
    """Base class for all QA gates."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        pass
    
    def _pass(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
        return QAGateResult(self.name, GateResult.PASS, message, details or {}, artifacts or [])
    
    def _fail(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
        return QAGateResult(self.name, GateResult.FAIL, message, details or {}, artifacts or [])
    
    def _warn(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
        return QAGateResult(self.name, GateResult.WARNING, message, details or {}, artifacts or [])
    
    def _skip(self, message: str, details: Dict = None) -> QAGateResult:
        return QAGateResult(self.name, GateResult.SKIP, message, details or {})

# =============================================================================
# GRAPHICS GATES
# =============================================================================

class PaletteConsistencyGate(QAGate):
    def __init__(self, palette_path: Path, max_colors: int = 256):
        super().__init__("PaletteConsistency", "Asset uses only approved palette colors")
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
    
    def run(self, asset_path: Path, context: Dict) -> QAGateResult:
        if not self.approved_colors:
            return self._warn("No approved palette loaded, skipping check")
        
        if asset_path.suffix.lower() == ".png":
            try:
                from PIL import Image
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
                    return self._pass(f"All {len(used_colors)} colors in approved palette")
                else:
                    return self._warn("Image not in palette mode, skipping palette check")
            except ImportError:
                return self._warn("PIL not installed, skipping palette check")
        
        return self._skip("Not a PNG file")

class TileSeamlessGate(QAGate):
    def __init__(self, tile_size: int = 32):
        super().__init__("TileSeamless", "Tile edges match for seamless tiling")
        self.tile_size = tile_size
    
    def run(self, asset_path: Path, context: Dict) -> QAGateResult:
        if asset_path.suffix.lower() != ".png":
            return self._skip("Not a PNG file")
        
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
        except ImportError:
            return self._warn("PIL/numpy not installed, skipping seam check")