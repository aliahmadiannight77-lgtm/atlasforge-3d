# AtlasForge Sandbox preview

Serve the included site locally from this directory with Python 3.

```sh
python -m http.server 8822 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8822/#studio in a WebGL 2 browser. A file URL cannot load the catalog. Existing SDK 0.1.6 URLs still select original files. The alternative URLs in integration examples will only work on the production domain after deployment.

## Workflow

- The registry keeps white previews in both themes. Open a model and choose Open in Sandbox, or use Simulation → 3D Sandbox for a preset. Use Back to model or Back to library to leave the scene.
- Drag from Add model or tap to add. Drag an object to reposition, drag empty space to orbit, pinch or scroll to zoom. Reset reframes the preset. There is a 16-object cap. Sizes are illustrative.
- Use Object to adjust transforms, paint and motion. For a marking, choose a number or flag and tap a flat surface. Each object can hold one flat marking. Paint changes selected materials. These overrides and procedural motions are scene-only.
- Scene offers ocean, apron and transparent backgrounds. Use Cutout and PNG for transparent 1920 × 1080 or 3840 × 2160 exports. Exports have a fixed widescreen aspect and may frame differently from a phone. High resolution depends on available GPU memory.
- Save stores one scene in browser storage on this origin. Restore replaces the current scene. Favorites also stay on the device. Collection ZIP includes original models and their attribution. The quality selector on asset pages controls individual previews, downloads and checksums.
- Touch vibration requests 12 ms on supported browsers. The navigation toggle remembers the setting. iOS Safari does not support this API. AR depends on browser, device and secure hosting. Neither feature requires access for ordinary browsing.

## Maintenance

Three.js 0.180.0 and fflate 0.8.4 are lazy, locally bundled modules. Their MIT notices are under dist/assets/vendor. Run `sh tools/vendor.sh` to rebuild. Blender 4.3.2 and Python 3 were used for the variants.

```sh
blender -b -t 2 --python-exit-code 1 -P tools/refine.py
python tools/deduplicate.py
python tools/variants.py
blender -b -t 2 --python-exit-code 1 -P tools/verify.py
```

Variants are adaptations of the corresponding artwork in dist/catalog.json under each entry's license. Preserve its credit and license link and indicate modifications. The Detailed pass uses selective bevels, surface textures, UVs and part segmentation. Changes vary by model. Lightweight versions simplify geometry and omit embedded textures. These are artistic exterior models. No real-world dimensions or engineering accuracy are implied. The original files and package remain separate.

## Navigation smoke test

With the local server running on port 8822 and Playwright available to Node, run `node tools/test-routes.cjs`. Set CHROMIUM to a system executable if needed. SHOTS_DIR optionally points to an existing directory for screenshots. The test checks white previews, category filtering, lazy scene loading, placing a model and returning to the registry on desktop and a narrow touch layout.
