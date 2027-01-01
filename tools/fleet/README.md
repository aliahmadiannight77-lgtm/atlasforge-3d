# Fleet artwork
Run from the repository root with Python 3, NumPy and Pillow. Use the existing Lincoln 0.5.0 and Kestrel meshes as inputs. Rebuild after any legacy asset generators.

```sh
python -B tools/fleet/build.py
python -B tools/fleet/test.py
python tools/test-exhibits.py
(cd sdk && npm pack --pack-destination ../dist/downloads)
```

Serve dist on port 8822 and run node tools/test-fleet.cjs with Playwright installed and CHROMIUM pointing at a browser executable.

ships.py defines proportions, hull sections, deck plans and silhouettes. outfit.py adds physical fittings. finish.py produces seeded tile textures and shares the catalog Kestrel, F/A-18E, Rafale, MiG-29, Su-27, Osprey and Swift meshes across decks. mesh.py exports flat, double-sided glTF meshes and named animation tracks. build.py also appends motion to Lincoln and updates the catalog. The illustration uses arbitrary units and approximations. Cruise is a short looping motion study. Launches are decorative single-play clips. No control system, flight physics or targeting is reproduced. The software fallback displays static, untextured geometry.

## Visual references
Public photographs viewed for exterior appearance. The Nanchang study represents Type 055. No photographs or third-party models are embedded.

- [USS Gerald R. Ford](https://en.wikipedia.org/wiki/USS_Gerald_R._Ford)
- [USS Arleigh Burke](https://en.wikipedia.org/wiki/USS_Arleigh_Burke)
- [USS Zumwalt](https://en.wikipedia.org/wiki/USS_Zumwalt)
- [USS Ticonderoga (CG-47)](https://en.wikipedia.org/wiki/USS_Ticonderoga_(CG-47))
- [USS America (LHA-6)](https://en.wikipedia.org/wiki/USS_America_(LHA-6))
- [HMS Queen Elizabeth (R08)](https://en.wikipedia.org/wiki/HMS_Queen_Elizabeth_(R08))
- [Kuznetsov-class aircraft carrier](https://en.wikipedia.org/wiki/Kuznetsov-class_aircraft_carrier)
- [Chinese destroyer Nanchang (101)](https://en.wikipedia.org/wiki/Chinese_destroyer_Nanchang_(101))
- [USS Virginia (SSN-774)](https://en.wikipedia.org/wiki/USS_Virginia_(SSN-774))
- [Ohio-class submarine](https://en.wikipedia.org/wiki/Ohio-class_submarine)
- [Iranian frigate Jamaran](https://en.wikipedia.org/wiki/Iranian_frigate_Jamaran)
- [IRIS Makran (441)](https://en.wikipedia.org/wiki/IRIS_Makran_(441))
- [IRIS Shahid Bagheri (C110-4)](https://en.wikipedia.org/wiki/IRIS_Shahid_Bagheri_(C110-4))

Each new carrier uses a mixed 24-jet display with 16 starboard and eight port aircraft. The placement adapts to each deck. The mixed air wings are curated catalog showcases, not historical complements. America also carries an Osprey 09.
