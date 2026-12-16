# Roteiro por Fases

Ordem pensada para avançar com o material que já temos (4 servos MG90S, fonte 5 V, display a investigar).
Decisão de 2026-12-16: primeiro o programa (fases 1 a 3); braço e mecânica depois.

| Fase | Entrega | Precisa de hardware? | Requisitos | Versão |
| --- | --- | --- | --- | --- |
| 0 | Estrutura do projeto, documentação, decisões | Não | — | 0.1.0 |
| 1 | **Simulador visual** ✅: modelo do cubo, embaralhar, planificação + vista 3D, resolver, animar, rostinho, tela de resultado | Não | RF-001 a RF-007 | 0.2.0 |
| 2 | **Visão computacional** (falta testar com o cubo real): leitura das 6 faces segurando o cubo na mão, validação, correção manual | Webcam | RF-008 a RF-011 | 0.3.0 |
| 3 | **Planejador + robô simulado**: solução → primitivas, contagem e tempo estimado, fluxo completo sem hardware | Não | RF-012, RF-013 | 0.4.0 |
| 4 | **Firmware**: protocolo serial, homing, base giratória, botão, servos, testes de bancada (o teste do motor de passo vem antes de tudo) | Arduino + material atual | RF-014 a RF-016 | 0.5.0 |
| 5 | **Mecânica**: base, braço (4 servos, sem S1) e pinça montados; poses calibradas; primitivas reais | Estrutura MDF/3D | RF-012 no real | 0.6.0 |
| 6 | **Integração**: fluxo autônomo, dancinha, OLED | Tudo | RF-017 a RF-019 | 1.0.0 |

## Agora: testar a leitura com o cubo real

1. Ligar a webcam Tomate e ajustar `CAMERA_INDICE` no `.env` se for preciso.
2. Ler 10 cubos embaralhados com luz constante e anotar quantos adesivos precisaram de correção (meta: RNF-003).
3. Depois: fase 3 (planejador + robô simulado).

## Mais tarde: teste de viabilidade do motor de passo

Antes de investir no resto, confirmar que o 28BYJ-48 dá conta do maior risco do projeto
([lista de materiais](../hardware/lista-de-materiais.md), seção 4):

1. Ligar 28BYJ-48 + ULN2003 no Arduino (pinos 8–11) com a fonte 5 V e GND comum.
2. Girar a base 90°, 180° e 360° em meio passo; medir o erro de posição e a folga.
3. Fixar o cubo (segurando as camadas de cima com a mão ou um suporte) e ver se o motor gira a camada de baixo
   sem travar ou perder passos.
4. Testar a microchave como *homing*.
5. Registrar os resultados em [testes-de-bancada.md](qualidade/testes-de-bancada.md) (TB-001). Programa:
   `firmware/src/bancada/teste_stepper.cpp`. Se o torque não bastar: plano B (NEMA 17 +
   A4988) num novo ADR.

## Compras recomendadas

Ver [hardware/lista-de-materiais.md](../hardware/lista-de-materiais.md), seção 2.
