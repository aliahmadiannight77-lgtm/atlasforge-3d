# AtlasForge 3D SDK v0.1.0
A starter catalog library for original nonfunctional visual game assets. No models have been released in this version.

Install from the local package archive:
```bash
npm install ./atlasforge-3d-0.1.0.tgz
```

```js
import { categories, listModels, getModelUrl } from 'atlasforge-3d';
console.log(categories);
console.log(listModels({category: 'aircraft'})); // [] until a model is released
```

A later model entry may have a file path, title, category, license, thumbnail and preview metadata. The library is not an operational simulation or engineering reference. No registry publication is claimed; this version is an installable tarball. Individual released asset licenses will be specified in their catalog records.
