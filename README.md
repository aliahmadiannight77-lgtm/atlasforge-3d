# AtlasForge 3D

A buildless static website and independent JavaScript catalog SDK for nonfunctional 3D game art. SDK 0.3.5 lists 263 preview artworks and 25 collections. Edit `sdk/catalog.json` and regenerate `dist/catalog.json` and the npm tarball with `npm pack --pack-destination <absolute-dist-downloads-path>` when new assets are approved; publish only original or authorized visual content with a license. Website entry point: `dist/index.html`. Package installation: download `dist/downloads/atlasforge-3d-0.3.5.tgz` and run `npm install ./atlasforge-3d-0.3.5.tgz`.

## Permanent model identifiers
Each catalog record has a unique numeric `numericId`, starting at 1001. Search by number (including Persian numerals), open `#asset/1001`, or use the SDK. Existing slugs remain compatible. When adding new models, run `python tools/assign-model-ids.py --version <version>` before packing the SDK. Keep the ledger in `sdk/model-identifiers.json` even when a model is retired; its number must never be reassigned.

## Registry website
The web interface provides a documentation sidebar, direct versioned Worker tarball installation, asset-category pages, and a lazy-loading GLB viewer. Vendored @google/model-viewer 4.4.0 is included with its Apache 2.0 license. Unsupported WebGL browsers fall back to basic untextured software mesh preview or a download option. No calibration/test asset is shipped.

## Studio design
See [design reference review](DESIGN-REFERENCES.md) for all six libraries and the native, free-pattern adaptations.

## First visual asset (SDK 0.1.1)
The F-35-inspired exterior is an original stylized, nonfunctional game-art preview (asset v0.1.0), available in the catalog with a GLB file and studio renders. Art license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), separate from SDK code. No third-party trademark rights or endorsement are granted. The asset has been re-imported into Blender and its glTF data checked. It contains no rig, animations, collision or simulation.

## Atlas Ocean Gallery (SDK 0.1.2)
Original fictional maritime aviation exhibition vessel (asset v0.1.0) with static exterior artwork, decorative glider displays, 46,860 triangles and 11 materials. Licensed CC BY 4.0; re-import verified. The model is not a real ship replica or functional simulation.

## Registry development

Serve `dist` over HTTP, for example with `python3 -m http.server 8080 --directory dist`. The active UI entry point is `dist/assets/registry.js`. It reads `catalog.json`, uses the shared icon set and guide modules, and loads the viewer through `viewport.js`. The legacy versioned UI entry points are retained for compatibility. No frontend build step is required.

Check the overview, category and asset hash routes with and without WebGL2. The fallback uses actual GLB faces with basic shading, without textures. Check the dark, light and system settings, reduced motion, drawer keyboard navigation, command palette, copied commands and file hashes. Public GLBs, catalog and archives allow cross-origin reads via `dist/_headers`.

## Studio 07 (SDK 0.1.3)
Kestrel 07 and Meridian 07 use the existing asset IDs with new versioned file paths. Earlier archives still resolve to the original GLBs. Triangle counts include instances. Mesh counts refer to distinct glTF meshes. Both artworks have partial UV coverage.

## Studio 08 (SDK 0.1.4)
Summit, Dune, Mule, Bastion and Kheibar add a static GLB to each of the five remaining collections. These CC BY 4.0 game props use material colors without UV maps or textures. Kheibar is the standalone edition. All earlier GLBs and SDK archives retain their original paths.

## Studio 09 (SDK 0.1.5)
Ten new static GLBs cover helicopters, uncrewed aircraft, airlift, submarines, patrol vessels, mobile radar, engineering vehicles, rail logistics, field medicine and airfield structures. The artwork uses material colors and is available under CC BY 4.0. Earlier files and IDs are unchanged.

## USS Abraham Lincoln (SDK 0.1.6)
The naval ID `atlas-ocean-gallery` now points to a CVN-72 exterior study (v0.3.2) with two embedded textures and partial UV coverage. Earlier packages retain their original asset URLs.


## Studio cosmetic update (SDK 0.2.2)

