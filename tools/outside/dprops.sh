#!/bin/sh
# The desert's props from start to finish: models, one shared texture, packed files.   sh tools/outside/dprops.sh [build|bake]
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; mkdir -p ../../public/desert; H="$(pwd -W 2>/dev/null || pwd)"; export PROPS_OUT="$H/../../public/desert" PROPS_DIMS="$H/ddims.json" PROPS_SCALE=.25 PROPS_GAP=24 PROPS_LO=.24
[ "$1" = bake ] || "$B" -b --factory-startup -P dbuildprops.py 2>&1 </dev/null | grep "BUILT\|FAILED\|Error:"
[ "$1" = build ] || "$B" -b dprops.blend -P ../kitchen/bakeprops.py -- 4096 2>&1 </dev/null | grep "PACK\|packed\|used\|atlas\|done\|Error:"
