MEXICO CITY v4.2, REBUILT FROM PHOTOS (25 Dec 2026). NOT opened in Unity. Not finished until Rohan likes it.
Replaces the second chat's version. That one is kept as F1_v4.2_Mexico_OLD.zip.

USE
- Folder "mexico", game id "mexico". Same importer and scripts as the other v4.2 circuits, nothing new needed.
- The road line moved by up to 7.7 m and the start line by about 170 m, so racing line, AI and any checkpoints made on the old version must be made again.
- New data in mexico_track_data.json: _new_pit, _new_flagPanels, _new_halfW (real half width), _new_line, _new_wallL/R, _new_sun.
- Pit limit starts s -289.6, ends at the exit line s 88. First car stop s -188.3, then every 23.9 m. Use pitRoute (world positions) for the entry and exit road, not s and distance.
- Grid: pole is on the RIGHT, boxes 8 m apart, left and right in turn.
- Ground textures Verge90 and up are extra run-off sheets. The importer treats them like the other Verge textures.

WHERE IT COMES FROM
- Road, kerbs, run-offs, barriers, pit road, stands, buildings, roof colours, trees: Esri World Imagery, 24 Feb 2025 (0.5 m satellite picture). Turns 1 to 6 from the June 2023 picture.
- Pit lines, garages, limits: FIA pit drawing.
- Stadium, dome, pit building, start stands, foot bridges: drone photos of 16 Aug 2025, race photos.
- Race start 14:00 local on 1 Nov 2026. Sun set for that time.

CHECKS (on the exported files)
PASS  road width measured all the way round: 10.5 m to 19.9 m, start straight 14.8 m
PASS  no holes and no steps in road, run-off or pit lane, also in the stricter ground test up to the walls
PASS  nothing on the track, run-offs or in the pit lane
PASS  walls sealed, no way out
PASS  2.05 M triangles full, 1.06 M light version (limit 3.5 M)
PASS  seen from the same spot as two real drone photos: stadium, pit building, start stands, dome, foot bridges
PART  51,000 crowd figures tested: about 100 touch a roof or floor above with their head, up in the last rows
PART  baseball stadium: checked from straight above and against photos, not from the same spot
OPEN  frame rate in the game. Our estimate is 471 draw parts at the worst spot on LOW, more than Interlagos (344)

GUESSES
- The satellite picture is 0.5 m per pixel, so road edges can be off by 0.3 to 0.5 m. Weaker than COTA.
- Stand rows and heights, stadium inside (stairs, doors, screens), front of the garages.
- Paddock: buildings and yard are real, trucks, team units and tents are our own layout.
- City: house outlines come from the map where it has them, about 2,400 more are filled in. Roof colours are read from the picture, wall colours and windows are typical ones.
- Trees stand where the picture shows woods, each single tree is not in its exact place.
- Mountains are a simplified outline.
- Chequered band stays on the start line, because the game counts laps there. The real timing line is 230 m earlier.
- Lap is 4296 m here, 4304 m officially.
- Sponsors are made up, and the lettering on the stadium roof is our own words.
