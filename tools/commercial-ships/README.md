# Commercial ship art source

Original fictional merchant vessel exterior artwork. Static glTF only; artistic proportions, no operational systems. Generated in Blender 4.3.2. Each standalone script writes a GLB and a studio render into its own directory (gas script also accepts an output directory after --). Run in Blender background mode, for example: blender -b --factory-startup --python-exit-code 1 -P build_container.py. The scripts use only Blender/Python bundled libraries. Art is CC BY 4.0; credit AtlasForge 3D.

Nine ship-specific standalone artist scripts are included in this directory. Each exterior can be reproduced separately using Blender.

For the tug, run build_tug.py first, then batch_export.py to reproduce its final material-batched release GLB.
