#!/bin/sh
# The zoo's props from start to finish: models, one shared texture, packed files.   sh tools/outside/zprops.sh [build|bake]
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; mkdir -p ../../public/zoo; H="$(pwd -W 2>/dev/null || pwd)"; export PROPS_OUT="$H/../../public/zoo" PROPS_DIMS="$H/zdims.json" PROPS_SCALE=.25 PROPS_GAP=24 PROPS_LO=.20
[ "$1" = bake ] || "$B" -b --factory-startup -P zbuild.py 2>&1 </dev/null | grep "BUILT\|FAILED\|Error:"
[ "$1" = build ] || "$B" -b zprops.blend -P ../kitchen/bakeprops.py -- 4096 2>&1 </dev/null | grep "PACK\|packed\|used\|atlas\|done\|Error:"
