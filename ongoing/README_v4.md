# v4 circuits: rebuilt surroundings and real road widths

One folder per circuit. Track data ids, the centre line, the lap direction, the pit side and the heights are the same as before.

**v4 roads do not match v3 roads. That is on purpose:** the road now changes width along the lap, so road, kerbs, lines, run-offs, walls and colliders are all new. Do not mix files from the two versions.

## Bringing it in
1. Delete the old folder of that circuit from `F1_v2_Circuits` in the project (its old materials would otherwise be reused).
2. Copy the new folder in, and replace `Unity/Editor/F126CircuitImporter.cs` with `F126CircuitImporter_v4.cs.txt` from this folder (rename it to `F126CircuitImporter.cs`).
3. Use the new `<circuit>_track_data.json`.
4. Everything here was tested in Blender only. It has not been opened in Unity yet.

## What the game code has to read
| Field | Meaning |
|---|---|
| `halfW` | unchanged, one number (old behaviour) |
| `_new_halfW` | half road width in metres, one per control point. Interpolate it the same way as the points |
| `_new_wallL`, `_new_wallR` | distance from the centre line to the wall, now following the changing width |
| `_new_surfL`, `_new_surfR` | what lies between road edge and wall |
| `_new_line` | racing line offset, fitted to the new width |
| `_new_sun` | sun elevation and azimuth at the race start (day races) |

**Until the game uses `_new_halfW`, AI cars will think the road is `halfW` wide and will hit the walls in the narrow part of Baku.**

## Fix for ALL circuits already in the game: dark grass and pavement
The importer loaded `GroundDetail_A` as a colour picture. Unity's detail map needs it as plain data, so grass and run-offs came out less than half as bright as intended. After replacing the script, right-click `GroundDetail_A` in each circuit's `Textures` folder and choose Reimport. (Or select it and untick sRGB.)

## Quality tiers
One set of files covers every tier. Buildings, trees, fences, stands, cars and street objects have a detailed version (LOD0) and a light one (LOD1).
- Low: `QualitySettings.maximumLODLevel = 1` always shows the light versions. It affects every object with LODs, cars included.
- Ultra: leave it at 0. `QualitySettings.lodBias` sets how far away the detail stays.
- Parked cars, lamps, spectators and trackside objects disappear once they are small on screen.

## Baku
Road width
- Published: 7.6 m at the narrowest (castle section), 13 m at the widest.
- Estimated by us: every width between those two, and exactly where it changes.

| Lap distance | Width | |
|---|---|---|
| 0-140 m and 5100 m to the line | 13 m | published maximum |
| 170-2500 m | 12.2 down to 9.8 m | estimated |
| 2556-2788 m (castle) | 7.6 m, 8.6 m between the walls | published minimum, exact start and end estimated |
| 2850-5100 m | 9 up to 13 m | estimated |

Real: building footprints, mapped heights and floor counts, the side of the track the old city wall is on, street layout (OpenStreetMap), the positions of the castle, gate, Maiden Tower, Government House, Flame Towers and Carpet Museum, sun at race start.

Estimated or made up: the exact line of the city wall and the number and size of its towers, floors where the map has none, all facade designs and colours, grandstand sizes and places, pit building details, trackside objects, trees, spectators, parked cars, far city blocks, hills. Landmarks are our own simplified models made by looking at photos; they are not scans. Shop names, banners and boards are invented brands.

Known gaps: no kerbs in the castle section. Buildings away from the track still share a limited set of fronts.

## Lusail (night race)
Road width: 12 m for the whole lap. That is the only width published (MotoGP circuit data), and no changing widths are known, so none were made up. `_new_halfW` is there with 6.0 everywhere.

Lights
- `lusail_placements.json`: `floodlights` holds the masts all round the lap, `pit_roof_lights` the rows under the pit roof (about an eighth of the strength). Put real lights there; the lamp models only glow.
- Buildings, crowd, trees, parked cars and the ground in the car parks carry a weak glow of their own (`_E` textures), so they are visible without extra lights. The importer switches this on for Lusail and Las Vegas only. If it looks too bright in the game, lower the emission colour of `TerrainMacro`, `PaletteV4`, `Limestone` and `CrowdSeat`.

Published or mapped: pit building 402 m long with 50 garages, VVIP building in Turn 1 with a 60 m canopy, 16 team villas in groups of four, about 15,000 parking spaces, building outlines, car parks, roads, trees, green areas and the main stand (OpenStreetMap), artificial grass around the track. The look of the pit building, main stand, paddock and VVIP canopy follows press photos.

Estimated or made up: building heights, inside of all buildings, the race-weekend stands around the corners (number and places), floodlight positions and shape (the real circuit has about 1,000 poles, here far fewer), run-off paint pattern and where it is used, Lusail Hill height and planting, fan village and festival ground, round stair towers behind the main stand (taken from Rohan's aerial picture), city skyline and stadium in the distance (right direction, simplified), all brands on boards and screens.

Known gaps: the desert further out is plain, buildings share one stone and glass style.

## Monaco
Road width: no reliable source publishes it, so it was measured kerb to kerb on the French state's open aerial photo (IGN BD ORTHO, open licence). The photo was used for measuring only; it is not in the files. Accuracy about half a metre where the road is visible.

| Lap distance | Width | |
|---|---|---|
| start straight | 9.4 to 9.8 m | right side under trees, partly estimated |
| 185-240 m (Sainte Devote) | about 10 m | race layout crosses a roundabout, estimated |
| 250-745 m (climb, Massenet) | 8.8 to 9.4 m | measured |
| 770-905 m (Casino square) | 10.2 to 10.8 m | measured |
| 940-1210 m (Mirabeau) | 8.4 to 9.4 m | measured, partly under trees |
| 1240-1350 m (hairpin) | about 10 m | measured |
| 1390-1860 m (Portier, tunnel) | 9.6 to 10.2 m | tunnel estimated from both ends |
| 1895-2060 m | 8.8 to 10.2 m | measured |
| 2080-2280 m (chicane) | about 9.3 m | race-only layout, estimated |
| 2300-2500 m (Tabac) | 8.0 to 9.6 m | measured |
| 2575-2700 m (pool) | 9.0 to 9.2 m | measured, second part estimated |
| 2735-2985 m (to Rascasse) | 7.8 to 8.4 m | race-only barriers, estimated |
| 3010-3060 m (last corner) | about 7.7 m, the narrowest | measured |

Real: building outlines, mapped heights and names, harbour, piers, trees, road line and heights, footbridge near the last corner (seen on the photo), sun at race start.

Estimated or made up: heights and floors where the map has none, all front designs and colours, which blocks have balconies, stand places and sizes, yachts and where they lie, garage building, people, parked cars, scrub on the hills. Casino, Hotel de Paris and Cafe de Paris are our own simplified models, not copies. The Casino (ochre walls, two domed towers, clock, iron canopy), the Hotel de Paris (white, slate roof, round corner tower) and the hairpin hotel were compared with photos; the Cafe de Paris, cathedral, palace and museum were not. The real hairpin has a round planter on the inside, ours has a plain barrier. Shop names and brands are invented.

Fixed since v3: the start straight now has its own barrier in front of the garages, and the pit lane is closed off from the pool section. Before, a car could drive from one to the other.

Ponds and pools near the track are now real basins; before they were blue paint on the ground.

Known gap: a 3 cm lip where the pit entry leaves the road.
