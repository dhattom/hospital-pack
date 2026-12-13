# Testes

- Testado em jogo (Studio, PC): da rua ao heliponto e de volta a pé; todas as salas alcançáveis por um corpo de 2 studs (com as portas abertas); os 5 tipos de porta e a de correr abrem e fecham; as portas fechadas testadas bloqueiam; console vazio. Até 134 chamadas de desenho e 621 mil triângulos na vista aérea; jogo todo com 2.025 MB de memória no Studio (inclui o próprio Studio).
- Não testado: quadros por segundo reais (o Studio em segundo plano ficou preso em 16), celular. NPC com raio de 1,3 no PathfindingService não acha caminho até alguns quartos; usar raio 1.
- Ainda não testado: celular, controle, jogo **publicado** pela outra conta, vários jogadores e FPS real (o Studio em segundo plano trava em ~16).
  - **Segunda conta testada em 2026-12-13**, em lugar novo não salvo: 233 de 233 malhas e aparências e as 4 imagens carregam sem "Uso aberto"; 52 folhas de porta, 20 cortinas e 14 camas funcionam; entrada automática e elevador certos; console sem erros.
