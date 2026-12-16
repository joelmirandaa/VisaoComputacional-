# Regras de Negócio (RN)

Regras do domínio (o cubo mágico e o robô) que valem independentemente de como o sistema é implementado.

> Toda regra é validada no código do PC (o "backend" deste projeto) antes de enviar comandos ao robô.

## Resumo

| ID | Nome | Módulo | Status |
| --- | --- | --- | --- |
| RN-001 | Notação e orientação padrão | cubo | Ativa |
| RN-002 | Estado do cubo válido | cubo | Ativa |
| RN-003 | Só a face de baixo gira | planejador | Ativa |
| RN-004 | Como medir movimentos e tempo | interface | Ativa |
| RN-005 | Sem homing, sem movimento | firmware | Ativa |
| RN-006 | Dancinha só com o cubo solto | firmware | Ativa |

---

## RN-001 — Notação e orientação padrão

- **Descrição:** Faces `U` (cima), `R` (direita), `F` (frente), `D` (baixo), `L` (esquerda), `B` (trás). Movimentos na
  notação Singmaster: letra = 90° horário olhando para a face, `'` = anti-horário, `2` = 180°. Rotações do cubo inteiro:
  `x`, `y`, `z`. Estado em string de 54 caracteres na ordem `U R F D L B`, cada face lida linha a linha, do canto
  superior esquerdo ao inferior direito (formato do `kociemba`).
- **Aplica-se a:** RF-001, RF-004, RF-012
- **Exemplo:** resolvido = `UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB`.

## RN-002 — Estado do cubo válido

- **Descrição:** Um estado só é aceito se: (1) tem exatamente 9 adesivos de cada cor; (2) os 6 centros têm cores
  diferentes; (3) todas as 8 quinas e 12 arestas existem e não se repetem; (4) a orientação das quinas soma múltiplo
  de 3, a das arestas é par e a paridade das permutações de quinas e arestas é igual.
- **Aplica-se a:** RF-004, RF-010
- **Ação / resultado:** estado inválido → não resolve; mostra qual regra falhou e pede nova leitura ou correção (RF-011).

## RN-003 — Só a face de baixo gira

- **Descrição:** O robô só gira a camada `D` (com a pinça segurando as de cima). Para girar outra face, o cubo é
  reorientado com `GIRAR_CUBO` (`y`) e `TOMBAR` (`x'`) até a face ficar embaixo. O planejador acompanha a orientação
  atual do cubo durante toda a solução.
- **Aplica-se a:** RF-012
- **Exemplo:** cubo na orientação padrão, movimento `F` → `TOMBAR` (F vai para baixo) e `GIRAR_D +90`.

## RN-004 — Como medir movimentos e tempo

- **Descrição:** "Movimentos" = tamanho da solução em notação HTM (`U2` conta 1). "Primitivas" = operações físicas do
  robô. "Tempo" = do aperto do botão até o último movimento, mostrado em `mm:ss`, com tempos parciais de leitura,
  cálculo e execução.
- **Aplica-se a:** RF-007

## RN-005 — Sem homing, sem movimento

- **Descrição:** O firmware recusa comandos de movimento da base (`ERR SEM_HOME`) até fazer o homing com sucesso.
  Se a microchave não for acionada em 1,2 volta, responde `ERR HOME_FALHOU`.
- **Aplica-se a:** RF-015

## RN-006 — Dancinha só com o cubo solto

- **Descrição:** A dancinha só começa com a pinça aberta e o braço afastado do cubo, para não derrubar ou desmontar o
  cubo resolvido.
- **Aplica-se a:** RF-018
