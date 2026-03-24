import os
import json
import numpy as np
import argparse

def qvec2rotmat(qvec):
    return np.array([
        [1 - 2 * qvec[2]**2 - 2 * qvec[3]**2,
         2 * qvec[1] * qvec[2] - 2 * qvec[0] * qvec[3],
         2 * qvec[1] * qvec[3] + 2 * qvec[0] * qvec[2]],
        [2 * qvec[1] * qvec[2] + 2 * qvec[0] * qvec[3],
         1 - 2 * qvec[1]**2 - 2 * qvec[3]**2,
         2 * qvec[2] * qvec[3] - 2 * qvec[0] * qvec[1]],
        [2 * qvec[1] * qvec[3] - 2 * qvec[0] * qvec[2],
         2 * qvec[2] * qvec[3] + 2 * qvec[0] * qvec[1],
         1 - 2 * qvec[1]**2 - 2 * qvec[2]**2]
    ])

def colmap_to_json(colmap_path, output_json, images_path):
    # Paths to COLMAP text files
    cam_file = os.path.join(colmap_path, "cameras.txt")
    img_file = os.path.join(colmap_path, "images.txt")
    
    if not os.path.exists(cam_file) or not os.path.exists(img_file):
        print(f"Error: Could not find cameras.txt or images.txt in {colmap_path}")
        return

    # 1. Parse Cameras
    cameras = {}
    with open(cam_file, "r") as f:
        for line in f:
            if line.startswith("#") or not line.strip(): continue
            parts = line.split()
            cam_id = int(parts[0])
            model = parts[1]
            width = int(parts[2])
            height = int(parts[3])
            params = [float(x) for x in parts[4:]]
            
            # Simple Radial or Pinhole logic (most common)
            if model == "PINHOLE":
                fl_x, fl_y, cx, cy = params
            elif model == "SIMPLE_RADIAL":
                fl_x = fl_y = params[0]
                cx, cy = params[1], params[2]
            else:
                fl_x = fl_y = params[0] # Fallback
                cx, cy = width/2, height/2

            cameras[cam_id] = {
                "w": width, "h": height,
                "fl_x": fl_x, "fl_y": fl_y,
                "cx": cx, "cy": cy
            }

    # 2. Parse Images (Poses)
    frames = []
    with open(img_file, "r") as f:
        lines = f.readlines()
        for i in range(0, len(lines)):
            line = lines[i].strip()
            if line.startswith("#") or not line: continue
            
            # Lines come in pairs in COLMAP: [Image Info / Poses] followed by [Points]
            # We only care about the first line of the pair
            parts = line.split()
            if len(parts) < 10: continue
            
            # Skip the points line (every other line after header)
            if i % 2 == 1: continue 

            image_id = int(parts[0])
            qvec = np.array([float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])])
            tvec = np.array([float(parts[5]), float(parts[6]), float(parts[7])])
            cam_id = int(parts[8])
            name = parts[9]

            # Rotation matrix from quaternion
            R = qvec2rotmat(qvec)
            
            # Transform from World-to-Camera (COLMAP) to Camera-to-World
            # T_cw = [R | t]
            # T_wc = [R.T | -R.T @ t]
            T_cw = np.eye(4)
            T_cw[:3, :3] = R
            T_cw[:3, 3] = tvec
            T_wc = np.linalg.inv(T_cw)

            # FLIP COORDINATES: COLMAP (Right, Down, Forward) -> NeRF (Right, Up, Back)
            # This is a 180-degree rotation around the X-axis
            flip_mat = np.array([
                [1, 0, 0, 0],
                [0, -1, 0, 0],
                [0, 0, -1, 0],
                [0, 0, 0, 1]
            ])
            T_wc_nerf = T_wc @ flip_mat

            frame_data = {
                "file_path": os.path.join("images", name),
                "transform_matrix": T_wc_nerf.tolist()
            }
            frames.append(frame_data)

    # 3. Create Final JSON
    # Assuming all images share the same camera for simplicity
    cam = cameras[list(cameras.keys())[0]]
    out = {
        "fl_x": cam["fl_x"],
        "fl_y": cam["fl_y"],
        "cx": cam["cx"],
        "cy": cam["cy"],
        "w": cam["w"],
        "h": cam["h"],
        "camera_model": "OPENCV",
        "frames": frames
    }

    with open(output_json, "w") as f:
        json.dump(out, f, indent=4)
    print(f"Successfully wrote {output_json} with {len(frames)} frames.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_ID = "colmap2nerf"
    parser.add_argument("--colmap_path", default="colmap_output/sparse/0", help="Path to COLMAP sparse folder")
    parser.add_argument("--output_json", default="nerf_data/transforms.json", help="Path to output transforms.json")
    parser.add_argument("--images_path", default="dataset/images", help="Path to images")
    args = parser.parse_args()
    
    colmap_to_json(args.colmap_path, args.output_json, args.images_path)
