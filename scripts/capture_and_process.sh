# ==========================================
#   Indoor Mapping Project: Capture Tool
# ==========================================

# 1. Device Selection
echo "Which camera do you want to use?"
echo "1) MacBook Air Camera (Built-in)"
echo "2) iPhone Camera (Continuity)"
read -p "Choose 1 or 2: " choice

if [ "$choice" == "1" ]; then
    DEV_ID="0"
    CAM_NAME="MacBook_Camera"
elif [ "$choice" == "2" ]; then
    DEV_ID="1"
    CAM_NAME="iPhone_Camera"
else
    echo "Invalid choice. Exiting."
    exit 1
fi

# 2. Capture Duration
read -p "How many seconds do you want to record? (Default 20): " duration
duration=${duration:-20}

# 3. Start Capture
VIDEO_FILE="$DATASET_PATH/videos/capture_${CAM_NAME}_$(date +%s).mp4"
mkdir -p "$DATASET_PATH/videos"
mkdir -p "$DATASET_PATH/images"

echo "Ready? Get your object in frame. Recording starts in 3 seconds..."
sleep 1; echo "3..."; sleep 1; echo "2..."; sleep 1; echo "1..."; sleep 1;

echo "--- RECORDING STARTED ($duration seconds) ---"
ffmpeg -f avfoundation -r 30 -i "$DEV_ID:none" -t $duration "$VIDEO_FILE" -hide_banner -loglevel error

echo "--- RECORDING COMPLETE ---"

# 4. Frame Extraction
echo "Extracting frames at 5 fps..."
rm -rf "$DATASET_PATH/images"/*
ffmpeg -i "$VIDEO_FILE" -vf "fps=5" "$DATASET_PATH/images/frame_%04d.jpg" -hide_banner -loglevel error

# 5. COLMAP Processing
echo "Starting COLMAP reconstruction (this may take a few minutes)..."
rm -f "$COLMAP_OUT/database.db"
mkdir -p "$SPARSE_OUT"

bash scripts/run_colmap.sh

# 6. NeRF Conversion
echo "Converting to NeRF data format..."
$PYTHON_BIN scripts/colmap2nerf.py --images_path "$DATASET_PATH/images"

echo ""
echo "=========================================="
echo " SUCCESS: Data processing complete."
echo " Ready for training."
echo " Output: nerf_data/transforms.json"
echo "=========================================="
