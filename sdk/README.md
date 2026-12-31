# AtlasForge 3D SDK v0.2.2

A lightweight index of original, visual-only game assets. The catalog includes 75 artworks across 17 collections with verified mesh/material metadata and separate CC BY 4.0 art licenses.

Install from the direct package archive:

```bash
npm install https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.2.2.tgz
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
