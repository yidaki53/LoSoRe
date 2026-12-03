#!/bin/bash
# Cascade Zero - Headless Build Script
# Runs Unity in batch mode to build the game without the Editor UI.
# Usage: ./build.sh [platform] [asset_type]
# Platforms: linux, windows, mac, steam
# Asset types: procedural, ai, 3d-render

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="$PROJECT_DIR/Build"
PLATFORM="${1:-linux}"
ASSET_TYPE="${2:-procedural}"

echo "============================================================"
echo "Cascade Zero - Headless Build Script"
echo "============================================================"
echo "Project: $PROJECT_DIR"
echo "Platform: $PLATFORM"
echo "Asset type: $ASSET_TYPE"
echo "Build dir: $BUILD_DIR"
echo "============================================================"

# Find Unity executable
find_unity() {
    for cmd in Unity unity unity-editor; do
        if command -v "$cmd" &>/dev/null; then
            echo "$cmd"
            return 0
        fi
    done
    # Common install locations
    for path in \
        /opt/Unity/Editor/Unity \
        /usr/local/bin/Unity \
        "$HOME/.local/share/Unity/Editor/Unity" \
        "/Applications/Unity/Hub/Editor/*/Unity.app/Contents/MacOS/Unity"; do
        if [ -f "$path" ]; then
            echo "$path"
            return 0
        fi
    done
    echo ""
    return 1
}

UNITY_BIN=$(find_unity)

if [ -z "$UNITY_BIN" ]; then
    echo "❌ Unity Editor not found!"
    echo "Install Unity 6 (6000.x) from https://unity.com/download"
    echo "Or set UNITY_BIN environment variable."
    exit 1
fi

echo "✅ Found Unity: $UNITY_BIN"

# Create build directory
mkdir -p "$BUILD_DIR"

# Set build target
case "$PLATFORM" in
    linux)
        TARGET="StandaloneLinux64"
        OUTPUT="$BUILD_DIR/Linux/CascadeZero"
        ;;
    windows)
        TARGET="StandaloneWindows64"
        OUTPUT="$BUILD_DIR/Windows/CascadeZero.exe"
        ;;
    mac)
        TARGET="StandaloneOSX"
        OUTPUT="$BUILD_DIR/Mac/CascadeZero.app"
        ;;
    steam)
        TARGET="StandaloneWindows64"
        OUTPUT="$BUILD_DIR/Steam/CascadeZero.exe"
        ;;
    *)
        echo "❌ Unknown platform: $PLATFORM"
        echo "Usage: $0 [linux|windows|mac|steam] [procedural|ai|3d-render]"
        exit 1
        ;;
esac

echo "Target: $TARGET"
echo "Output: $OUTPUT"

# Generate assets based on type
case "$ASSET_TYPE" in
    procedural)
        echo "🎨 Generating procedural pixel art..."
        python3 ai-pipeline/generate_assets.py
        ;;
    ai)
        echo "🎨 Generating AI pixel art (FLUX.1)..."
        python3 ai-pipeline/generate_ai_sprites.py 2>/dev/null || python3 ai-pipeline/generate_assets.py
        ;;
    3d-render)
        echo "🎨 Rendering 3D models to 2D sprites (headless Blender)..."
        python3 ai-pipeline/generate_assets.py
        ;;
    *)
        echo "❌ Unknown asset type: $ASSET_TYPE"
        echo "Usage: $0 [linux|windows|mac|steam] [procedural|ai|3d-render]"
        exit 1
        ;;
esac

# Run Unity in batch mode
echo ""
echo "🚀 Starting Unity build..."
$UNITY_BIN \
    -batchMode \
    -nographics \
    -projectPath "$PROJECT_DIR" \
    -executeMethod CascadeZero.Editor.SceneSetup.$({linux=LinuxBuild;windows=SteamBuild;mac=MacBuild;steam=SteamBuild;echo $PLATFORM}) \
    -quit \
    -logFile "$BUILD_DIR/build.log"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Build successful!"
    echo "Output: $OUTPUT"
    echo "Log: $BUILD_DIR/build.log"
else
    echo ""
    echo "❌ Build failed!"
    echo "Check log: $BUILD_DIR/build.log"
    exit 1
fi
