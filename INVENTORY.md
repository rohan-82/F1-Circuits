# Inventory

## Circuits built
| Circuit | Lap in mesh / official | Height range | Triangles LOD0 | Buildings: mapped height / typical height | Worst road-vs-data error | Status |
|---|---|---|---|---|---|---|
| Circuit de Monaco | 3312 / 3337 m | 41.4 m | 1,454,600 | 545 / 2855 | 2.0 cm | NEW. Mapped footprints, coastline, piers, tunnel route. Casino, Hotel de Paris, Cafe de Paris, chapel, cathedral, palace and museum modelled by eye on their real footprints; yachts generic |
| Circuit of the Americas | 5492 / 5514 m | 30.0 m | 1,132,943 | 444 / 283 | 1.29 cm | Aerial ground and painted run-offs, full Turn 12 apron |
| Miami International Autodrome | 5408 / 5412 m | 3.2 m | 1,079,128 | 3497 / 89 | 1.89 cm | Aerial ground (2021-era photo); run-offs from corner data |
| Las Vegas Strip Circuit | 6169 / 6201 m | 16.1 m | 1,257,152 | 392 / 1217 | 0.52 cm | Resort fronts, Caesars-style colonnade, domes, campanile, balloon and LED pylons added; generic, not measured |
| Buddh International Circuit | 5122 / 5125 m | 12.0 m | 923,760 | 0 / 0 | 0.36 cm | Layout from circuit map, heights from Tilke drawing; spectator banks and paddock from the map |
| Autodromo Jose Carlos Pace | 4310 / 4309 m | 42.9 m | 1,442,736 | 10741 / 384 | 1.38 cm | Generic control tower added; no other landmarks |
| Circuit Gilles-Villeneuve | 4362 / 4361 m | 5.2 m | 901,079 | 203 / 2740 | 0.33 cm | Barriers 55-66% mapped; Biosphere |
| Baku City Circuit | 5966 / 6003 m | 26.7 m | 1,059,630 | 1024 / 843 | 4.21 cm | Old-city wall added along the west side: route approximate (not in the map data); Maiden Tower and Flame Towers simplified |
| Jeddah Corniche Circuit | 6191 / 6175 m | 2.3 m | 1,062,155 | 0 / 221 | 0.28 cm | NEW (Dec 2026). Night. Mapped Red Sea coastline, lagoon, yacht club pontoons and the two buildings that span the track. Sail Tower at its published 264.7 m, shape simplified |
| Madring (Madrid) | 5425 / 5414 m | 24.4 m | 1,247,695 | 448 / 912 | 0.88 cm | NEW (Dec 2026). M-11 motorway bridges over the track, exhibition halls, 54 m flag. Least proven of the thirteen: see gaps |
| Circuit Zandvoort | 4255 / 4259 m | 8.8 m | 1,284,455 | 74 / 3154 | 0.38 cm | NEW (Dec 2026). Mapped beach, sea, lakes, town, gravel; barriers 41-49% mapped. Flat corners, see gaps |
| Hungaroring | 4368 / 4381 m | 34.8 m | 1,166,013 | 2 / 437 | 0.58 cm | NEW (Dec 2026). Valley heights from car data, main stand on its mapped outline, woods |
| Autodromo Hermanos Rodriguez | 4310 / 4304 m | 2.6 m | 1,281,072 | 107 / 4688, plus 2375 generated | 0.25 cm | NEW (Dec 2026). Stadium section with stands on the mapped outline, Palacio de los Deportes dome, baseball stadium roof; barriers 70-91% mapped |

"Mapped height" = height or floor count recorded in OpenStreetMap. "Typical height" = real footprint, guessed height.

