# SPDX-License-Identifier: GPL-3.0-or-later
"""Export Blender's factory cube as an isolated transport test, never heritage data."""
from pathlib import Path
import sys
import bpy

destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if destination.name != "probe.glb" or destination.parent.name != "__probe__":
    raise ValueError("Unexpected probe target")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
cube = bpy.context.object
cube.name = "TEST_ONLY"
cube["evidence_id"] = "__probe__"
cube["evidence_level"] = "D"
cube["test_only"] = True
result = bpy.ops.export_scene.gltf(
    filepath=str(destination), export_format="GLB", export_extras=True,
    export_materials="NONE", export_animations=False, use_selection=True,
)
if "FINISHED" not in result:
    raise RuntimeError(result)
print("Probe export OK", bpy.app.version_string, "bpy", sys.version.split()[0])
