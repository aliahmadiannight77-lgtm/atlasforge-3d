# AtlasForge 3D SDK v0.1.2

A lightweight index of original, visual-only game assets. The catalog includes two original exterior art previews, F-35-inspired exterior and Atlas Ocean Gallery, with verified mesh/material metadata and separate CC BY 4.0 art licenses.

Install from the direct package archive:

```bash
npm install https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.1.2.tgz
```

```js
import { getModel, getModelUrl, listModels } from 'atlasforge-3d';
const models = listModels({ category: 'aircraft' });
const model = getModel('f35-visual');
const file = getModelUrl(model.id, 'https://atlasforge-3d.codebox-lab.workers.dev/');
```

The SDK package is an index, not the binary assets. The GLB is downloaded separately from the registry. No npm registry listing is claimed. Model licenses are independent of SDK source rights. Visual models are made for interactive art and games, not engineering or functional simulation.
