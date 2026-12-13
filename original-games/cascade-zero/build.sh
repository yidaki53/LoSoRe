#!/bin/bash
# Cascade Zero - Headless Build Script
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="$PROJECT_DIR/Build"
PLATFORM="${1:-linux}"

echo "============================================================"
echo "Cascade Zero - Headless Build Script"
echo "============================================================"
echo "Project: $PROJECT_DIR"
echo "Platform: $PLATFORM"
echo "Build dir: $BUILD_DIR"
echo "============================================================"

# Find Unity executable
UNITY_BIN=""
for path in \
    "/home/robin/Unity/Hub/Editor/6000.6.12f1/Editor/Unity" \
    "/opt/Unity/Editor/Unity" \
    "/usr/local/bin/Unity"; do
    if [ -f "$path" ]; then
        UNITY_BIN="$path"
        break
    fi
done

if [ -z "$UNITY_BIN" ]; then
    echo "❌ Unity Editor not found!"
    exit 1
fi

echo "✅ Found Unity: $UNITY_BIN"
mkdir -p "$BUILD_DIR"

case "$PLATFORM" in
    linux)
        TARGET="StandaloneLinux64"
        OUTPUT="$BUILD_DIR/Linux/CascadeZero"
        ;;
    *)
        echo "❌ Unknown platform: $PLATFORM"
        exit 1
        ;;
esac

echo "Target: $TARGET"
echo "Output: $OUTPUT"

echo "🎨 Assets already generated from previous run - skipping Blender pipeline"

echo ""
echo "🚀 Starting Unity build..."
$UNITY_BIN \
    -batchMode \
    -nographics \
    -projectPath "$PROJECT_DIR" \
    -quit \
    -logFile "$BUILD_DIR/build.log"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Build successful!"
    echo "Output: $OUTPUT"
else
    echo ""
    echo "❌ Build failed!"
    echo "Check log: $BUILD_DIR/build.log"
    exit 1
fi