## Sources used
| Source | Used for | Licence |
|---|---|---|
| OpenStreetMap contributors (via github.com/Nickmurkens200/F1-3D-trackmaps, `web/osm`) | Layout, building footprints, roads, water, barriers, pit lanes | ODbL 1.0: credit "© OpenStreetMap contributors" in the game's credits |
| OpenF1 car positions, 2026 (same repo, `web/lid` and review plots) | Track heights; centre-line correction | Check openf1.org terms before any public or paid release |
| AWS Terrain Tiles (same repo, `web/dem`) | Terrain shape away from the track | Attribution required |
| Published circuit map and Tilke 3D layout drawing (MotorBeam copy), supplied by Rohan | Buddh layout, stands and heights, by measurement only; neither image is included | Copyright of their owners |
| f1-circuits-svg (julesr0y) | Buddh compass heading only | CC BY 4.0: credit the project |
| USGS National Map aerial imagery | Ground, roofs, trees and COTA run-off artwork at COTA and Miami | US public domain; credit USGS |
| Poly Haven scans | Asphalt, grass, gravel, concrete | CC0 |
| Meshes and other textures | Everything else visible | Made for this pack. Trackside brands are invented |

The F1-3D-trackmaps repo has no licence file. Only its data extracts were used, none of its meshes.

## Models found and rejected (nothing was downloaded)
| Asset | Reason |
|---|---|
| Dave Love / Tyler_Dave: COTA 2012, Montreal 2019, Interlagos 2023 (Sketchfab, free) | His Sepang upload is tagged "ripped" / "asseto-corsa"; F1-3D-trackmaps also says most such models are game rips. Outdated layouts; Interlagos is titled "failed import" |
| AlphaGroup: Las Vegas (listed at $149.99 on RenderHub, $249.99 on CGTrader), COTA, Miami | Paid; accuracy unverified |
| 3dcadbrowser: COTA 2021 | AI photogrammetry tiles: no separate road, kerbs or collision |
| TurboSquid 2165779: Buddh | Paid; the only full Buddh model found |
| CGTrader, MakerWorld and Printables outlines | 3D-print shapes, not circuits |

## Known gaps
- Never opened in Unity. FBX files were re-imported and tested in Blender. The import script was compiled against the v1.5.1 UnityEngine DLLs with a stand-in for UnityEditor.
- Buddh: layout from a published map image (about 3.3 m per pixel). Heights measured from the Tilke design drawing of 22.02.2010 (pre-construction) and scaled to the published 2-14 m range: good shape, not a survey. Heights between Turns 2 and 3 are interpolated. Compass heading unverified. Main stands follow the map; track-width changes are not modelled; trees and towers are placed by eye.
- Grandstands not in OpenStreetMap, floodlights, Strip palms and Miami's marina are approximate positions.
- Run-offs: COTA is read from the aerial photo. The other tracks use corner data and mapped polygons, so widths and paint are approximate.
- Monaco: most building heights are typical values, not measured. The pit lane has a 5 cm lip at one point near its entry.
- Ground beyond the walls at COTA and Miami is a 0.6 m/pixel photo: soft up close.
- Las Vegas: Turn 5 was rebuilt from car positions. Hotels are real footprints with generic facades. Kerbs lack the card-suit artwork.
- Banking: Zandvoort Turns 3 and 14 and Madrid's Turn 12 (La Monumental, built to 24%) are FLAT here, because `elev` holds one height per lap position. They will drive slower and look wrong until the game supports banking.
- Madrid: opened in 2026, so little can be cross-checked. Terrain data is older than the circuit. Track width is 12 m throughout (the real start straight is wider). Stand positions and rows, the flag's exact spot and motorway deck heights are approximate. The ground between Turn 2 and the pit exit has a crease of up to half a metre, away from the run-offs.
- Jeddah: Diamond Tower is unfinished in reality and its built height is not published, so it is a plain low concrete frame. Building heights are typical values. Palms, lamp positions and yachts are generated. The pit exit is mapped as a short tunnel; here it is at track level.
- Zandvoort: small dune humps are generated on the mapped dune areas; they are not surveyed.
- Mexico City: 2,375 houses and sheds south of the track are generated along real streets, because the map has no buildings there. Dome rise and roof heights are estimated.
- Kerb and run-off colours on these five are plain or typical, not matched to photos.
- v1 fault fixed here: v1 barriers cross the pit lane at several circuits. Do not use v1 for racing.
