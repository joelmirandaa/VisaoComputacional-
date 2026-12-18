# Guia de Design e Padrão Visual do Projeto

> Referência visual da tela do robô (janela pygame no PC e, depois, OLED 128x64). O agente de design
> ([docs/agentes/design.md](../agentes/design.md)) segue este documento. Itens marcados "a definir" serão fechados na fase 1.

## 1. Identificação do projeto

- Nome do projeto: VisãoCubo
- Descrição: robô que lê um cubo mágico 3x3 com webcam, calcula a solução e a executa com base giratória e pinça.
- Objetivo principal: resolver o cubo sozinho e mostrar o processo de forma clara e simpática.
- Público-alvo: o próprio criador, colegas, professores e visitantes de demonstrações.
- Localização ou região de atuação: Brasil (interface em português).
- Tipo de aplicação: (x) Outro — aplicação desktop + robô
- Tecnologias utilizadas: Python, pygame, OpenCV; C++ no Arduino.
- Frameworks e bibliotecas: pygame (tela do PC), U8g2 (OLED).
- Responsável pelo projeto: dono do repositório.

## 2. Identidade visual

- Nome da marca: VisãoCubo
- Slogan: a definir (sugestão: "Eu vejo, eu penso, eu resolvo!")
- Descrição da identidade: um robô simpático, com rosto; tecnologia que diverte.
- Personalidade visual: (x) Tecnológica (x) Acolhedora (x) Minimalista
- Logo oficial: [`docs/assets/logo/`](../assets/logo/) — a criar (cubo com dois olhos).
- Elementos visuais que devem ser preservados: o mascote (cabeça branca, visor preto e olhos ciano brilhando, sem
  boca) e as 6 cores do cubo.
- Elementos que devem ser evitados: excesso de texto na tela; cores de interface que se confundam com as cores do cubo.

## 3. Paleta de cores

| Aplicação | Nome da cor | Código HEX |
|---|---|---|
| Cor principal (rosto, destaques) | Ciano | `#22D3EE` |
| Cor secundária | Violeta | `#A78BFA` |
| Cor de destaque (presilhas, hover, movimento atual) | Âmbar | `#F7BA1E` |
| Cor de fundo | Grafite | `#282C33` |
| Áreas internas (barras, células vazias) | Azul-noite | `#092844` |
| Moldura dos painéis / borda clara | Grafite escuro / Cinza-aço | `#16191E` / `#4A515C` |
| Tela dos painéis (degradê topo → base) / contorno | Azul | `#125284` → `#082642` / `#409CD6` |
| Botão normal (degradê) / borda / texto | Azul | `#349CE2` → `#12589C` / `#84D0FF` / `#CDF0FF` |
| Botão hover (degradê) / texto | Amarelo | `#FFD24A` → `#E2920C` / `#3A2600` |
| Texto principal | Quase branco | `#F1F5F9` |
| Texto secundário | Cinza | `#94A3B8` |
| Bordas e contorno dos adesivos | Preto | `#000000` |
| Sucesso | Verde | `#22C55E` |
| Alerta | Âmbar | `#F59E0B` |
| Erro | Vermelho | `#EF4444` |
| Informação | Azul | `#3B82F6` |

**Cores do cubo (esquema ocidental, U branco / F verde, com a face L preta no lugar da laranja):**

| Face | Cor | HEX na tela |
|---|---|---|
| U | Branco | `#FFFFFF` |
| R | Vermelho | `#C41E3A` |
| F | Verde | `#009E60` |
| D | Amarelo | `#FFD500` |
| L | Preto | `#323232` |
| B | Azul | `#0051BA` |

Regras adicionais:
- Contraste mínimo: 4.5:1 para texto sobre o fundo.
- Utilização de gradientes: sim, só verticais e discretos, nos painéis e botões (estilo "painel de nave").
- Modo escuro: (x) Sim — a interface é sempre escura para as cores do cubo se destacarem.
- O cubo real pode ter outro esquema de cores: a tela mostra as cores calibradas (RF-009).
- A face L usa adesivos pretos porque o laranja se confundia com o vermelho na câmera. Na tela o preto vira cinza
  escuro (`#323232`) para não sumir nas bordas pretas dos adesivos.

## 4. Tipografia

- Fonte principal: a definir — sugestão: fonte livre arredondada (ex.: Nunito) embarcada em `docs/assets/fontes/`.
- Fonte para números (tempo, contador): monoespaçada (ex.: JetBrains Mono).
- Tamanhos (janela 1024x640): título 40 px, texto 22 px, auxiliar 16 px.
- Fontes locais (sem internet).
- OLED: fontes da U8g2 (`u8g2_font_6x10_tf` para texto, maior para "OK").

## 5. Estilo dos componentes

O visual segue um estilo "painel de nave": molduras escuras com cantos cortados em diagonal, telas azuis com linhas
horizontais e reflexo, e presilhas amarelas. Tudo é desenhado em `pc/src/visaocubo/interface/estilo.py`.

**Botões:** cantos chanfrados (10 px), degradê vertical, borda clara e uma base escura que dá volume. Texto em
maiúsculas, com a tecla de atalho pequena antes (`ENTER  RESOLVER`). Todo botão é clicável e também funciona pela
tecla. Quatro estados:
- **normal:** azul;
- **hover** (mouse por cima): amarelo com texto escuro;
- **pressionado** (clique ou tecla apertada): azul escuro, afundado 2 px;
- **desativado** (ação indisponível no momento): cinza, não clicável.

