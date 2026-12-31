# AtlasForge Sandbox preview

Serve the included site locally from this directory with Python 3.

```sh
python -m http.server 8822 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8822/#studio in a WebGL 2 browser. A file URL cannot load the catalog. Existing SDK 0.1.6 URLs still select original files. The alternative URLs in integration examples will only work on the production domain after deployment.

## Workflow

- The registry keeps white previews in both themes. Open a model and choose Open in Sandbox, or use Simulation → 3D Sandbox for a preset. Use Back to model or Back to library to leave the scene.
- Drag from Add model or tap to add. Drag an object to reposition, drag empty space to orbit, pinch or scroll to zoom. Reset reframes the preset. There is a 48-object cap. Sizes are illustrative.
- Use Object to adjust transforms, paint and motion. For a marking, choose a number or flag and tap a flat surface. Each object can hold one flat marking. Paint changes selected materials. These overrides and procedural motions are scene-only.
- Scene offers World, ocean, desert, apron and transparent backgrounds. Use Cutout and PNG for transparent 1920 × 1080 or 3840 × 2160 exports. Exports have a fixed widescreen aspect and may frame differently from a phone. High resolution depends on available GPU memory.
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

## Tracked series preview

Open `#studio/arden` or use Simulation → Tank simulator. Ten designs share the same game-space movement model. To try a different vehicle, choose Tank in the Object tab. Replacing the selected vehicle keeps its location and viewing settings and removes its marking.

- Hold W or S to move. Hold A or D to turn. On phones use the four on-screen arrow buttons, including two at once. Drag empty space to orbit. Follow translates the camera with the vehicle, Free lets it move out of view. Reset reframes the selected vehicle.
- The turret slider rotates the upper assembly independently. Scene → Playback changes animation speed. Performance reduces pixel density and disables shadows. High increases pixel density. Rendering settings are local to the current session.
- Driving works on Desert and Apron, plus the World surface described below. The central area is level and standard preset driving is bounded to ±56 scene units on each axis. Distant dunes are decorative. Wheels turn with translation. A bounded buffer stores recent sand impressions. Tire marks, velocity and wheel phase reset on restore. Other objects do not block travel. There is no physical suspension, continuous belt articulation, weapons simulation or combat.
- Motion uses bounded substeps at most 1/120 second long. The 100 ms frame cap limits jumps after stalls. Playground time can lag wall time on very slow renderers.
- The ten GLBs have independent Turret and RoadWheel nodes. Each design ships with original, lightweight and detailed geometry. Rebuild using Blender 4.3.2 with `blender -b -t 2 --python-exit-code 1 -P tools/armor.py`, then `python tools/armor-index.py`, then the deduplication, metadata and verification commands above. Repack the SDK from sdk/ when the catalog changes.
- Run `node tools/test-motion.mjs` with Node 24 and `node tools/test-pickers.cjs` plus `node tools/test-armor.cjs` with the same setup as the navigation test. The latter emulates touch in Chromium.

## Coastal playground preview

Open `#studio/world` for the editable map. A tile is 24 scene units wide. The board spans 384 × 384 units. Select Map, then choose a brush and drag over the chart or move the cursor with arrow keys and press Enter. Move camera recenters the view and new model placement. Undo paint restores the last stroke. Save and Restore include the terrain, camera and the scene's models in one local slot. Loads also accept older scenes without map data. A fresh coastal preset resets terrain.

The world uses a textured height field with a blended shoreline and batched tree geometry. Object heights follow the terrain at their center. Large objects may straddle a slope or shore. Trees and other objects do not block travel. The sea stops tank movement at the center point. The scene supports 48 models, with actual frame rates dependent on device memory and GPU.

The tracked controls include Q / E for independent turret rotation and F for an arcade shot. Touch users can hold the curved arrows and Fire. The amber shot, trail and impact burst are temporary scene effects. They do not model real ballistics, targeting or damage. There is no combat or aircraft firing. The new aircraft carry decorative models only. Carrier propellers rotate in Mechanical mode. Inspect them below the waterline in the white asset viewer using Propellers.

