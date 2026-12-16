# ADR-0002: Dividir o processamento entre PC (cérebro) e Arduino (músculos)

- **Status:** Proposto
- **Data:** 2026-12-15
- **Decisores:** dono do projeto

## Contexto
O robô precisa ler imagens de uma webcam USB, classificar cores, calcular a solução do cubo e controlar 1 motor de passo
e até 5 servos. O Arduino Uno tem 2 KB de RAM e 32 KB de flash, não lê webcam USB e não tem memória para as tabelas do
algoritmo de solução (dezenas de MB).

## Decisão
- O **PC** roda uma aplicação Python que faz visão, solução, planejamento dos movimentos e interface (tela).
- O **Arduino Uno** é um escravo que executa comandos simples recebidos pela USB serial (girar a base, mover servos,
  ler botão e microchave) e responde `OK`/`ERR`. O protocolo está em [protocolo-serial.md](../api/protocolo-serial.md).
- "Autônomo" quer dizer: depois de colocar o cubo e apertar o botão, nada mais é feito à mão. O PC fica ligado ao robô.

## Consequências
- **Positivas:** cada parte usa a linguagem certa; o PC pode ser testado sem hardware (simulador do robô); o firmware
  fica pequeno e fácil de testar.
- **Negativas / custos:** o robô depende de um computador; é preciso manter um protocolo entre os dois lados.
- **Neutras:** no futuro o PC pode ser trocado por um Raspberry Pi sem mudar o firmware.

## Alternativas consideradas
- Tudo no Arduino: impossível (sem webcam USB, sem memória para o solver).
- Raspberry Pi controlando os motores direto: possível, mas não está no material atual.
- ESP32-CAM: câmera fraca para cores e memória ainda limitada para o solver.
