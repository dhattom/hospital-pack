#!/bin/sh
# Folha de telas (Edge) + area externa (Blender). Uso: sh scripts/exterior.sh [escala %] [cameras] [amostras]
cd "$(dirname "$0")/.." || exit 1
P=$(cygpath -m "$PWD")
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
"$EDGE" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=2048,2048 --screenshot="$P/textures/decals.png" "file:///$P/scripts/decals.svg" >/dev/null 2>&1
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P scripts/exterior.py -- "$@" 2>&1 | grep -E "PECA|TOTAL|Imagem|CONF|Traceback|File|line|rror"
