#!/bin/bash
# Exit on error
set -e

DATASET_PATH="dataset"
COLMAP_OUT="colmap_output"
SPARSE_OUT="$COLMAP_OUT/sparse"

COLMAP="/Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin/colmap"

echo "Step 1: Feature Extraction..."
$COLMAP feature_extractor \
    --database_path $COLMAP_OUT/database.db \
    --image_path $DATASET_PATH/images

echo "Step 2: Exhaustive Matching (Best for indoor)..."
$COLMAP exhaustive_matcher \
    --database_path $COLMAP_OUT/database.db

echo "Step 3: Sparse Reconstruction (Mapping)..."
mkdir -p $SPARSE_OUT
$COLMAP mapper \
    --database_path $COLMAP_OUT/database.db \
    --image_path $DATASET_PATH/images \
    --output_path $SPARSE_OUT

echo "Step 4: Converting to Text format (for colmap2nerf)..."
mkdir -p $SPARSE_OUT/0
$COLMAP model_converter \
    --input_path $SPARSE_OUT/0 \
    --output_path $SPARSE_OUT/0 \
    --output_type TXT

echo "Reconstruction complete. Check $SPARSE_OUT/0 for the text model."
