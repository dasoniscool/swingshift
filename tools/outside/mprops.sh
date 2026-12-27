#!/bin/sh
# The mart's props from start to finish: models, one shared texture, packed files.   sh tools/outside/mprops.sh [build|bake]
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; mkdir -p ../../public/mart; H="$(pwd -W 2>/dev/null || pwd)"; export PROPS_OUT="$H/../../public/mart" PROPS_DIMS="$H/mdims.json" PROPS_SCALE=.25 PROPS_GAP=24 PROPS_LO=.20
[ "$1" = bake ] || "$B" -b --factory-startup -P mbuild.py 2>&1 </dev/null | grep "BUILT\|FAILED\|Error:"
[ "$1" = build ] || "$B" -b mprops.blend -P ../kitchen/bakeprops.py -- 4096 2>&1 </dev/null | grep "PACK\|packed\|used\|atlas\|done\|Error:"
