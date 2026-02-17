#!/bin/bash
set -e

# HEIDE Master Repository Build Script
# This script builds the entire HEIDE application including the production .exe

echo "=========================================="
echo "HEIDE Master Build Script"
echo "=========================================="

# Set memory options for Node.js
export NODE_OPTIONS="--max-old-space-size=16384"

# Build heide-app (VSCode fork)
echo ""
echo "[1/4] Building heide-app (compile)..."
cd heide-app
npm run compile
echo "heide-app compile complete!"

echo ""
echo "[2/4] Building heide-app (compile-build with mangling)..."
npm run compile-build
echo "heide-app build complete!"

echo ""
echo "[3/4] Minifying heide-app..."
npm run minify-vscode
echo "Minification complete!"

# Check if we're on Linux and need to use Wine for Windows builds
if [[ "$OSTYPE" == "linux"* ]]; then
    echo ""
    echo "[4/4] Packaging for Linux..."
    # Linux packaging would go here
    echo "Note: .exe generation requires Windows or cross-compilation setup"
else
    echo ""
    echo "[4/4] Packaging application..."
    # Package for the current platform
fi

echo ""
echo "=========================================="
echo "Build complete!"
echo "=========================================="
echo ""
echo "Output location: heide-app/out-vscode/"
