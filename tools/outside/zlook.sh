#!/bin/sh
# Pictures of the zoo's props, several at once.   sh tools/outside/zlook.sh <folder> <parts> <columns> [names...]
B="D:/Downloads/blender.exe"; cd "$(dirname "$0")"; O="$1"; N="$2"; C="$3"; shift 3; mkdir -p "$O"; i=0
while [ $i -lt $N ]; do ( [ $# -gt 0 ] && L=$(echo $* | tr ' ' '\n' | awk "NR%$N==$i") || L=@$i/$N; "$B" -b --factory-startup -P zlook.py -- $O/a$i.jpg $C $L 2>&1 | grep "ANIMAL\|FAILED\|Error\|line " | grep -v HIP > $O/a$i.txt ) & i=$((i+1)); done; wait; cat $O/a?.txt | grep -v ANIMAL; grep -h ANIMAL $O/a?.txt | awk '{n++; t+=$4} END {print n, "built, triangles", t}'
