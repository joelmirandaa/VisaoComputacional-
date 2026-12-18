# Requisitos Funcionais (RF)

Descrevem **o que** o sistema deve fazer. Cada requisito tem um ID estável — nunca reutilize um ID removido.

**Prioridade (MoSCoW):** Must (obrigatório) · Should (importante) · Could (desejável) · Won't (fora do escopo agora)
**Status:** Proposto · Aprovado · Em desenvolvimento · Concluído · Descartado

## Resumo

| ID | Nome | Módulo | Fase | Prioridade | Status |
| --- | --- | --- | --- | --- | --- |
| RF-001 | Representar o estado do cubo | cubo | 1 | Must | Concluído |
| RF-002 | Embaralhar o cubo no simulador | cubo | 1 | Must | Concluído |
| RF-003 | Mostrar o cubo e as 6 faces na tela | interface | 1 | Must | Concluído |
| RF-004 | Calcular a solução | solver | 1 | Must | Concluído |
| RF-005 | Animar a solução passo a passo | interface | 1 | Must | Concluído |
| RF-006 | Mascote com expressões | interface | 1 | Should | Concluído |
| RF-007 | Tela de resultado (movimentos e tempo) | interface | 1 | Must | Concluído |
| RF-008 | Ler as 6 faces pela câmera | visao | 2 | Must | Em desenvolvimento |
| RF-009 | Calibrar as cores | visao | 2 | Should | Concluído |
| RF-010 | Validar o estado lido | cubo | 2 | Must | Concluído |
| RF-011 | Corrigir manualmente uma cor lida | interface | 2 | Could | Concluído |
| RF-012 | Planejar as primitivas do robô | planejador | 3 | Must | Proposto |
| RF-013 | Simular o robô sem hardware | robo | 3 | Should | Proposto |
| RF-014 | Executar comandos recebidos pela serial | firmware | 4 | Must | Proposto |
| RF-015 | Homing da base giratória | firmware | 4 | Must | Proposto |
| RF-016 | Botão Iniciar | firmware | 4 | Must | Proposto |
| RF-017 | Fluxo autônomo completo | integração | 6 | Must | Proposto |
| RF-018 | Dancinha de comemoração | firmware | 6 | Should | Proposto |
| RF-019 | Mostrar rostinho e mensagens no OLED | firmware | 6 | Could | Proposto |
| RF-020 | Resolução guiada (a pessoa resolve junto) | interface | 1 | Should | Concluído |

---

## RF-001 — Representar o estado do cubo

- **Descrição:** O sistema deve guardar o estado do cubo como 54 adesivos (facelets) no formato `URFDLB` e aplicar os
  18 movimentos da notação padrão (`U U' U2 R ... B2`) e as rotações do cubo inteiro (`x y z`).
- **Regras de negócio relacionadas:** RN-001, RN-002
- **Critérios de aceite:**
  - [ ] Dado o cubo resolvido, quando aplico `R` 4 vezes, então volta ao resolvido.
  - [ ] Dado um embaralhamento, quando aplico a sequência inversa, então volta ao resolvido.

## RF-002 — Embaralhar o cubo no simulador

- **Descrição:** O simulador deve gerar um embaralhamento aleatório (padrão: 20 movimentos, sem repetir a mesma face
  em seguida) e mostrar a sequência usada.
- **Critérios de aceite:**
  - [ ] Dado o cubo resolvido, quando clico/aperto "Embaralhar", então o cubo muda e a sequência aparece na tela.

## RF-003 — Mostrar o cubo e as 6 faces na tela

- **Descrição:** A interface deve mostrar a planificação (cruz) com as 6 faces e uma vista 3D isométrica do cubo.
- **Critérios de aceite:**
  - [ ] As 54 cores mostradas correspondem ao estado interno.

## RF-004 — Calcular a solução

- **Descrição:** A partir de um estado válido, o sistema calcula uma sequência de movimentos que resolve o cubo.
- **Requisitos não funcionais relacionados:** RNF-001
- **Fluxos alternativos / exceções:** estado inválido → mensagem "Cubo inválido" com o motivo (RN-002), sem tentar resolver.
- **Critérios de aceite:**
  - [ ] Dado qualquer embaralhamento válido, quando resolvo, então aplicar a solução deixa o cubo resolvido.

## RF-005 — Animar a solução passo a passo

- **Descrição:** A interface anima cada movimento da solução, mostrando o movimento atual, o número do passo e o total.
- **Critérios de aceite:**
  - [ ] Ao terminar a animação, o cubo da tela está resolvido.

## RF-006 — Mascote com expressões

- **Descrição:** O robô tem um mascote (cabeça branca, visor preto e olhos ciano brilhando) que aparece em todas as
  telas, inclusive durante a coleta das imagens, e muda de expressão conforme o momento:
  - **aguardando:** olhos abertos piscando e olhando em volta (tela inicial, esperando o usuário);
  - **pensando:** olhos de lado com "?" (calculando a solução, juntando as cores lidas);
  - **correndo:** olhos concentrados e linhas de velocidade (animação da solução, embaralhando);
  - **difícil:** olhos "> <" e gota de suor (solução com mais de 18 movimentos);
  - **fácil:** olhos "^ ^" (solução com até 18 movimentos, face capturada com sucesso);
  - **erro:** olhos em espiral (câmera não abriu, cubo inválido);
  - **comemorando:** olhos de coração e pulinhos (cubo resolvido);
  - **sem resposta do usuário:** olhos fechados com "z z z" depois de 30 s sem tecla nem mouse.
