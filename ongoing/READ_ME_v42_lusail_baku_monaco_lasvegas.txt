F1 26 - v4.2: Lusail, Baku, Monaco, Las Vegas (25 Dec 2026)
Tested in Blender with my own checks. NOT opened in Unity. Not finished until Rohan likes it.
COTA, Miami, Interlagos (and later Mexico City) have their own read-me.

INSTALL (one circuit first, then the rest)
1. Delete the old folder of that circuit in Resources/Tracks/F1_v2_Circuits (old materials would be reused). Copy the new folder in.
2. Editor script: DELETE F126CircuitImporter_v41.cs, copy Unity/Editor/F126CircuitImporter_v42.cs. Same class name inside, so never keep both.
   Your own F126CircuitImporter.cs stays as it is.
3. Copy Unity/Runtime/F126TrackSignals.cs and F126TeamBoards.cs (replace the old signals script). Put both on the circuit's root object.
4. Run Tools/v2_circuits/build_data.py for that circuit (new pit route, widths, walls, lamps).
   Las Vegas: the start line moved 92 m back to its real place, so all its old lap distances are wrong. Rebuild its data fully.

WHAT CHANGED
All four   real team names in plain letters, one object per team. Pit road, garages, boxes, lines from the 2026 FIA drawings.
           One line where the limit starts, one where it ends. Entry light, exit light. No speed boards, no overhead signs in the pits.
           One asphalt, no cracks or patches. Paddock with team units, tyre area, cases, buggies, people, fences with gates.
Baku       44 garages, the entry loop, the exit round Turn 1 on its own road.
Monaco     old pits thrown away. Own curved pit road, 14 garages, S-bend entry, exit after Turn 1, yellow warning arrows on the start straight,
           team units on the quay by the harbour.
Las Vegas  new: 43 garages, pit entry S-bend, exit inside Turn 1, 11 team units behind the garages, light trusses round the whole lap,
           317 lit shop and casino fronts, own picture on the Sphere (the old film advert is gone), 29 race stands (without roofs, as in reality).

PIT NUMBERS (s = metres from the start line, minus = before it. Full list per circuit: "_new_pit" in <circuit>_track_data.json)
            limit   starts   ends    first box  last box  apart
Lusail      80      -369.5   134.6   -206       54        26 m
Baku        80      -163     154     see file             18.3 m
Monaco      60      -318*    12*     see file
Las Vegas   80      -165     185.4   -34.9      165.1     20 m
* Monaco: s in "_new_pit" is measured along the PIT ROAD, not along the lap (the pit road is its own road there). Use the positions (stop_pos, exit_lights).
  On the lap the limit starts about 355 m before the start line and ends about 10 m after it.
Pit side of the lap: Lusail right, the other three left (pitSide in the file).

GAME CODE THAT STILL HAS FIXED NUMBERS
The limiter starts at s -220 and ends at +200 on every track, boxes stand every 33 m from -165. That fits none of these pits.
  Track.cs 458, 507, 547-548 | RaceSim.Race.cs 53, 238, 280, 330, 360, 366, 379 | RaceSim.Player.cs 111
  RaceSim.Procedures.cs 438, 446 | RaceSim.SafetyCar.cs 179, 190   (line numbers from the 24 Dec copy)
Best fix: read limit_start_s, limit_end_s and boxes from "_new_pit". Monaco also needs 60 instead of 80.

CAREER MODE: garage order by last season's constructors
1. At the end of a season save the order of Career.Constructors() (team numbers as in Teams.All).
2. Next season: teamBoards.SetOrder(thatOrder). Names and colours in the garages, on the pit wall and the team units follow.
3. ComputeGarages() must give the cars their boxes in the same order (it uses Teams.All order now, Red Bull first).
Season 1 = 1,3,0,2,5,6,4,9,7,8,10 (McLaren, Mercedes, Red Bull, Ferrari, Williams, Racing Bulls, Aston Martin, Haas, Audi, Alpine, Cadillac).

LIGHTS (F126TrackSignals)
SetAll(Flag.Green)  Set(7, Flag.Yellow)  SetPitEntry(false) = red  SetPitExit(false) = red  SetPitExitWarning(true) = Monaco's yellow arrows
Lamp positions for the night circuits: <circuit>_placements.json, "floodlights" (track) and "pit_roof_lights" (pits, paddock).
Las Vegas has 319 track lamps: bake them or run only the nearest 8 to 12.

CHECKS                                        Lusail     Baku       Monaco     Las Vegas
No holes in road, run-off, pit lane           PASS       PASS       PASS       PASS
Nothing on the track or in the pit lane       PASS       PASS       PASS       PASS
Stricter ground test up to the walls          PASS       PASS       PASS       PASS
Walls sealed                                  PASS       PASS       PASS       PASS
Pit road height against its data (worst)      1.1 cm     1.6 cm     5.0 cm     4.6 cm
Triangles full / light (limit 3.5 M)          2.13/1.13  3.09/0.98  2.29/1.25  1.94/1.03
Draw parts, worst spot HIGH / LOW (estimate)  438/424    581/545    483/443    461/421
Files checked on the laptop                   PASS       PASS       PASS       PASS
Pit lane looked at entry to exit              PASS       PASS       PASS       PASS
Road width really changing                    measured   part       part       GUESS
Landmarks checked against web photos          before     before     before     NO (see below)
Runs on LOW on the weak PC                    OPEN       OPEN       OPEN       OPEN
Opened in Unity                               NO         NO         NO         NO

GUESSES
All        Team colours come from the game. Sponsors, shop and casino names are made up. Look of pit stands and team units.
Lusail     The real entry and exit have a black overhead frame and an 80 board: left out on request. The real exit has two lines and two dashed rows:
           one each here. The entry light is an extra, the real one uses light panels 18 and 19.
Baku       Pit road stands up to 3 m further from the track than drawn and is about 1 m wider after Turn 1 (the map leaves no room for the wall).
           Limit line, safety car lines read from a sketch. 3 of 11 team units fill gaps in the mapped row. Overhead frame and 80 board left out.
Monaco     Garage width 15.2 m, limit lines, safety car lines, where the exit road joins, team stands on the harbour side, places of the units on the quay.
           Real pit asphalt is reddish, here it is the same as the track. Speed boards left out.
Las Vegas  Road width all round (12 to 14.8 m). Limit line at -165 (read from the sketch), exit joins at about 268 to 318.
           Paddock layout (no plan). Building fronts at street level. Truss positions. Stand places and sizes.
           The FIA map and our road differ by about 3.5 m in the middle and up to 12 m at some spots: I kept our road because it matches the street map.
           Lap is 6169 m here, officially 6201 m. The FIA drawing prints the box row in the opposite order to the garages: I used the garage order.
           The overhead frame at the pit entry, the big sign at the exit and the blue paint are left out.
           Sphere, tower, big wheel, fountains and palaces come from the earlier version and were not compared with photos again.

QUESTIONS
1. The real timing line is before the start line (Lusail 276 m, Baku 134 m, Las Vegas 92 m). The chequered line is still at s = 0. Move it?
2. Who sets the brightness of the floodlights in the game?
3. The feedback message ended with "also". What came after it?

PLEASE CHECK IN THE GAME
1. Pit lane from entry to exit: does the car stay on the road, do the walls stop it?
2. fps and draw calls: start straight, just after Turn 1, and the slowest spot of the lap.
3. Anything pink, floating or see-through.
4. AI pit stop with the new route.
