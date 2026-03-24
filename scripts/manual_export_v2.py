import torch
import numpy as np
from pathlib import Path
from nerfstudio.utils.eval_utils import eval_setup

# Environment setup
# Ensure compatibility with PyTorch 2.6+ checkpoint security
import torch.serialization
orig_load = torch.load
torch.load = lambda *args, **kwargs: orig_load(*args, **{**kwargs, 'weights_only': False})

def export_mapping_points(config_path, output_dir):
    """
    Processes a trained model to export high-quality 3D spatial data.
    """
    # 1. Load pipeline
    config, pipeline, checkpoint_path, step = eval_setup(
        Path(config_path),
        test_mode="inference",
    )
    pipeline.eval()
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. Sample Points manually to avoid DataManager bugs
    print("Sampling depth points from the model...")
    all_points = []
    all_colors = []
    
    # Use cameras from the dataset
    cameras = pipeline.datamanager.train_dataset.cameras
    num_cameras = len(cameras)
    points_per_cam = 500000 // num_cameras
    
    for i in range(num_cameras):
        camera = cameras[i:i+1].to(pipeline.device)
        # Generate rays
        ray_bundle = camera.generate_rays(camera_indices=0)
        
        # Subsample rays to keep it fast
        total_rays = ray_bundle.shape[0] * ray_bundle.shape[1]
        indices = torch.randint(0, total_rays, (points_per_cam,), device=pipeline.device)
        
        flat_rays = ray_bundle.flatten()
        sub_rays = flat_rays[indices]
        
        with torch.no_grad():
            outputs = pipeline.model.get_outputs_for_camera_ray_bundle(sub_rays)
        
        # Get depth and RGB
        if "depth" in outputs and "rgb" in outputs:
            depth = outputs["depth"]
            rgb = outputs["rgb"]
            
            # Convert depth to 3D points
            # P = origin + direction * depth
            origins = sub_rays.origins
            directions = sub_rays.directions
            points = origins + directions * depth
            
            # Filter by depth (remove empty space)
            mask = (depth > 0.1).squeeze()
            all_points.append(points[mask].cpu().numpy())
            all_colors.append(rgb[mask].cpu().numpy())
            
        print(f"Processed camera {i+1}/{num_cameras}")

    # 3. Save as PLY
    final_points = np.concatenate(all_points, axis=0)
    final_colors = np.concatenate(all_colors, axis=0)
    
    output_path = output_dir / "point_cloud_hq.ply"
    print(f"Saving {len(final_points)} points to {output_path}...")
    
    with open(output_path, 'w') as f:
        f.write("ply\nformat ascii 1.0\n")
        f.write(f"element vertex {len(final_points)}\n")
        f.write("property float x\nproperty float y\nproperty float z\n")
        f.write("property uchar red\nproperty uchar green\nproperty uchar blue\n")
        f.write("end_header\n")
        for i in range(len(final_points)):
            v = final_points[i]
            c = (final_colors[i] * 255).clip(0, 255).astype(np.uint8)
            f.write(f"{v[0]} {v[1]} {v[2]} {c[0]} {c[1]} {c[2]}\n")
    
    print("Export complete!")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, required=True)
    parser.add_argument("--output", type=str, required=True)
    args = parser.parse_args()
    
    export_mapping_points(args.config, args.output)
