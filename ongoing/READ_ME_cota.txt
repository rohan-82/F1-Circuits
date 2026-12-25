COTA (AUSTIN) v4.2, REBUILT FROM PHOTOS (25 Dec 2026). NOT opened in Unity. Not finished until Rohan likes it.
Replaces the version from last night. That one is kept as F1_v4.2_COTA_OLD.zip.

USE
- Folder "cota", game id "usa", pitSide -1 (left). Same importer and scripts as the other v4.2 circuits, nothing new needed.
- The road line moved by up to 11 m and the start line by 28 m, so racing line, AI and any checkpoints made on the old version must be made again.
- New data in cota_track_data.json: _new_pit, _new_flagPanels, _new_halfW (real half width), _new_line, _new_wallL/R, _new_sun.
- Pit limit starts s -320.5, ends at the exit line s 93.5, 80 km/h. First car stop s -214.9, then every 25 m. Use pitRoute (world positions) for the entry and exit road, not s and distance.
- Grid: pole is on the RIGHT, 2 m behind the line, then a box every 8 m, left and right in turn.
- Ground textures Verge90 to Verge95 are new: extra run-off sheets for the wide corners. The importer treats them like the other Verge textures.

WHERE IT COMES FROM
- Road, kerbs, painted run-offs, barriers, pit road, grid boxes, stands, buildings, bushes: Esri World Imagery, autumn 2025, read at 0.2 m per pixel close to the track.
- Pit lines, garages, limits: FIA pit drawing. Pit building, main stand, clubs: photos from 2013 to 2026.
- Tower sizes: published by its architect and engineers (251 ft high, deck at 230 ft).
- Race start 15:00 local on 25 Oct 2026. Sun set for that time.

CHECKS (on the exported files)
PASS  road width measured all the way round: 11.8 m to 30.1 m (the wide end is inside hairpins and at the pit mouths), start straight 15.0 m
PASS  no holes in road, run-off or pit lane, also in the stricter ground test up to the walls
PASS  nothing on the track or in the pit lane
PASS  walls sealed, no way out
PASS  1.84 M triangles full, 1.14 M light version (limit 3.5 M)
PASS  32,000 crowd figures tested, none floating. 67 of them touch a floor above with their head
PASS  seen from the same spot as a real photo: tower, main stand, pit building. From straight above: Turns 1, 11, 12 to 15 and 20
PART  12 test points on the run-offs touch a barrier or a bridge post. They are where the real ones stand
PART  small steps in the ground at s 268, 430 and 4732, away from the road
PART  Turn 1 club and Turn 20 club: each built from one photo and from above, not compared from the same spot
OPEN  frame rate in the game. Our estimate is 460 draw parts at the worst spot on LOW, more than Interlagos (344)

GUESSES
- Depth of the garage front (32.5 m from the middle of the track, could be 1.5 m off).
- Building and stand heights, read from shadows. Tower position within a few metres.
- Turn 20 club was still a building site in the satellite picture.
- Roller coaster and ride tower at the main gate are rough shapes.
- Paddock: buildings and yard are real, trucks and team units are our own layout. Fan tents, parked cars and which caravan spots are full are ours too.
- The kart track behind the main stand is only in the ground picture, not built.
- Darker asphalt patches on the run-offs left out on purpose (one asphalt colour everywhere).
- Chequered band stays on the start line, because the game counts laps there. The real timing line is 296 m earlier.
- Lap is 5500 m here, 5513 m officially.
- Sponsors are made up. Real brand paint on the track is left out.
