#!/bin/bash
# ==========================================
#   NeRF Mapping Project: Exhibition Launch
# ==========================================

# 1. Configuration
PYTHON_BIN="/Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin/python"
VIEWER_PORT=7007

echo "Searching for latest trained model..."
LATEST_CONFIG=$(find results/trained_models -name "config.yml" | sort -r | head -n 1)

if [ -z "$LATEST_CONFIG" ]; then
    echo "Error: No trained model found in results/trained_models"
    exit 1
fi

echo "Found model: $LATEST_CONFIG"
echo "Starting Viewer on port $VIEWER_PORT..."

# 2. Open Browser (Mac specific)
# We wait a few seconds for the server to start
(sleep 5 && open -a "Google Chrome" "http://localhost:$VIEWER_PORT") &

# 3. Launch the Viewer
$PYTHON_BIN scripts/launch_viewer.py --load-config "$LATEST_CONFIG" --viewer.websocket-port $VIEWER_PORT
