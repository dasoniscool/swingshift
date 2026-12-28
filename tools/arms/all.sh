# Builds the whole military set, a few at a time: sh tools/arms/all.sh [names...]
cd "$(dirname "$0")/../.."; B=D:/Downloads/blender.exe; L=${@:-rifles:Tarn rifles:Kesh rifles:Varg pistols:Moth pistols:Trill pistols:Hornet parts hands trooper stuff}
echo $L | tr ' ' '\n' | xargs -P 3 -I{} sh -c "$B -b --factory-startup -P tools/arms/build.py -- {} 2>&1 | grep -E 'MADE|Error|line '"
