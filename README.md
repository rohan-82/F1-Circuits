# F1 26 circuits (v3)

Thirteen circuits for F1 26 (Unity 6.3 LTS, URP): Monaco, COTA, Miami, Las Vegas, Buddh, Interlagos, Montreal, Baku, Jeddah, Madrid, Zandvoort, Hungaroring and Mexico City.

![Previews](Previews/all_circuits.jpg)

![Previews of Jeddah, Madrid, Zandvoort, Hungaroring and Mexico City](Previews/new_circuits_dec2026.jpg)

*Blender renders. The pack has passed its tests in Blender but has not been opened in Unity yet.*

## Use it
1. On GitHub choose **Code > Download ZIP**, or run `git clone`.
2. Follow [README_INTEGRATION.md](README_INTEGRATION.md). Start with COTA.
3. The import script expects the circuit folders inside `Assets/.../F1_v2_Circuits`, so keep that folder name.

Each circuit folder holds `FBX`, `Textures` and `<circuit>_track_data.json`. Blender and OBJ files are not included, so `MANIFEST.sha256` lists some files that are not here.

Zandvoort's banked corners and Madrid's Turn 12 are flat for now: the game stores one height per lap position, so banking needs a game change first.

## Sources and limits
See [INVENTORY.md](INVENTORY.md) for every source, its licence and what is approximate.

- Map data (c) OpenStreetMap contributors, ODbL
- Track lines and heights: github.com/Nickmurkens200/F1-3D-trackmaps (no licence file found) and OpenF1
- Aerial photos: USGS National Map (public domain). Scanned materials: Poly Haven (CC0)

Private fan project for a small group of friends. Not affiliated with Formula 1, the FIA or any circuit. Please do not redistribute.
