# ADR-0005: Resolver com base giratória + pinça que segura e tomba o cubo

- **Status:** Proposto
- **Data:** 2026-12-15
- **Decisores:** dono do projeto

## Contexto
Um cubo 3x3 tem 6 faces que podem girar (U, D, F, B, L, R). Com só um motor girando camadas, o robô precisa mudar a
orientação do cubo para que a face a girar fique embaixo.

## Decisão
O robô tem dois subsistemas:

- **Base giratória** (28BYJ-48): gira o que estiver apoiado nela. Gira a camada de baixo (D) quando a pinça segura as
  camadas de cima, ou o cubo inteiro quando a pinça está aberta.
- **Braço com pinça** (servos): S1 giro do braço, S2 elevação, S3 avanço, S4 pulso (gira a pinça em torno do eixo
  horizontal) e S5 abre/fecha.
- Com os 4 servos disponíveis, o S1 fica de fora no primeiro protótipo: a base já gira o cubo e o S1 só é
  necessário para afastar o braço e para a dancinha.

Operações primitivas do robô:

| Primitiva | Como | Efeito no cubo |
| --- | --- | --- |
| `GIRAR_CUBO ±90/180` | pinça aberta, base gira | muda qual face fica de frente (`y`, `y'`, `y2`) |
| `GIRAR_D ±90/180` | pinça segura as 2 camadas de cima, base gira | gira a face de baixo (`D`, `D'`, `D2`) |
| `TOMBAR` | pinça pega o cubo pelas laterais, levanta, pulso gira 90°, apoia | a face da frente vai para baixo (equivale a `x'`) |

Qualquer movimento da solução vira: tombar/girar o cubo até a face certa ficar embaixo e então `GIRAR_D`. O planejador
(fase 3) escolhe a sequência com menos operações.

## Consequências
- **Positivas:** usa só um motor de passo; o braço também serve para a leitura das faces e para a dancinha.
- **Negativas / custos:** cada movimento da solução custa em média 2–3 primitivas; 20 movimentos viram ~50 primitivas
  (alguns minutos). Exige pinça precisa e cubo bem alinhado.
- **Neutras:** a mesma sequência de reorientação serve para fotografar as 6 faces.

## Alternativas consideradas
- 6 motores, um por face: mais rápido, mas exige 6 motores e mexer no núcleo do cubo.
- 2 braços com pinças (estilo robôs de 4 pinças): mais rápido, mas exige muitos servos a mais.
