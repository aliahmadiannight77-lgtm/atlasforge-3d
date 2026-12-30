# AtlasForge 3D

A buildless static website and independent JavaScript catalog SDK for nonfunctional 3D game art. Version 0.1.0 contains seven planned collections and no released models. Edit `sdk/catalog.json` and regenerate `dist/catalog.json` and the npm tarball with `npm pack --pack-destination <absolute-dist-downloads-path>` when new assets are approved; publish only original or authorized visual content with a license. Website entry point: `dist/index.html`. Package installation: download `dist/downloads/atlasforge-3d-0.1.0.tgz` and run `npm install ./atlasforge-3d-0.1.0.tgz`.

## Registry website
The web interface provides a documentation sidebar, direct GitHub tarball installation, asset-category pages, and a lazy-loading GLB viewer. Vendored @google/model-viewer 4.4.0 is included with its Apache 2.0 license. Unsupported WebGL browsers fall back to the asset's render image and download. No calibration/test asset is shipped.

## Studio design
See [design reference review](DESIGN-REFERENCES.md) for all six libraries and the native, free-pattern adaptations.
