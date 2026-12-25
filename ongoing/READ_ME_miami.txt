MIAMI v4.2, REBUILT FROM PHOTOS (25 Dec 2026). NOT opened in Unity. Not finished until Rohan likes it.
Replaces the second chat's version. That one is kept as F1_v4.2_Miami_OLD.zip.

USE
- Folder "miami", game id "miami". Same importer and scripts as the other v4.2 circuits, nothing new needed.
- The road line moved by 2.4 m typically and up to 6.5 m, the start line by about 17 m. Racing line, AI and any checkpoints made on the old version must be made again.
- New data in miami_track_data.json: _new_pit, _new_flagPanels, _new_halfW (real half width), _new_line, _new_wallL/R, _new_sun.
- Pit limit starts s -266.2, ends at s 120. First car stop s -120.2, then every 21 m. Use pitRoute (world positions) for the entry and exit road, not s and distance.
- Grid: pole is on the LEFT, boxes 8 m apart, left and right in turn.
- Ground textures Verge90 and up are extra run-off sheets. The importer treats them like the other Verge textures.

WHERE IT COMES FROM
- Road, kerbs, pit road, painted lines, stadium outline, trees, car parks: Miami-Dade County aerial photo, 8 Jan 2025 (used at 0.25 m).
- Race barriers and foot bridges: FIA photographers' plan 2026, fitted to the road (typical error 0.8 m), and the aerial photo.
- Stands, marina, beach club, tents, blue run-offs: the architects' (HOK) top view of the race weekend. That is a computer picture, not a photo.
- Stadium: photo of 27 Jan 2020 from Wikimedia Commons (file 200127-H-PX819-0092), a 2016 photo from above, the 2025 aerial photo.
- Pit limits, garage order, light panels: FIA drawings.
- Sun: 3 May, 16:00 local, the planned race time. The 2026 race itself was moved to 13:00 because of storms.

CHECKS (on the exported files)
PASS  road width measured all the way round: 9.0 m to 16.8 m
PASS  no holes and no steps in road, run-off or pit lane
PASS  nothing on the track, run-offs or in the pit lane
PASS  walls sealed, no way out
PASS  2.05 M triangles full, 1.02 M light version (limit 3.5 M)
PASS  stadium seen from the same spot as the real 2020 photo
PART  39,800 crowd figures tested: about 140 touch a step or roof with their head
PART  2 of 24,418 ground test points have no ground, both on the inner edge of the pit exit, under or behind the barrier
OPEN  frame rate in the game. Our estimate is 420 draw parts at the worst spot on LOW (Mexico City 471, Interlagos 344)

GUESSES
- Blue run-offs: the January photo shows most of them as plain asphalt, only parts are blue. The full blue follows the race-weekend picture.
- Stadium heights are worked out from one photo: roof 46.5 m, masts 108.5 m, plus or minus 3 m or so. The north-west side is a copy of the south-east side.
- Stand rows and heights, all tent heights, inside of the pit building, stadium bowl.
- Heights of the motorway ramps over Turns 14 to 16.
- Beach club house, marina club house and the suites: size and place from the top view, fronts are our own.
- House walls and windows are typical ones. Single trees are not in their exact place.
- "Miami" on the ground is in plain letters, not the real brush lettering.
- The new Paddock Club extension planned for 2027 is not built.
- Chequered band stays on the start line, because the game counts laps there. The real timing line is 135 m earlier.
- Lap is 5404 m here, 5412 m officially.
- Sponsors and the lettering on the stadium roof are made up.
