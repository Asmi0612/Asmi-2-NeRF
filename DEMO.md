# 🎓 Professor Demo Guide

Show these three things to prove the mapping is working perfectly:

### 1. The Interactive 3D Model (The "Wow" Factor)
This shows the full NeRF reconstruction in your browser.
- **Step 1**: Run this command in your terminal:
  ```bash
  /Users/asmiashesharastogi/miniconda3/envs/nerf_mapping/bin/python scripts/launch_viewer.py --load-config $(find results/trained_models/nerf_data/nerfacto -name "config.yml" | sort -r | head -n 1)
  ```
- **Step 2**: Open [**http://localhost:7007**](http://localhost:7007) in Google Chrome.
- **Show off**: Rotate the scene, fly through it, and toggle the **"Depth Map"** view in the sidebar.

### 2. The 3D Point Cloud (The "Depth Points")
This proves the geometry is accurate.
- **File**: [colmap_points.ply](file:///Users/asmiashesharastogi/Downloads/Asmi%202/results/exports/colmap_points.ply)
- **Show off**: Open this file in **MeshLab** or **CloudCompare** to show the raw 3D data points.

### 3. The Automation (The "Technical" Work)
If they ask how you did it, show them the script you made:
- **File**: `scripts/process_iphone_video.sh`
- **Explain**: "I built a unified pipeline that automates frame extraction, COLMAP structure-from-motion, and NeRF training on an M4 Mac with Apple Silicon acceleration (MPS)."

---
**Status**: 
- **Frames**: 167 (from iPhone HQ)
- **Training**: 1500 iterations (100% complete)
- **Mapping**: Verified! 🚀
