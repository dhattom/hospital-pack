# Roblox Studio: envio, montagem e funcionamento

## Envio e IDs
- Envio em lotes, cada um com autorização: 1) `lote1_teste.fbx` (cama, painel, monitor, 2 portas: 11 malhas) e as 4 texturas; 2) `furniture.fbx` (119), `signs.fbx` (81) e `exterior.fbx` (27). **Lote 1 enviado e aprovado pela moderação em 2026-12-12** (autorizado; não reenviar). **Lote 2 enviado e aprovado pela moderação em 2026-12-12** (autorizado; não reenviar).
- IDs do lote 2: móveis (`furniture`) 103427136564542, placas (`signs`) 106927726642160, área externa (`exterior`) 101277428433911.
- IDs do lote 1: modelo `hospital_test_meshes` 97280718256944; imagens: cor 127196920614523, rugosidade 127251119488788, metal 136451122345031, telas e placas (`decals`) 111019882102218. "Uso aberto" não foi pedido nem ligado.
- Teste do lote 1 no Studio (lugar placeId 126413799480841, `workspace.HospitalTest`; malhas em `ServerStorage.HospitalMeshes`), em edição e em jogo: 11 de 11 malhas carregam, medidas iguais às do `meshes.json`, texturas, tela e vidro certos, nada espelhado, sem erro no console. Imagens em `previews/studio/`. Não testado: colisão, celular, outra conta.

## Montagem
- Montagem no Studio: ponto do Blender (x, y, z) vira (-x, z, y); peça = `CFrame.new(-x, z, y) * Angles(0, rad(giro), 0) * Angles(-rad(inclinação), 0, 0)`; cada parte fica em `* CFrame.new(-cx, cz, cy)` do `centro`. `atlas` = SurfaceAppearance com cor, rugosidade e metal; `screen` = SurfaceAppearance só com `decals`; `light` = Neon; `glass` = Vidro com transparência 0.7.
- **Prédio montado no Studio em 2026-12-12**: `python scripts/make_place.py` junta os 3 layouts e gera `export/roblox/HospitalTest.rbxlx`, com `scripts/roblox/Build.luau` (montador) e `DoorController.server.luau` (portas). Abrir e rodar em edição `require(game.ServerStorage.Build)()` (uns 85 s): 870 peças e 20 cortinas, 1.950 blocos, 5.583 instâncias, 0 problemas. O arquivo já está salvo com o prédio montado; rodar `make_place.py` de novo o sobrescreve sem o prédio. Fechar o lugar no Studio antes de gerar.
- Colisão: definir `CollisionFidelity` depois de criar a malha não pega; o montador usa `CreateMeshPartAsync`. Placas e enfeites não têm colisão; árvores, postes e plantas só no tronco; tomógrafo, cabines e elevador usam a precisa.
- Portas: 56 folhas com porta que funciona. Entradas de vidro abrem sozinhas (11 studs); as demais têm aviso de interação. Atributo `Open` no modelo abre e fecha; folhas com o mesmo `Group` andam juntas. As dos depósitos (x = 115) abrem para o hall, porque para dentro trancavam a passagem.
- A escada do 2º andar ao telhado não estava nos layouts (só aparecia como cenário); `make_place.py` a acrescenta, igual à aprovada.
  - `workspace.Hospital` agora é um Model com pivô na origem. Elevador e cortinas calculam posições a partir dele; testado com o prédio em outro lugar, girado 90° e com StreamingEnabled. Não mudar o pivô.
  - `LightingSetup` (script desligado) vai junto com os valores de luz das imagens.

## Elevador, cortinas e camas
- **Elevador, cortinas e camas funcionando (2026-12-12)**, scripts em `scripts/roblox/`, testados em jogo com console sem erros:
  - `ElevatorController`: atributo `Call` (1, 2 ou 3) em `Hospital.Elevator`; `Floor` diz o andar. Botão do hall na tecla F; painel no centro da cabine com E, R e T (alcance 6,2, sem linha de visão, para não aparecer no hall, na escada nem no banheiro). Leva o personagem aos 3 andares (uns 5 a 9 s), espera 4 s e não sai com alguém na soleira. A cabine usa a colisão da própria malha: caixas invisíveis deixavam a câmera do lado de fora.
  - **Elevador travava na subida com alguém dentro (achado e corrigido em 2026-12-13):** o servidor vê o jogador atrasado, e o piso da cabine batia nesse corpo e saía do alvo. Agora, no servidor, a cabine ignora personagens (`NoCollisionConstraint` chamados `ElevatorRider`) e o script de cliente `ElevatorRider.client.luau` a mantém sólida para o próprio jogador. Os dois scripts andam juntos. Com Server Authority a exceção fica desligada (não testado). 15 viagens certas, com rede normal, 4G e 3G simulados, e após renascer. `HospitalTest.rbxlx` atualizado e reaberto na conta principal: scripts iguais aos arquivos e mais 6 viagens certas.
  - `CurtainController`: atributo `Closed` em cada `Curtain` (20; malha `bay_curtain_8` redimensionada). As 20 fecham; amostra de 5 reabriu.
  - `BedController`: atributos `Back` (0, 30, 60) e `Raised` em cada `HospitalBed` (14; sobe 0,6). Amostra de 4 testada. O montador acrescenta 2 colunas de metal sob cada cama.
  - Alcance padrão dos avisos: 6 studs. Na UTI, a cortina fechada encosta no banquinho.
