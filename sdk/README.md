# AtlasForge 3D SDK v0.2.3

A lightweight index of original, visual-only game assets. The catalog includes 76 artworks across 18 collections with verified mesh/material metadata and separate CC BY 4.0 art licenses.

Install from the direct package archive:

```bash
npm install https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.2.3.tgz
```

```js
import { getModel, getModelUrl, listModels } from 'atlasforge-3d';
const models = listModels({ category: 'aircraft' });
const model = getModel('f35-visual');
const file = getModelUrl(model.id, 'https://atlasforge-3d.codebox-lab.workers.dev/');
```

The SDK package is an index, not the binary assets. The GLB is downloaded separately from the registry. No npm registry listing is claimed. Model licenses are independent of SDK source rights. Visual models are made for interactive art and games, not engineering or functional simulation.


## Studio cosmetic update (SDK 0.2.2)

40 existing decorative exhibits have improved painted surface materials; Kheibar 08 has a horizontally oriented, intentionally stylized exterior. Existing asset versions are retained. Generic standalone visual FX are available at [Visual Effects](https://atlasforge-3d.codebox-lab.workers.dev/fx/). These are alpha sprite animations, not mechanical or physical simulations. Artwork is CC BY 4.0.


## Soldiers collection

Sentinel Operator is an artistic adaptation of the CC0 Mint Special Forces Soldier mesh, with a humanoid visual rig and 11 independent cosmetic animations. See [Motion library](https://atlasforge-3d.codebox-lab.workers.dev/characters/sentinel/). Source credit: https://mint.gg/free-3d-models/special-forces-soldier. No weapon control, targeting or combat mechanics.
