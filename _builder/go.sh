# build + validate one circuit, short report
k=$1; echo "== $k"; python3 build.py $k > out/$k.log 2>&1; grep -E "Error|line [0-9]+, " out/$k.log | tail -4; grep -oE "'(tris_LOD0|tris_LOD1|barrier_from_map_share|parked_cars|trees)': (\[[^]]*\]|[0-9]+)" out/$k.log | tr '\n' ' '; echo
python3 floatcheck.py $k > out/$k.float 2>&1
python3 validate.py $k 2>&1 | grep -E "^$k|Error|line "|sed 's/"samples".*"collider_faces/..."collider_faces/;s/^.*road_vs/road_vs/;s/"pit_worst.*"pit_missing/"pit_missing/'
