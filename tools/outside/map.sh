#!/bin/sh
# One outdoor map from start to finish: model, light map, light grid, files.   sh tools/outside/map.sh <street|garden|desert|mart> <scratch folder> [samples] [mesh]   (mesh = shapes only, keeps the light)
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; export BAKE_TMP="$2"; F="PACK\|baked\|grid\|DONE\|Error\|error:\|pieces\|line \|turned"
"$B" -b --factory-startup -P $1.py 2>&1 | grep "$F" | grep -v HIP
"$B" -b $1.blend -P bakeworld.py -- $1 4096 1 mesh 2>&1 | grep "$F" | grep -v HIP; [ "$4" = mesh ] && exit
rm -f "$2/$1/lm.npz" # never go on with the light of an older version
"$B" -b $1.blend -P bakeworld.py -- $1 ${SIZE:-4096} ${3:-96} room 2>&1 | grep "$F" | grep -v HIP; [ -f "$2/$1/lm.npz" ] || { echo "THE LIGHT BAKE FAILED"; exit 1; }
"$B" -b $1.blend -P bakeworld.py -- $1 4096 1 grid 2>&1 | grep "$F" | grep -v HIP; HUE=$([ $1 = snow ] && echo 1) python ../kitchen/filterlight.py "$2/$1" $1