### Rebuild

From the repository root, using Blender 4.3.2 and Python 3, run

```sh
blender -b -t 2 --python-exit-code 1 -P tools/exhibits.py
blender -b -t 2 --python-exit-code 1 -P tools/flightdeck.py
python tools/exhibit-index.py
python tools/deduplicate.py
python tools/variants.py
python tools/test-exhibits.py
blender -b -t 2 --python-exit-code 1 -P tools/verify.py
(cd sdk && npm pack --pack-destination ../dist/downloads)
```

With the local server and Playwright installed, run `node tools/test-world.cjs` and `node tools/test-arcade.cjs`. Set CHROMIUM to the local Chromium executable and optionally SHOTS_DIR to a writable folder.

### Aircraft visual references

The hand-authored mesh silhouettes and procedural paint use public photographs for visual reference. No photography or third-party model is embedded. Markings, colors and underwing props are artistic interpretations and may differ from specific variants.

- [F-14 Tomcat](https://upload.wikimedia.org/wikipedia/commons/thumb/f/f7/US_Navy_051105-F-5480T-005_An_F-14D_Tomcat_conducts_a_mission_over_the_Persian_Gulf-region.jpg/330px-US_Navy_051105-F-5480T-005_An_F-14D_Tomcat_conducts_a_mission_over_the_Persian_Gulf-region.jpg)
- [F-15 Eagle](https://upload.wikimedia.org/wikipedia/commons/thumb/a/a6/F-15C_Eagle_from_the_44th_Fighter_Squadron_flies_during_a_routine_training_exercise_April_15%2C_2019.jpg/330px-F-15C_Eagle_from_the_44th_Fighter_Squadron_flies_during_a_routine_training_exercise_April_15%2C_2019.jpg)
- [F-16 Fighting Falcon](https://upload.wikimedia.org/wikipedia/commons/thumb/c/c9/F-16_June_2008.jpg/330px-F-16_June_2008.jpg)
- [F/A-18E Super Hornet](https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/US_Navy_071203-N-8923M-074_An_F-A-18F_Super_Hornet%2C_from_the_Red_Rippers_of_Strike_Fighter_Squadron_%28VFA%29_11%2C_makes_a_sharp_turn_above_the_flight_deck_aboard_the_Nimitz-class_nuclear-powered_aircraft_carrier_USS_Harry_S._Truman.jpg/330px-thumbnail.jpg)
- [F-22 Raptor](https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/F-22_Raptor_edit1_%28cropped%29.jpg/330px-F-22_Raptor_edit1_%28cropped%29.jpg)
- [Su-27 Flanker](https://upload.wikimedia.org/wikipedia/commons/thumb/0/04/Sukhoi_Su-27SKM_at_MAKS-2005_airshow.jpg/330px-Sukhoi_Su-27SKM_at_MAKS-2005_airshow.jpg)
- [MiG-29 Fulcrum](https://upload.wikimedia.org/wikipedia/commons/thumb/a/af/VVS_100th_IMG_0691_%287727464290%29_%28cropped%29.jpg/330px-VVS_100th_IMG_0691_%287727464290%29_%28cropped%29.jpg)
- [Dassault Rafale](https://upload.wikimedia.org/wikipedia/commons/thumb/6/64/Rafale_-_RIAT_2009_%283751416421%29.jpg/330px-Rafale_-_RIAT_2009_%283751416421%29.jpg)
- [Eurofighter Typhoon](https://upload.wikimedia.org/wikipedia/commons/thumb/3/3c/RAF_Eurofighter_EF-2000_Typhoon_F2_Lofting-1.jpg/330px-RAF_Eurofighter_EF-2000_Typhoon_F2_Lofting-1.jpg)
