# Ligações Elétricas (Arduino Uno)

Plano de pinos do protótipo. A fonte da verdade no código é [`firmware/include/pinos.h`](../firmware/include/pinos.h):
mudou aqui, mude lá também.

## Mapa de pinos

| Pino | Componente | Modo | Observação |
| --- | --- | --- | --- |
| D0 / D1 | USB serial (PC) | — | Não usar |
| D2 | Botão "Iniciar" | `INPUT_PULLUP` | Outro terminal no GND; pressionado = `LOW` |
| D3 | Servo S1 — giro do braço | Servo | Reservado: sem servo por enquanto (só 4 servos) |
| D4 | Microchave da base (*homing*) | `INPUT_PULLUP` | Contato NA no GND; acionada = `LOW` |
| D5 | Servo S2 — elevação (sobe/desce) | Servo | MG90S provisório; MG996R se faltar força |
| D6 | Servo S3 — avanço (frente/trás) | Servo | |
| D7 | Servo S4 — pulso (gira a pinça) | Servo | |
| D8 | ULN2003 IN1 | Saída | Base giratória |
| D9 | ULN2003 IN2 | Saída | |
| D10 | ULN2003 IN3 | Saída | |
| D11 | ULN2003 IN4 | Saída | |
| D12 | Servo S5 — pinça (abre/fecha) | Servo | O MG90S que já temos |
| D13 | LED da placa | Saída | Indica estado / erro |
| A0 | Livre | — | Reserva (ex.: motor DC via transistor) |
| A4 / A5 | Display SDA / SCL | I2C | Se o display for I2C; se for SPI, usar D11/D13 (rever pinos do stepper) |

A biblioteca `Servo` usa o Timer1, o que desliga o PWM dos pinos 9 e 10. Isso não atrapalha, porque o ULN2003 usa esses
pinos só como saídas digitais.

## Alimentação

```
Fonte 5 V (≥ 2 A) ┬── chave liga/desliga ──┬── V+ dos servos
                │                         ├── VCC do ULN2003 (motor de passo)
                │                         └── capacitor 1000 µF (perto dos servos)
                │
                └── GND ──────────────────┬── GND dos servos e do ULN2003
                                          └── GND do Arduino (GND COMUM obrigatório)

Arduino Uno ← USB do PC (lógica + comunicação serial)
```

- Nunca alimente servos ou o motor de passo pelo pino 5V do Arduino, exceto em testes rápidos com **um** motor sem carga.
- A bateria 9 V só serve para ligar o Arduino sozinho; ela não aguenta a corrente dos motores.
