# Arquivos e como gerar

## Arquivos
- `scripts/kit.py`: atlas (cor, rugosidade, metal) e formas. `scripts/furniture.py`: móveis do quarto. `scripts/furniture_ground.py`: móveis do térreo. `scripts/decals.svg`: telas e placas (folha 2048 × 2048).
- `scripts/arch.py`: paredes, vãos, janelas, luzes, câmera. `slab`, `put` e `panel` anotam tudo em `REC`, que vira `export/ground_layout.json` (blocos, peças e luzes) para remontar no Studio.
- `scripts/ground_floor.py`: térreo. Também confere peças que se cruzam, peças na parede e se dá para chegar a cada sala (linhas `CONF`). Nomes com `prov` são cenário provisório, fora do layout.
- `scripts/common.py`: o que os andares compartilham (portas, trilhos, corrimão, lado de fora, conferência `check`).
- `scripts/second_floor.py` e `scripts/furniture_second.py`: 2º andar e os móveis dele; layout em `export/second_layout.json`. O piso fica em z = 0 no arquivo; no prédio, somar 14.
- `scripts/exterior.py`, `exterior.sh` e `scripts/furniture_exterior.py`: área externa; layout só do que é novo em `export/exterior_layout.json`. Junta `ground_floor.blend` (z 0) e `second_floor.blend` (z 14) como cenário (`interno`), por isso rodar os andares antes. Em `arch.py`, `A.Z` soma altura a tudo que é criado depois (telhado: 28).
- `scripts/make_place.py` e `scripts/roblox/`: montagem no Studio (ver `notas/studio.md`).
- `scripts/sample_room.py`: quarto de amostra, referência de estilo.
- Rodar: `sh scripts/sample.sh [escala %] [cameras]` e `sh scripts/ground.sh` ou `second.sh [escala %] [cameras ou todas] [amostras]`. Para testar, usar `50 todas 96` (uns 2 min); em 100% leva uns 15 min, rodar em segundo plano.
- Imagens em `previews/`, `previews/terreo/`, `previews/segundo/` e `previews/externa/`, com cópia em `../medieval-pack/previews/hospital/` para os links abrirem no app. Cenas: `sample_room.blend`, `ground_floor.blend`, `second_floor.blend`, `exterior.blend`.
- Cama em 3 malhas (base, estrado, encosto com origem na dobradiça) para poder animar. Porta do banheiro do quarto é de correr, porque a de abrir bloquearia a passagem.

## Andares e exportação
- Térreo pronto no Blender em 2026-12-12, aprovado em 2026-12-12: 269 peças, 74 malhas diferentes, uns 460 mil triângulos com as repetições. Todas as salas alcançáveis por um personagem de 2,6 de largura, com as portas abertas (simulação no Blender, não no Studio).
- Ao levar para o Studio: malhas com muitas cópias (maca, cadeiras, monitor) são as primeiras a simplificar se o celular sofrer.
- Pisos, paredes, azulejo e forro ainda são materiais do Blender: no Studio precisam virar peças com material próprio.
- 2º andar aprovado em 2026-12-12 (depois mudou para dar acesso ao telhado, ver Área externa em `notas/medidas.md`): 432 peças, 98 malhas, uns 857 mil triângulos com as repetições. Todas as salas alcançáveis na mesma simulação.
- Área externa aprovada em 2026-12-12: 192 peças, 43 malhas, uns 444 mil triângulos com as repetições. Telhado, heliponto, entradas, vagas e baias alcançáveis na mesma simulação.
- Sem carros nem helicóptero (oferecidos como extra; o usuário não pediu).
- Arquivos para o Studio em `export/roblox/` (2026-12-12): 168 peças diferentes em 238 malhas (separadas por material: atlas, screen, light, glass), 4 FBX e 4 PNG; `meshes.json` traz o centro de cada malha em relação à origem da peça e o nome usado em cada layout. Gerar: rodar os 3 andares, depois `blender -b --factory-startup -P scripts/export_roblox.py` e conferir com `check_roblox.py`. Maior malha: ambulância, 17.762 triângulos (limite do Roblox: 20 mil).
- Thumb automática (2026-12-13): `sh scripts/thumb.sh` roda `scripts/thumb_render.py` (render 3D 4K do `exterior.blend` com contornos Freestyle, enquadramento automático, `promo/thumb_3d_raw.png`) e depois `scripts/thumb_compose.py` (sombras, selo H e textos, `promo/thumb.png`). Precisa do Blender 5.3 e do Pillow. Não testado o render completo nesta sessão (memória insuficiente).