Ações principais da tela ganham botões grandes (menu inicial, Resolver/Guiado, Feito/Próximo, Continuar); as demais
ficam como botões pequenos na barra do rodapé. Dicas que não são botão (ex.: "Mouse: girar") aparecem como texto.

**Painéis:** moldura `#16191E` com borda `#4A515C` e cantos chanfrados (16 px), tela azul interna com linhas a cada
4 px, reflexo diagonal no alto, presilhas amarelas nas laterais e, quando tem título, uma aba no alto centralizada
(`MENU`, `INSTRUÇÕES`, `PLANIFICAÇÃO`...).

**Abertura de tela:** toda troca de tela abre como um monitor ligando (0,38 s): uma linha ciano cresce do centro na
horizontal e depois a tela se abre na vertical, com cantoneiras amarelas nas bordas.

**Adesivos do cubo:** quadrado com borda preta de 2 px e cantos levemente arredondados.

**Ícones:** não há biblioteca; desenhos simples feitos no próprio pygame.

**Outros:** barra de progresso da solução (passo atual / total); "chip" com o movimento atual (`R'`) grande no centro.

## 6. Estrutura de navegação

Não há menus. A aplicação é uma sequência de telas guiadas pela máquina de estados
([arquitetura](../arquitetura/README.md)); teclado e o botão físico avançam.

## 7. Estrutura das páginas (telas)

**Mascote** — cabeça branca arredondada (`#F1F5F9`, sombra `#CBD5E1`) com corpinho embaixo, visor preto
(`#05070C`) e olhos ciano (`#22D3EE`) com brilho desfocado; corações em rosa (`#F472B6`). Não tem boca: a expressão
fica toda nos olhos. Expressões (RF-006): aguardando (olhos em pílula, piscando), pensando (traços + "?"), correndo
(olhos concentrados + linhas de velocidade), difícil ("> <" + gota), fácil ("^ ^"), erro (espirais), comemorando
(corações + bochechas) e sem resposta (olhos fechados + "z z z"). Desenho em `pc/src/visaocubo/interface/rosto.py`.

**Tela: Rosto** — mascote grande no centro piscando a cada 3–5 s; texto "Embaralhe o cubo e aperte Espaço". Depois de
30 s sem interação, ele cochila e pergunta "Ei, ainda está aí?".

**Tela: Leitura** — imagem da câmera espelhada com a grade 3x3 sobreposta à esquerda; instruções, miniaturas das faces
lidas e o mascote falando à direita ("Mostre o centro verde para mim!", "Boa! Peguei a face verde.").

**Tela: Pensando** — mascote grande pensando; depois diz se a solução é fácil ou difícil, com o número de movimentos.

**Tela: Resolução guiada** — cubo 3D repetindo o movimento atual à esquerda; à direita passo e progresso, quadradinho
com a cor da face, notação grande, frase do movimento e o mascote dizendo "Fez? Aperte Espaço.".

**Tela: Cubo / solução** — vista isométrica 3D à esquerda, planificação em cruz à direita, faixa inferior com a
sequência da solução (movimento atual destacado), barra de progresso, contador e cronômetro.

**Tela: Resultado** — "OK — Resolvido!" em verde, movimentos, primitivas e tempo total (`mm:ss`), depois o mascote
comemorando (olhos de coração, pulando).

**Tela: Erro** — mascote com olhos em espiral, mensagem curta do motivo (ex.: "Achei 10 adesivos brancos") e o que
fazer.

## 8. Layout e organização

- Janela 1024x640 (configurável no `.env`), grade de 12 colunas, espaçamento base 8 px, margens 24 px.

## 9. Responsividade

Não se aplica (janela de tamanho fixo; modo tela cheia opcional escala proporcionalmente).

## 10. Acessibilidade

- Cada adesivo pode mostrar a letra da face (`U R F D L B`) por cima da cor (tecla `L`), para daltônicos.
- Todas as ações têm atalho de teclado.

## 11. Animações e interações

- Giro de camada animado em 250 ms (ajustável), com suavização *ease-in-out*.
- Piscada: olhos fecham em 120 ms e abrem em 120 ms.
- 60 FPS (RNF-007).

## 12. Imagens e recursos visuais

Tudo desenhado por código (vetorial). Prints das telas vão para `docs/assets/mockups/`.

## 13. Privacidade e exibição de dados

A câmera só aponta para o cubo; nenhuma imagem é salva, exceto fotos de teste colocadas manualmente em
`pc/tests/fixtures/`.

## 14. Tom de voz e textos

- Personalidade: o robô fala em primeira pessoa, curto e animado ("Pronto! Resolvi em 21 movimentos.").
- Linguagem informal, português do Brasil, sem gírias difíceis.
- Exemplos: "Aperte o botão para começar" · "Lendo face 2 de 6" · "Hmm, algo está errado com as cores" ·
  "OK — Resolvido!".

## 15. Rodapé

Não se aplica.

## 16. Referências visuais

- Rostos de robôs simpáticos (olhos ovais grandes, sem boca detalhada).
- Simuladores de cubo com planificação em cruz e vista 3D isométrica.
