#!/bin/sh
# Folha de telas (Edge) + quarto de amostra (Blender). Uso: sh scripts/sample.sh [escala %] [cameras]
cd "$(dirname "$0")/.." || exit 1
P=$(cygpath -m "$PWD")
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
"$EDGE" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=2048,2048 --screenshot="$P/textures/decals.png" "file:///$P/scripts/decals.svg" >/dev/null 2>&1
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P scripts/sample_room.py -- "$@" 2>&1 | grep -E "PECA|TOTAL|Imagem|Error|Traceback|File|line|rror"
