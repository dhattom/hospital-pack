#!/bin/sh
# Thumb automática: render 3D no Blender e depois texto e sombras.
# Uso (na raiz do projeto): sh scripts/thumb.sh
# Usa o programa "blender" do PATH (ou BLENDER=/caminho/blender sh scripts/thumb.sh).
set -e
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-blender}"
"$BLENDER" -b --factory-startup -P scripts/thumb_render.py
python3 scripts/thumb_compose.py
