# Indoor Mapping NeRF Project

Building an indoor 3D mapping pipeline: Capture -> SfM (COLMAP) -> NeRF (Nerfstudio) -> Visualization.

## Project Structure
- `dataset/`: Raw images and videos.
- `colmap_output/`: COLMAP database and sparse/dense models.
- `nerf_data/`: Formatted data for Nerfstudio (images + `transforms.json`).
- `scripts/`: Python and Shell scripts for processing.
- `results/`: Trained models, renders, and exported PCDs.

## Current Milestone: M0 - Project Setup
- [x] Create directory structure.
- [ ] M1: Data Capture/Selection.
- [ ] M2: Frame Extraction.
- [ ] M3: COLMAP Reconstruction.
- [ ] M4: Data Conversion.
- [ ] M5: Nerfstudio Training.
- [ ] M6: Visualization & Export.
