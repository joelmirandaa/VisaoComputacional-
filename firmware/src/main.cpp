// Firmware do VisãoCubo — fase 0: responde PING e avisa quando o botão é apertado.
// Protocolo completo: docs/api/protocolo-serial.md

#include <Arduino.h>

#include "pinos.h"

const char VERSAO[] = "0.1.0";
const unsigned long DEBOUNCE_MS = 50;

String linhaRecebida;
bool botaoAnterior = HIGH;
unsigned long ultimaMudancaBotao = 0;

void tratarComando(const String &comando) {
  if (comando == "PING") {
    Serial.println("OK PONG");
  } else {
    Serial.println("ERR CMD");
  }
}

void lerSerial() {
  while (Serial.available() > 0) {
    char c = Serial.read();

    if (c == '\n') {
      linhaRecebida.trim();
      tratarComando(linhaRecebida);
      linhaRecebida = "";
    } else if (linhaRecebida.length() < 32) {
      linhaRecebida += c;
    }
  }
}

void verificarBotao() {
  bool leitura = digitalRead(PINO_BOTAO);

  if (leitura != botaoAnterior && millis() - ultimaMudancaBotao > DEBOUNCE_MS) {
    ultimaMudancaBotao = millis();
    botaoAnterior = leitura;

    if (leitura == LOW) {
      Serial.println("EVT BOTAO");
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PINO_BOTAO, INPUT_PULLUP);
  pinMode(PINO_MICROCHAVE, INPUT_PULLUP);
  pinMode(PINO_LED, OUTPUT);

  Serial.print("EVT PRONTO v");
  Serial.println(VERSAO);
}

void loop() {
  lerSerial();
  verificarBotao();
}