40 existing decorative exhibits have improved painted surface materials; Kheibar 08 has a horizontally oriented, intentionally stylized exterior. Existing asset versions are retained. Generic standalone visual FX are available at [Visual Effects](https://atlasforge-3d.codebox-lab.workers.dev/fx/). These are alpha sprite animations, not mechanical or physical simulations. Artwork is CC BY 4.0.


## Soldiers collection

Sentinel Operator is an artistic adaptation of the CC0 Mint Special Forces Soldier mesh, with a humanoid visual rig and 11 independent cosmetic animations. See [Motion library](https://atlasforge-3d.codebox-lab.workers.dev/characters/sentinel/). Source credit: https://mint.gg/free-3d-models/special-forces-soldier. No weapon control, targeting or combat mechanics.

## Airlift collection expansion (SDK 0.2.4)

Nine new original fictional freight aircraft are available as animated GLB exterior artwork. The Airlift collection now contains ten assets including the unchanged Atlas 09. The nine new models use a common meter-scale convention and have embedded UV paint and roughness textures. Dimensions are approximate artwork bounds, not specifications of real aircraft. All new artworks are CC BY 4.0.

### Airlift motion clips

The new assets contain named glTF node animations for painted cargo and access doors, a display beacon, and cosmetic propeller and wheel movement on models which include those parts. No flight physics, collision, drivetrain, functional or operational systems are included. Import the GLB directly into your game engine.

For Godot, import the GLB as a scene, enable animation import, and use the generated AnimationPlayer. Set looping for PropellerSpin, WheelRoll, CargoDoorCycle, AccessDoorCycle, BeaconPulse and Showcase as desired. Open/Close clips are one-shot. The visual group names and available clip names are recorded per model in the catalog. No Godot-specific runtime is bundled.

## Facilities collection expansion (SDK 0.2.5)

35 original fictional modern architectural exteriors are available as textured GLB art: 29 civilian buildings and six military-themed service buildings with decorative exterior appearances only. The collection now includes 36 assets. Approximate dimensions are artistic scene-meter bounds, not construction specifications. All new art is CC BY 4.0. Each GLB contains the painted exterior, UV-mapped texture materials and scene-meter dimensions. Import as a static 3D scene in a game engine; no internal building systems or combat behavior are supplied.

## Uncrewed aircraft artwork expansion (SDK 0.2.6)

99 original, fictional and unarmed static aerial artworks: nine decorative families of eleven sculptural variants. The Uncrewed Aircraft collection now has 102 assets. Art uses arbitrary studio proportions; no exact real aircraft replicas, weapon systems, flight physics or operational instructions are included. Two additional generic, stylized long-wing and delta silhouette display artworks are included, not faithful replicas. All new artwork is CC BY 4.0.

### Artwork finish update

The 101 new decorative aerial assets now use 512 px base-color textures with subtle pigment variation and a separate varnish roughness map; their static visual geometry is unchanged.

## Fleet preview (SDK 0.2.7)

The naval category now displays as Aircraft carriers. The existing ID stays valid. Filter by destroyers, cruisers, support-ships, drone-carriers or submarines for the other fleet studies. Models with the fleet flag include glTF motion clips. All motion and scale are illustrative. No operational behavior is modeled.

## Frigates (SDK 0.2.8)

Use `listModels({ category: "frigates" })` for the six new exterior studies. The web viewer offers cruise, propeller, radar and visual launch animations.

## Carrier studies (SDK 0.2.9)

Open a carrier and select Propellers for the stern view, Spin props for motion, Dusk for reduced exposure, or Launch jet to follow one aircraft. Reduced motion keeps the wide angle. The downloadable models include the light meshes and animation clips. The follow camera and exposure controls belong to the registry viewer.

All 22 vessels have independent screw animations in Cruise and Spin props. Run `python -B tools/fleet/test.py` for clip and hash checks. Use `blender -t 2 -b --python-exit-code 1 -P tools/fleet/check_screws.py -- --all-levels` to sample each blade sweep at 15 angles against nearby static surfaces. This checks the exterior artwork, excluding hub connections. It does not simulate engine performance or hydrodynamics.

## Domain navigation and vehicle artwork
The five navigation groups in `dist/assets/domains.js` preserve all 23 SDK category IDs. Use `#domain/sea` for all vessel types, or `#domain/defense` for the launchers, displays and radar collection. Run `python -B tools/fleet/ground.py` to regenerate the eight fictional vehicles and their variants. The WebGL viewer exposes the clips included in each GLB. Software preview is static. Run `node tools/test-ground.cjs` with Playwright and CHROMIUM set to a local executable against port 8822.

## Cosmetic artwork update (SDK 0.3.2)

Model ID 1224 has revised artistic paint textures and decorative windows, ladder strips, railings, and a fictional roof ornament. Nonfunctional exterior artwork only. All other assets and permanent model identifiers are unchanged.


## Commercial ships (SDK 0.3.3)

New original fictional civilian exterior artwork: an oil tanker, a container carrier, a gas carrier, a dry bulk carrier, a Ro-Ro vehicle carrier, a cruise ship, a heavy lift cargo ship, a passenger and vehicle ferry, and a harbor tug. Browse the Commercial ships category in Naval or use `listModels({ category: "commercial-ships" })`. Large merchant vessels are approximately 46–63% of the existing carrier artwork length, and the ferry and harbor tug are intentionally smaller. Dimensions use artistic scene units rather than real-world specifications. All assets are CC BY 4.0 and include reproducible source scripts; no operational machinery or engineering plans are provided. Existing IDs and models are unchanged.


## Commercial ship visual refinement (SDK 0.3.4)

Solstice Voyager (1254), Harbor Link (1256), and Prism Harbor (1257) have new v0.2.0 visual exteriors with upgraded detail, forms and materials. The original GLBs, posters, all permanent IDs and other models remain unchanged. Artistic scene-unit scale is preserved.


## Civilian vehicles (SDK 0.3.5)

Six original artistic civilian vehicles include two exotic sports cars, a luxury sedan, a modern SUV, a sport motorcycle and a mountain bicycle. The branded inspirations are descriptive only; these independent fictional designs are not official replicas or affiliated products. GLBs are static exterior game artwork under CC BY 4.0; approximate artistic scene-unit bounds, not vehicle engineering specifications. Browse Civilian vehicles under Ground. All previously assigned identifiers remain stable.
