INTERLAGOS v4.2, REBUILT FROM PHOTOS (25 Dec 2026). NOT opened in Unity. Not finished until Rohan likes it.
Replaces the version from last night. That one is kept as F1_v4.2_Interlagos_OLD.zip.

USE
- Folder "interlagos", game id "brazil", pitSide -1 (left). Same importer and scripts as the other v4.2 circuits, nothing new needed.
- The road line moved by up to 5.5 m, so racing line, AI and any checkpoints made on the old version must be made again.
- New data in interlagos_track_data.json: _new_pit, _new_flagPanels, _new_halfW (real half width every 6 m), _new_line, _new_wallL/R, _new_sun.
- Pit limit starts s -127, ends at the exit line s 268, 80 km/h. Car stops s 5.7 to 245.7, 24 m apart. Use pitRoute (world positions) for the exit road, not s and distance.
- Grid: pole is on the RIGHT, 3.1 m behind the line, then a box every 7.95 m, left and right in turn, 3.7 m from the middle.

WHERE IT COMES FROM
- Road, white lines, kerbs, barriers, pit road, garages, grid boxes: aerial photo of Sao Paulo city, 2020, read at about 0.19 m per pixel.
- Buildings that are newer: satellite picture and drone photos from December 2025, news photos of October 2026, FIA pit drawing and photos of November 2026.
- Race start 14:00 local, from formula1.com. Sun set for that time.

CHECKS (on the exported files)
PASS  road width measured all the way round, white line to white line: 8.5 m to 19.5 m, start straight 15.0 m
PASS  no holes in road, run-off or pit lane, also in the stricter ground test up to the walls
PASS  nothing on the track, the run-offs or in the pit lane
PASS  walls sealed, no way out
PASS  2.00 M triangles full, 1.39 M light version (limit 3.5 M)
PASS  crowd stands on its seats, nobody sunk or floating
PASS  landmarks compared with a drone photo from the same camera spot: hospitality centre, pit building with its 24 tent bays, control tower, start stands, pit entry, flagpoles
PART  stands at the Senna S and Laranjinha, long mural wall, lattice towers, water tanks: built from one or two photos or from above only, not compared from the same spot
PART  one place at the pit exit (s 348, behind the barrier) has a small step in the ground
OPEN  frame rate in the game. Our estimate is 344 draw parts at the worst spot on LOW, the real number will be higher

GUESSES
- The new stand at the Senna S: real seat count and position by the corner are published, no usable photo found. Shape taken from its sister stand at Laranjinha.
- Row counts and heights of the stands, heights of the water tanks, flagpoles and lattice towers.
- Paddock on race weekend: buildings and yard are real, but trucks, tents and team boards are our own layout.
- Barrier line between the last corner and the bridge read from one drone photo, about 1 m.
- Changes made to the track in 2026 (lower kerbs, new concrete strips at Turns 1, 4 and 12) are only described in the news, so they are not modelled exactly.
- Murals: the real walls show real people by a known artist. Ours have the same size and place with our own patterns.
- Chequered band is on the start line, because the game counts laps there. The real one is 61 m earlier.
- Sponsors are made up. Real brand paint on the track and grass is left out.
