# AtlasForge 3D SDK v0.3.5

A lightweight index of original, visual-only game assets. The catalog includes 263 artworks across 25 collections with verified mesh/material metadata and separate CC BY 4.0 art licenses.

Install from the direct package archive:

```bash
npm install https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.3.5.tgz
```

```js
import { getModel, getModelUrl, listModels } from 'atlasforge-3d';
const models = listModels({ category: 'aircraft' });
const model = getModel(1001); // number, numeric string, or existing slug
const file = getModelUrl(model.id, 'https://atlasforge-3d.codebox-lab.workers.dev/');
```

Every model has a permanent numeric `numericId`. Use it with `getModel(1001)` or `listModels({ query: "#1001" })`; legacy string slugs still work.

The SDK package is an index, not the binary assets. The GLB is downloaded separately from the registry. No npm registry listing is claimed. Model licenses are independent of SDK source rights. Visual models are made for interactive art and games, not engineering or functional simulation.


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

101 new decorative aerial artworks are material-remastered (512 px base color and independent roughness maps), with unchanged static visual geometry.

## Fleet preview (SDK 0.2.7)

The naval category now displays as Aircraft carriers. The existing ID stays valid. Filter by destroyers, cruisers, support-ships, drone-carriers or submarines for the other fleet studies. Models with the fleet flag include glTF motion clips. All motion and scale are illustrative. No operational behavior is modeled.

## Frigates (SDK 0.2.8)

Use `listModels({ category: "frigates" })` for the six new exterior studies. The web viewer offers cruise, propeller, radar and visual launch animations.

## Carrier studies (SDK 0.2.9)

Open a carrier and select Propellers for the stern view, Spin props for motion, Dusk for reduced exposure, or Launch jet to follow one aircraft. Reduced motion keeps the wide angle. The downloadable models include the light meshes and animation clips. The follow camera and exposure controls belong to the registry viewer.

## Cosmetic artwork update (SDK 0.3.2)

Model ID 1224 has revised artistic paint textures and decorative windows, ladder strips, railings, and a fictional roof ornament. Nonfunctional exterior artwork only. All other assets and permanent model identifiers are unchanged.


## Commercial ships (SDK 0.3.3)

Browse nine original civilian surface-vessel art assets with `listModels({category: "commercial-ships"})`. Artistic dimensions are scene units relative to the existing carrier art. Models are static exteriors under CC BY 4.0. Prior IDs remain stable.


## Commercial ship visual refinement (SDK 0.3.4)

IDs 1254, 1256 and 1257 reference upgraded v0.2.0 static visual exteriors. Original v0.1.0 GLBs remain accessible through their original URLs. All identifiers, license terms and scene scale remain stable.


## Civilian vehicles (SDK 0.3.5)

Browse original fictional civilian car, motorbike and bicycle artwork using listModels({ category: "civilian-vehicles" }). All brand inspirations are descriptive only and unofficial. Art bounds are illustrative scene units. Old IDs stay stable.
