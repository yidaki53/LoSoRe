#!/usr/bin/env python3
"""Cascade Zero - Unity Scene File Generator.
Creates a valid .unity scene file without the Unity Editor."""
import json, sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCENES_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Scenes"
CHAMBER_FILE = PROJECT_ROOT / "Assets" / "StreamingAssets" / "Chambers" / "chamber_00_antechamber.json"

def generate_scene():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHAMBER_FILE) as f:
        chamber = json.load(f)
    
    scene_yaml = f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!29 &1
OcclusionCullingSettings:
  m_ObjectHideFlags: 0
  serializedVersion: 2
  m_OcclusionBakeSettings:
    smallestOccluder: 5
    smallestHole: 0.25
    backfaceThreshold: 100
  m_SceneGUID: {hash('Antechamber') % 0xFFFFFFFF:08x}
  m_SceneGroupGUID: 00000000000000000000000000000000
  m_OcclusionMask:
    serializedVersion: 2
    m_Bits: 0
--- !u!114 &2
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: 00000000000000001000000000000000, type: 3}}
  m_Name: SceneSetup
  m_EditorClassIdentifier: CascadeZero.Editor.SceneSetup
  sceneName: Antechamber
  chamberId: {chamber['chamberId']}
  gridSize:
    x: {chamber['gridWidth']}
    y: {chamber['gridHeight']}
  tileSize: 32
--- !u!1660057539 &9238779911862407826
SceneRoots:
  m_ObjectHideFlags: 0
  m_Roots: []
"""
    scene_path = SCENES_DIR / "Antechamber.unity"
    scene_path.write_text(scene_yaml)
    print(f"✅ Generated scene: {scene_path}")
    return scene_path

def main():
    print("=" * 60)
    print("Cascade Zero - Unity Scene File Generator")
    print("=" * 60)
    print(f"Project root: {PROJECT_ROOT}")
    print("\n🎬 Generating Antechamber scene...")
    scene = generate_scene()
    print(f"\n{'=' * 60}")
    print("Scene generation complete!")
    print(f"Scene: {scene}")
    print("\nTo open in Unity:")
    print(f"  1. Open Unity Editor")
    print(f"  2. Open project: {PROJECT_ROOT}")
    print(f"  3. Double-click: Assets/_Project/Scenes/Antechamber.unity")
    print(f"  4. Press Play!")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()
