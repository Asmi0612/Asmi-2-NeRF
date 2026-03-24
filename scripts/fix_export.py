import torch
import numpy as np
from nerfstudio.scripts.exporter import entrypoint

# Fix for PyTorch 2.6+ security changes
try:
    from torch.serialization import add_safe_globals
    add_safe_globals([np.core.multiarray.scalar])
    print("Added numpy.core.multiarray.scalar to safe globals.")
except ImportError:
    pass

if __name__ == "__main__":
    entrypoint()
