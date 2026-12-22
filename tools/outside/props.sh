#!/bin/sh
# The outdoor props from start to finish: models, one shared texture, packed files (about 3 minutes).   sh tools/outside/props.sh [build|bake]
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; mkdir -p ../../public/outside; export PROPS_OUT="$(pwd -W 2>/dev/null || pwd)/../../public/outside" PROPS_DIMS="$(pwd -W 2>/dev/null || pwd)/dims.json" PROPS_SCALE=.25 PROPS_GAP=24
[ "$1" = bake ] || "$B" -b --factory-startup -P buildprops.py 2>&1 | grep "BUILT\|FAILED\|Error"
[ "$1" = build ] || "$B" -b props.blend -P ../kitchen/bakeprops.py -- 4096 2>&1 | grep "PACK\|packed\|used\|atlas\|done\|Error"
