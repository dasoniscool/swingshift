#!/bin/sh
# room.py -> light map -> cleaned picture + files.   sh rebake.sh <scratch folder>   (about 2 minutes)
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; export KITCHEN_TMP="$1"
"$B" -b --factory-startup -P room.py 2>&1 | grep "tris\|Error"
"$B" -b room.blend -P bakeroom.py -- 4096 ${2:-96} room 2>&1 | grep "PACK\|baked\|Error"
python filterlight.py "$1"
