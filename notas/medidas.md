# Medidas e plantas

## Medidas aprovadas (studs)
- Prédio 128 × 96, andar de 14 (12 livres), topo 31. Corredores 12. Paredes externas 1, internas 0,5.
- Portas: simples 4,5 × 8; dupla 8 × 8; entrada automática 12 × 9. Elevador 8 × 12. Escada 6 de largura, degraus 1 × 1,5.
- Cobertura da ambulância 48 × 24 com 14 livres. Heliponto 48 × 48.
- Térreo: emergência 48 × 40, saguão 40 × 40, café 24 × 40, farmácia 16 × 40, trauma (2 leitos) 32 × 44, atendimento (6) 40 × 44, raio-X e tomografia 24 × 44, banheiros 12 × 44, escada e elevador 20 × 44.
- 2º andar: 8 quartos de 16 × 28, UTI (6) 32 × 56, 2 cirurgias 24 × 32, 2 preparos 24 × 24, enfermagem 28 × 56, escada e elevador 20 × 56.
- Móveis (L × A × F): cama 4 × 4 × 8, maca 3 × 3,5 × 7,5, monitor 1,5 × 6 × 1,5, soro 1,5 × 7 × 1,5, mesa de cirurgia 3 × 3,5 × 8, balcão 16 × 4 × 4, cadeira de espera tripla 7 × 3,5 × 2,5, cadeira de rodas 2,8 × 3,8 × 3,8, armário de remédios 4 × 7 × 1,5, tomógrafo 8 × 8 × 12.
- Cores: paredes branco-quentes, faixa azul-petróleo, piso cinza-claro, madeira clara, metal escovado, fachada de tijolo bege com vidro.
- Funciona: portas automáticas e manuais, elevador, luzes, cortinas dos leitos, camas que sobem e descem.

## Térreo (frente para a rua em y = 0)
- Frente: emergência x 0-48, saguão 48-88, café 88-112, farmácia 112-128. Corredor y 40-52. Fundos: trauma 0-32, atendimento 32-72, raio-X 72-83, tomografia 83-96 (comando das duas em y 84-96), banheiros 96-108, elevador, escada e um depósito 108-128.
- Medidas que escolhi, fora da tabela aprovada: porta do elevador 4,6 × 8; aberturas do saguão para o corredor 8 × 10; balcão do café 14,2 × 5,35 × 2,9; sofá 6,9 × 3,3 × 2,7; estante da farmácia 8 × 7,35 × 2,3; bancada com armário 8 × 7,9 × 1,9; cabine de banheiro 5,5 × 7,3 × 6; mesa de raio-X 3,4 × 3,1 × 8; máquina de venda 3,3 × 7 × 2,55.

## 2º andar
- Quartos 201 a 208 na frente (y 0-28, de oeste para leste), corredor y 28-40. Fundos: UTI x 0-32; preparos 1 e 2 x 32-56 e 56-80 (y 40-64), com as cirurgias 1 e 2 atrás (y 64-96); enfermagem 80-108 (y 40-66), com materiais 80-94 e copa da equipe 94-108 atrás; elevador, escada e rouparia 108-128.
- Medidas que escolhi, fora da tabela aprovada: carrinho de anestesia 2,7 × 6,2 × 2,6; ventilador 1,9 × 5,4 × 2; mesa de instrumentos 5,3 × 3,1 × 2; mesa auxiliar 2,2 × 3,6 × 1,6; lavatório cirúrgico 6 × 5,75 × 1,9; torre de equipamentos no teto 3,9 × 7,3 × 2,3; carrinho de roupa 3,9 × 5 × 1,9; geladeira 3 × 6,9 × 2,75; armários da equipe 4,5 × 7 × 1,6; micro-ondas 2 × 1,2 × 1,4; tela de parede 3,8 × 2,8; guarda-corpo 5,9 × 3,7.
- O quadro branco do quarto perdeu o texto "Room 204" (repetia nos 8 quartos); o número fica na placa da porta. A poltrona ficou mais no canto da janela que no quarto de amostra, para liberar o lado da cama.
- Conferir sem gerar imagem: passar um nome de câmera que não existe, ex.: `sh scripts/ground.sh 10 nenhuma 1`. Um teste em 10% sobrescreve as imagens boas.

## Área externa (rua ao sul, y negativo; piso do térreo em z = 0, telhado em z = 28)
- Cobertura da ambulância: lado oeste, x -24 a 0, y 22 a 70, 14 livres, na porta da sala de trauma (y 42-50), com duas ambulâncias. Marquises: emergência x 14-34 e entrada principal x 57-79, 11 livres.
- Telhado com platibanda até 31. Heliponto 48 × 48 em x 40-88, y 22-70, 2 acima do telhado, com rampa até a casa da escada e do elevador (x 108-128, y 40-96, 10 livres, topo a 39). A rampa está em `rampas` no layout (bloco inclinado).
- Para chegar ao telhado, o 2º andar mudou depois de aprovado: teto aberto na escada e no elevador, segundo lance de escada no lugar do guarda-corpo (que foi para o telhado), janela leste de y 84-92 para 69,5-77,5, quadro e extintor do hall mudados de parede, uma luz a menos.
- Terreno x -72 a 152, y -80 a 120: 11 vagas de 10 × 20 (2 acessíveis), via interna, duas saídas para a rua, gramado, 25 árvores, totem, postes, bancos. Rua pública e árvores distantes são `prov` (só cenário).
- Medidas que escolhi, fora da tabela aprovada: ambulância 9,2 (com espelhos) × 9,7 × 21,9; totem 17 × 7,5 × 2,6; aparelho de ar 11 × 6,5 × 7,3; poste 17,8 de altura; biruta 12; árvores 17 a 22; banco 6 × 3,4 × 2,3; balizador 1 × 3,2; hidrante 1,5 × 2,6; letreiro da fachada 2,5 de altura de letra.
- Cores novas no fim do atlas (`kit.py`): duas de folha e uma de casca. Asfalto, grama, calçada, telhado e tinta são materiais do Blender, como os pisos.
