# F1 26 v2.0 circuit pack: integration notes

Each circuit folder holds: `FBX/` (9-10 modular files, same origin), `OBJ/` (surface + colliders), `<circuit>.blend`, `Textures/`,
`<circuit>_track_data.json`, `<circuit>_placements.json`, `_report.json` (triangle counts), `_validation.json` (test results).

## Import order (important)
1. Copy `Unity/Editor/F126CircuitImporter.cs` into any `Editor` folder and let Unity compile.
2. Copy a circuit folder in, keeping `F1_v2_Circuits` in the path. The script only touches files under that name.
   It builds URP/Lit materials, sets normal-map / linear flags, adds MeshColliders and LODGroups.
   If materials come up blank, delete that circuit's `Materials` folder and reimport the FBX files.
3. Drag every FBX into the scene at position 0,0,0, rotation 0, scale 1. Do not move, rotate or scale them.
4. Merge the entry in `<circuit>_track_data.json` into `Resources/tracks.json`.

## Orientation test (30 seconds, do this first)
Unity world is x = east, y = up, z = north, so world z = -(sim y). The first `ctrl` point [x, y] must sit on the chequered start line
at world (x, height, -y). If it is mirrored or turned round, stop and fix the import before anything else.

## Why cars should not float or sink here
Road, collider, pit lane and `elev` come from one height array, and the road is level across its width, because `elev` stores one height
per lap position. `halfW` equals the real mesh half width. Real corner camber (under 3 degrees on these tracks) is left out on purpose.

## Data
Same keys as the v1.5.1 `tracks.json`. Two keys are NEW: `_new_wallL` and `_new_wallR`, the distance in metres from the centre line to the wall
on each side, one value per `ctrl` point. v1.5.1 uses a single `bar` value, which is why cars drive through walls in the clip.
v2 also adds `_new_surfL` / `_new_surfR`: one string per `ctrl` point, one digit every 2 m from the road edge to the wall
(0 grass, 1 tarmac, 2 gravel, 3-6 and 8 painted tarmac, 7 paving). Use it for grip, dust and slowing in the gravel.
Use the wall arrays for wall contact. Until then `bar` holds the median and WILL be wrong in places.
- The barrier has a real opening where the pit lane leaves and rejoins. The wall arrays still give a distance there: ignore them for a car in the pit lane.
- `pitSide` -1 = left. No track in v1.5.1 uses -1, so check that the game supports it (COTA, Las Vegas, Interlagos, Montreal, Baku and Jeddah need it).
- `drs`, `sectors` and `blurb` are computed guesses or empty. Set them yourself.
- Las Vegas (`lasvegas`) and Baku (`azerbaijan`) reuse ids already in v1.5.1 and replace those entries. The build's procedural scenery for them must be switched off.

## Skid marks
The run-offs are one flush ribbon (`Verge`, 14 textures) from the road edge to the wall, inside `Road_Collider`, so cars can drive on them.
`Road` is one continuous mesh with one material (`Asphalt_Track`). UV0 = 8 m tiles, closed at the lap line. UV1 = (0-1 across, 0-1 along the lap).
No skid marks are baked in. Kerbs rise 5 cm visually but are not in the collider.

## New in v3
- `11_RoadWear` is a thin transparent layer (racing line, patches, sealed cracks) 3.5-5.5 mm above `Road`. Draw your skid marks above it, or leave the file out. It is not in the collider.
- `_new_line`: racing-line offset in metres (right +) per `ctrl` point. Computed from geometry only; useful as an AI starting line.
- Monaco (`monaco`): `10_Harbour` holds the quays, pool and yachts. The tunnel runs from about 1,510 to 1,865 m; put real lights at the positions in `monaco_placements.json` and add a reflection probe inside. If v1.5.1 already has a Monaco entry, this one replaces it.

## Added December 2026
Jeddah (`saudiarabia`, night), Madrid (`madrid`), Zandvoort (`netherlands`), Hungaroring (`hungary`) and Mexico City (`mexico`). All five ids are new to v1.5.1.
- Zandvoort's banked corners and Madrid's Turn 12 are flat: the game stores one height per lap position. Banking needs a game change first.
- Update `Unity/Editor/F126CircuitImporter.cs` too (two new flag colours).
- Jeddah has floodlight positions in `jeddah_placements.json`: bake them or run only the nearest 8-12, as at Las Vegas.

## Performance presets
Low: hide `04_Grandstands`, `07_Vegetation`, `08_Trackside`, LOD bias 0.5. Medium: LOD bias 1. High/Ultra: LOD bias 2.
Las Vegas has 148 floodlight positions in `placements.json`: do not make them all real-time lights. Bake them, or run the nearest 8-12.

## Tests
`_builder/validate.py` and `floatcheck.py` produced each `_validation.json`. All were run on the exported FBX / .blend files, not in Unity.