- **Critérios de aceite:**
  - [x] As 8 expressões são desenhadas e animadas.
  - [x] Na leitura, o mascote fala qual face mostrar e comemora cada face capturada.
  - [x] Sem interação por 30 s, o mascote cochila; qualquer tecla ou mouse o acorda.

## RF-007 — Tela de resultado

- **Descrição:** Ao resolver, a tela mostra "OK — Resolvido!", o número de movimentos da solução, o número de primitivas
  do robô e o tempo total (leitura + cálculo + execução). Depois de alguns segundos volta ao rostinho comemorando.
- **Regras de negócio relacionadas:** RN-004

## RF-008 — Ler as 6 faces pela câmera

- **Descrição:** O sistema captura uma imagem de cada face, localiza a grade 3x3 e classifica as 9 cores de cada face.
- **Pré-condições:** câmera conectada; a face é encaixada na grade-guia da tela (ADR-0007).
- **Requisitos não funcionais relacionados:** RNF-003
- **Situação:** funciona com fotos sintéticas nos testes; falta medir com o cubo real e a webcam Tomate.

## RF-009 — Calibrar as cores

- **Descrição:** A cada leitura, o centro de cada face serve de referência para a sua cor, medido na mesma luz
  (ADR-0007). Não há arquivo de calibração.

## RF-010 — Validar o estado lido

- **Descrição:** Antes de resolver, o sistema verifica se o estado lido é um cubo possível.
- **Regras de negócio relacionadas:** RN-002

## RF-011 — Corrigir manualmente uma cor lida

- **Descrição:** Na tela, o usuário pode clicar num adesivo para trocar a cor lida errada.

## RF-012 — Planejar as primitivas do robô

- **Descrição:** Converter a solução (movimentos de face) em primitivas do robô (`GIRAR_CUBO`, `GIRAR_D`, `TOMBAR`)
  com o menor número de operações, controlando a orientação atual do cubo.
- **Regras de negócio relacionadas:** RN-003
- **Critérios de aceite:**
  - [ ] Aplicar as primitivas no simulador produz o mesmo estado que aplicar a solução.

## RF-013 — Simular o robô sem hardware

- **Descrição:** Um "robô falso" responde aos comandos do protocolo como o Arduino, com tempos estimados, para testar
  o fluxo completo sem hardware.

## RF-014 — Executar comandos recebidos pela serial

- **Descrição:** O firmware interpreta os comandos de [protocolo-serial.md](../api/protocolo-serial.md), executa e
  responde `OK` ou `ERR <motivo>`.

## RF-015 — Homing da base giratória

- **Descrição:** Ao ligar e ao receber `HOME`, a base gira até acionar a microchave e define a posição zero.
- **Regras de negócio relacionadas:** RN-005

## RF-016 — Botão Iniciar

- **Descrição:** Ao apertar o botão, o firmware envia `EVT BOTAO` ao PC, que inicia o fluxo.

## RF-017 — Fluxo autônomo completo

- **Descrição:** Rostinho → botão → leitura das 6 faces → validação → solução → execução → resultado → dancinha →
  rostinho, sem intervenção do usuário.

## RF-018 — Dancinha de comemoração

- **Descrição:** Sequência curta de movimentos do braço e da base (sobe/desce, vai e volta, gira) depois de resolver.
- **Regras de negócio relacionadas:** RN-006

## RF-019 — Mostrar rostinho e mensagens no OLED

- **Descrição:** Quando houver o display, o Arduino desenha o rostinho e mensagens curtas recebidas pelo comando `TELA`.

## RF-020 — Resolução guiada (a pessoa resolve junto)

- **Descrição:** Além da animação automática, a pessoa pode resolver o cubo na mão ao mesmo tempo que a tela, um
  movimento por vez. A tela diz como segurar o cubo (branco em cima, verde de frente), mostra o movimento em notação,
  a cor da face que gira, uma frase simples ("Gire a DIREITA para cima") e repete a animação 3D do movimento até a
  pessoa apertar Espaço.
- **Fluxo principal:**
  1. Na tela de conferência, a pessoa aperta `G`.
  2. O mascote pensa e diz se a solução é fácil ou difícil.
  3. A tela mostra a posição inicial; `Espaço` começa.
  4. Para cada movimento, a pessoa gira o cubo e aperta `Espaço`; `Backspace` volta um passo.
  5. No último movimento, vai para a tela de resultado (a sessão salva `"modo": "guiado"`).
- **Critérios de aceite:**
  - [x] Seguindo todos os passos, o cubo da tela termina resolvido.
  - [x] Voltar um passo desfaz o movimento.

---

<!-- Copie o bloco abaixo para cada novo requisito

## RF-000 — Nome

- **Descrição:** O sistema deve ...
- **Ator(es):**
- **Prioridade:**
- **Regras de negócio relacionadas:**
- **Requisitos não funcionais relacionados:**
- **Pré-condições:**
- **Fluxo principal:**
  1.
- **Fluxos alternativos / exceções:**
- **Critérios de aceite:**
  - [ ] Dado ..., quando ..., então ...
-->
