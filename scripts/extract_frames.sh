#!/bin/bash
# Usage: ./scripts/extract_frames.sh my_video.mp4 3
# The second argument is the FPS (default is 3)

VIDEO_FILE=$1
FPS=${2:-3}

if [ -z "$VIDEO_FILE" ]; then
    echo "Error: No video file provided."
    echo "Usage: ./scripts/extract_frames.sh [video_file] [fps]"
    exit 1
fi

mkdir -p dataset/images
echo "Extracting frames from $VIDEO_FILE at $FPS fps..."

ffmpeg -i "$VIDEO_FILE" -vf "fps=$FPS,scale=min(1920\,iw):-1" -q:v 2 dataset/images/frame_%04d.png

echo "Extraction complete. Frames are in dataset/images/"
