import torch
import numpy as np
from pathlib import Path
import torch.serialization

# Monkeypatch torch.load to bypass PyTorch 2.6+ security changes
# This is safe here because we trust the model we just trained.
orig_load = torch.load
def hooked_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return orig_load(*args, **kwargs)
torch.load = hooked_load
print("Monkeypatched torch.load to use weights_only=False")

from nerfstudio.utils.eval_utils import eval_setup

def manual_export(config_path, output_dir):
    # 1. Load config and model
    # The monkeypatch above will catch the internal torch.load call
    config, pipeline, checkpoint_path, step = eval_setup(
        Path(config_path),
        test_mode="inference",
    )
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. Generate point cloud
    from nerfstudio.exporter.exporter_utils import generate_point_cloud
    print("Generating point cloud...")
    pcd = generate_point_cloud(
        pipeline=pipeline,
        num_points=500000,
        remove_outliers=True,
    )
    
    # 3. Save as PLY using basic file writing
    output_path = output_dir / "point_cloud_hq.ply"
    print(f"Saving to {output_path}...")
    
    with open(output_path, 'w') as f:
        f.write("ply\nformat ascii 1.0\n")
        f.write(f"element vertex {len(pcd.vertices)}\n")
        f.write("property float x\nproperty float y\nproperty float z\n")
        f.write("property uchar red\nproperty uchar green\nproperty uchar blue\n")
        f.write("end_header\n")
        for i in range(len(pcd.vertices)):
            v = pcd.vertices[i]
            # Convert colors from [0,1] float to [0,255] uint8
            c = (pcd.colors[i] * 255).clip(0, 255).astype(np.uint8)
            f.write(f"{v[0]} {v[1]} {v[2]} {c[0]} {c[1]} {c[2]}\n")
    
    print(f"Export complete: {output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, required=True)
    parser.add_argument("--output", type=str, required=True)
    args = parser.parse_args()
    
    manual_export(args.config, args.output)
