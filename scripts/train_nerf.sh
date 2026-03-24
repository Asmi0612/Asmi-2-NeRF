#!/bin/bash
# Usage: ./scripts/train_nerf.sh

# 1. Convert COLMAP output to Nerfstudio format if not already done
if [ ! -f "nerf_data/transforms.json" ]; then
    echo "Converting COLMAP output to transforms.json..."
    python3 scripts/colmap2nerf.py --colmap_path colmap_output/sparse/0 --output_json nerf_data/transforms.json
fi

NS_BIN="/Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin"

# 2. Run Training
echo "Starting Nerfstudio training..."
$NS_BIN/ns-train nerfacto \
    --data nerf_data \
    --max-num-iterations 1500 \
    --output-dir results/trained_models \
    --machine.device-type mps \
    --viewer.quit-on-train-completion True

echo "Training complete. Exporting point cloud (depth points)..."
# Find the latest config.yml
LATEST_CONFIG=$(find results/trained_models/nerf_data/nerfacto -name "config.yml" | sort -r | head -n 1)

if [ -z "$LATEST_CONFIG" ]; then
    echo "Error: Could not find trained model config."
    exit 1
fi

echo "Using config: $LATEST_CONFIG"
$NS_BIN/ns-export pointcloud \
    --load-config "$LATEST_CONFIG" \
    --output-dir results/exports \
    --num-points 1000000 \
    --remove-outliers True \
    --normal-method open3d
