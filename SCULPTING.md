# Sculpting and remeshing traps (checked on Blender 5.2)

- Sculpt brushes and filters need a live window: run them inside `temp_override` on a 3D viewport. In background mode (`blender -b`) brush strokes fail and `sculpt.mesh_filter` crashes Blender. There, move vertices with numpy through `foreach_get` and `foreach_set`, or use modifiers.
- `quadriflow_remesh` can return `CANCELLED` and leave the dense mesh in place. A single near-zero-length edge causes it, often from voxel remesh. Merge by distance or smooth lightly, retry and check the face count.
- Nearly half the vertices of a voxel remesh can be poles, so it is never the final mesh.
