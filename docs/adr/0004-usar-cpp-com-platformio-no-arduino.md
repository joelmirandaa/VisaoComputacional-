# ADR-0004: Usar C++ com framework Arduino e PlatformIO no firmware

- **Status:** Proposto
- **Data:** 2026-12-15
- **Decisores:** dono do projeto

## Contexto
O Arduino Uno controla um motor de passo 28BYJ-48 (via ULN2003), até 5 servos, um botão, uma microchave e, opcionalmente,
um display OLED. O código precisa ser versionado, testável e gravado sem depender de configuração manual da IDE.

## Decisão
- C++ com framework Arduino, compilado com **PlatformIO** (`firmware/platformio.ini` fixa placa e versões das libs).
- Bibliotecas: `Servo` (servos), `AccelStepper` (base com aceleração suave), `U8g2` em modo página (OLED, cabe nos 2 KB
  de RAM).
- Firmware sem bloqueio (`loop()` sem `delay()` longo), com máquina de estados e leitor de comandos por linha.
- A lógica pura (parser de comandos, conversão de ângulos em passos) fica separada do hardware para rodar em `pio test -e native`.

## Consequências
- **Positivas:** build reprodutível; dependências versionadas; testes da lógica no PC.
- **Negativas / custos:** precisa instalar o PlatformIO.
- **Neutras:** o código continua compatível com a Arduino IDE se necessário.

## Alternativas consideradas
- Arduino IDE: mais simples, mas dependências e placa não ficam versionadas.
- MicroPython: não roda no Uno.
