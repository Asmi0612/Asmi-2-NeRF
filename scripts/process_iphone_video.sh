#!/bin/bash
set -e

VIDEO_PATH="/Users/asmiashesharastogi/Downloads/IMG_3295.MOV"
DATASET_PATH="dataset"
COLMAP_OUT="colmap_output"
SPARSE_OUT="$COLMAP_OUT/sparse"
COLMAP_BIN="/Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin/colmap"
NS_BIN="/Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin"
PYTHON_BIN="/usr/local/bin/python3"

echo "Step 1: Cleaning old data..."
rm -rf "$DATASET_PATH/images"/*
rm -rf "$DATASET_PATH/videos"/*
rm -f "$COLMAP_OUT/database.db"
rm -rf "$COLMAP_OUT/sparse"/*

echo "Step 2: Copying iPhone video..."
cp "$VIDEO_PATH" "$DATASET_PATH/videos/iphone_hq.mov"

echo "Step 3: Extracting 5 frames per second (167 frames)..."
ffmpeg -i "$DATASET_PATH/videos/iphone_hq.mov" -vf "fps=5" "$DATASET_PATH/images/frame_%04d.jpg" -hide_banner -loglevel error

echo "Step 4: Running COLMAP Reconstruction..."
bash scripts/run_colmap.sh

echo "Step 5: Converting to NeRF format..."
$PYTHON_BIN scripts/colmap2nerf.py --images_path "$DATASET_PATH/images"

echo "Step 6: Syncing images to nerf_data..."
mkdir -p nerf_data/images
rm -rf nerf_data/images/*
cp -r dataset/images/* nerf_data/images/

echo "Step 7: Starting NeRF Training (1500 iters)..."
$NS_BIN/ns-train nerfacto \
    --data nerf_data \
    --max-num-iterations 1500 \
    --output-dir results/trained_models \
    --machine.device-type mps \
    --viewer.quit-on-train-completion True

echo "Step 8: Exporting Point Cloud..."
LATEST_CONFIG=$(find results/trained_models/nerf_data/nerfacto -name "config.yml" | sort -r | head -n 1)
$NS_BIN/ns-export pointcloud --load-config "$LATEST_CONFIG" --output-dir results/exports --num-points 1000000 --remove-outliers True
