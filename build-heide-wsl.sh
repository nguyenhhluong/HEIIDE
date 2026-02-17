#!/bin/bash
set -e

# ==========================================
# HEIDE Build Script for WSL1/Ubuntu
# ==========================================

echo "=========================================="
echo "HEIDE Build Script for WSL1"
echo "=========================================="

# Detect hardware
CPU_CORES=$(nproc)
RAM_GB=$(free -g | awk '/^Mem:/{print $2}')

# Calculate optimal settings
NODE_MEM_GB=$((RAM_GB * 3 / 4))
if [ $NODE_MEM_GB -gt 14 ]; then NODE_MEM_GB=14; fi
if [ $NODE_MEM_GB -lt 4 ]; then NODE_MEM_GB=4; fi
NODE_MEMORY="${NODE_MEM_GB}000"

PARALLEL_TASKS=$((CPU_CORES * 3 / 4))
if [ $PARALLEL_TASKS -lt 1 ]; then PARALLEL_TASKS=1; fi

echo "Hardware Detected:"
echo "  CPU Cores: $CPU_CORES"
echo "  RAM: $RAM_GB GB"
echo "  Node.js Memory: $NODE_MEM_GB GB"
echo "  Parallel Tasks: $PARALLEL_TASKS"
echo ""

# Set environment
export NODE_OPTIONS="--max-old-space-size=$NODE_MEMORY"

# Navigate to heide-app
cd "$(dirname "$0")/heide-app"

# ==========================================
# Step 1: Install Dependencies
# ==========================================
echo ""
echo "=========================================="
echo "Step 1: Installing Dependencies"
echo "=========================================="

if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install --no-audit --no-fund --prefer-offline
else
    echo "Dependencies already installed."
fi

# ==========================================
# Step 2: Compile TypeScript
# ==========================================
echo ""
echo "=========================================="
echo "Step 2: Compiling TypeScript"
echo "=========================================="

npm run compile

# ==========================================
# Step 3: Build with Mangling
# ==========================================
echo ""
echo "=========================================="
echo "Step 3: Building with Mangling"
echo "=========================================="

npm run compile-build

# ==========================================
# Step 4: Minify
# ==========================================
echo ""
echo "=========================================="
echo "Step 4: Minifying"
echo "=========================================="

npm run minify-vscode

# ==========================================
# Complete
# ==========================================
echo ""
echo "=========================================="
echo "BUILD COMPLETE!"
echo "=========================================="
echo ""
echo "Output: heide-app/out-vscode/"
echo ""

# Show output files
ls -la out-vscode/*.js 2>/dev/null | head -5 || echo "Checking for executable..."
find out-vscode -name "*.exe" -o -name "code*.sh" 2>/dev/null | head -5
