LAS VEGAS v4.2, REBUILT FROM PHOTOS (25 Dec 2026). NOT opened in Unity. Not finished until Rohan likes it.
Replaces last night's version. That one is kept as F1_v4.2_LasVegas_OLD.zip.
Update 25 Dec, evening: all Strip hotels rebuilt one by one from photos of each hotel. LINQ and Harrah's rebuilt a second time in full 3D. Planet Hollywood street front rebuilt: dark wavy metal skin, screens, sign tower, Miracle Mile entrance.

USE
- Folder "lasvegas", game id "lasvegas". Same importer and scripts as the other v4.2 circuits.
- The road line moved by 2.5 m typically and up to 8.3 m, the start line by about 4 m. Racing line, AI and any checkpoints made on the old version must be made again.
- Data in lasvegas_track_data.json: _new_pit, _new_flagPanels, _new_halfW (real half width), _new_line, _new_wallL/R.
- Pit limit starts s -161.4, ends at the pit exit line s 188.9. Use pitRoute (world positions) for the entry and exit road, not s and distance.
- Grid: pole is on the RIGHT, 2 m behind the start line, then every 8 m, right and left in turn. The chequered band is the real control line, 88 m before the start line. If the game counts laps at the start line, nothing changes for it.
- Race start 20:00 local, night.

HOTELS (new)
- Venetian (palace, lagoon, bridge, bell tower, library), Palazzo, Wynn, Treasure Island, Harrah's, LINQ, Flamingo, Caesars Palace, Forum Shops, Vanderpump, Horseshoe, Paris (Eiffel Tower, arch, balloon), Bellagio, Planet Hollywood, Cosmopolitan. One object per hotel, two texture sheets for all of them.
- Also copy Unity/Editor/F126CircuitImporter_v42.cs again: it now keeps those two sheets at 4096. Without it the windows get blurry and the fountains stay dark.
- The road, pits, stands and Sphere did not change.

SPHERE SLIDESHOW (new)
- Copy Unity/Runtime (F126SphereShow.cs and the folder "Resources") into Assets. The folder must keep the name "Resources".
- Put F126SphereShow on the circuit's root object. It finds the Sphere and the pictures by itself. Without it the ball shows the galaxy as a still picture.
- Pictures: Resources/Sphere_Slides, 10 of them, played in name order. Add, delete or rename to change the show, then build again.
- Time: "Seconds Per Picture" in the Inspector (8). For one picture put the time at the end of its name, for example 03_black_hole_15s.
- Own pictures: twice as wide as high (2048 x 1024). Keep the important part in the upper 60 %, the ball is cut off below that.
- "Video" takes a clip in place of the pictures.
- Tested here: the script compiles and the timing is right, against stand-ins for Unity. The shader could NOT be compiled here. Please press Play once.

WHERE IT COMES FROM
- Pit straight, Turns 1 to 4, grid boxes, kerb, pit wall, pit exit, garage front, building outlines, footbridges, ground colours: satellite photo of 12 Sep 2025 (Esri / Vantor, 0.34 m).
- Order of the garages, stops, pit entry off the straight, light panels, bridges in use: FIA documents for the 2026 race.
- Shape of the pit building, main grandstand, paddock hall, Turn 1 house and Turn 3 stand: aerial photo of a race week, published by Skift Meetings in Feb 2024 (so it shows the 2023 build).
- Sizes of the Sphere, High Roller and Eiffel Tower: published figures.
- Hotels: outlines and most heights from OpenStreetMap, layout of the street fronts from the satellite photo, looks and lighting drawn after photos (americansouthwest.net, vegaschanges.com, BizBash, hoteltiplasvegas.com, elkus-manfredi.com, snadisplays.com). No photo is inside the files.

CHECKS (on the exported files)
PASS  no holes and no steps in road, run-off or pit lane (19,101 ground points)
PASS  nothing on the track, run-offs or in the pit lane
PASS  walls sealed, no way out
PASS  pit road at most 2.5 cm off its data
PASS  1.94 M triangles full, 1.06 M light version (limit 3.5 M)
PART  330 of 20,807 crowd strips stand partly inside a neighbouring stand
OPEN  frame rate in the game. Our estimate is 447 draw parts at the worst spot on LOW, it was 480 before the new hotels (Mexico City 471, Miami 420, Interlagos 344)
OPEN  the Sphere shader and script in Unity

GUESSES
- City streets (Turn 5 to Turn 17): there is no photo with the race walls up. The road is what fits between the real kerbs, 12 to 15 m wide with half a metre for the wall. The middle line is the FIA map.
- Turn 3 run-off (about 8 m) and Turn 1 run-off barriers: placed from the 2023 aerial, not measured.
- Rows, heights and cladding of all stands. The main stand was half built on the 2025 photo, its length and depth are real.
- Other stands round the lap: number, places and size.
- Inside of the pit building, room and tent details on its roof, team houses in the paddock hall.
- Hotels: number of windows, exact heights of the ledges and size of the letters are judged by eye from the photos. Most of those photos are some years old, so small changes since then are missing. Hotel names are plain letters, not the real logos. Sponsors are made up.
- LINQ: purple light in the folded walls follows written descriptions, no night photo of the front could be opened. Screen and billboard pictures are our own. Harrah's: the arch at the north end mirrors the south one.
- Hotels, no close photo found: Cosmopolitan street front, back sides, Caesars entrance canopy, Bellagio shore west of the satellite photo, Wynn's low building. Treasure Island's corner building and Casino Royale are still plain.
- The two temporary bridges on Koval Lane and near Turn 6.
- The roof canopy carries card suits in place of the real logo.
- Lap is 6191 m here, 6201 m officially.
- Planet Hollywood: the 2024 photos show scaffolding beside the round shop, so the wavy metal skin follows older night photos and may look different today. Heights of the screens are read from photos, screen pictures are our own, the sign tower carries a star in a ring and not the hotel's logo. Shops south of the skin (z 790 to 830) are simplified.
