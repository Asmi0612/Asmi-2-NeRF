import torch
import numpy as np
import sys
import os

# Monkeypatch torch.load to bypass PyTorch 2.6+ security changes
orig_load = torch.load
def hooked_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return orig_load(*args, **kwargs)
torch.load = hooked_load
print("✓ Applied PyTorch 2.6 security fix.")

from nerfstudio.scripts.viewer.run_viewer import entrypoint

if __name__ == "__main__":
    # Remove this script from argv so tyro doesn't get confused
    if len(sys.argv) > 0 and "launch_viewer.py" in sys.argv[0]:
        sys.argv[0] = "ns-viewer"
    
    entrypoint()
