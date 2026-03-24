import open3d as o3d
import sys
import os

def visualize_model(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    print(f"Loading {file_path} for visualization...")
    
    # Load data for visualization
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in ['.ply', '.pcd']:
        pcd = o3d.io.read_point_cloud(file_path)
        o3d.visualization.draw_geometries([pcd], window_name="Mapping Result")
    elif ext in ['.obj', '.stl']:
        mesh = o3d.io.read_mesh(file_path)
        mesh.compute_vertex_normals()
        o3d.visualization.draw_geometries([mesh], window_name="Mapping Result")
    else:
        print("Unsupported file format. Use .ply, .pcd, .obj, or .stl")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/view_results.py [path_to_model_file]")
    else:
        visualize_model(sys.argv[1])
