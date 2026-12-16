// Teste de bancada do motor de passo 28BYJ-48 + ULN2003 (base giratória).
// Objetivo: confirmar torque, precisão de 90°, folga e homing pela microchave antes de montar o robô.
// Roteiro e tabela de resultados: docs/qualidade/testes-de-bancada.md
//
// Gravar:  pio run -e teste_stepper -t upload
// Usar:    pio device monitor   (115200 baud, envie os comandos com Enter)

#include <AccelStepper.h>
#include <Arduino.h>

#include "pinos.h"

// 28BYJ-48 em meio passo: 64 meio-passos por volta do eixo interno x redução ~63,68:1 = ~4076.
// Muitos vendedores dizem 4096; o comando "c" permite calibrar o valor real.
long passosPorVolta = 4076;

const float VELOCIDADE_PADRAO = 600.0;  // passos/s (~9 RPM)
const float ACELERACAO_PADRAO = 400.0;  // passos/s²
const float VELOCIDADE_HOMING = 300.0;
const float VOLTAS_MAX_HOMING = 1.2;
const float VELOCIDADES_TORQUE[] = {300.0, 500.0, 700.0, 900.0, 1100.0};

// Em meio passo a ordem dos pinos para a AccelStepper é IN1, IN3, IN2, IN4.
AccelStepper motor(AccelStepper::HALF4WIRE, PINO_STEPPER_IN1, PINO_STEPPER_IN3, PINO_STEPPER_IN2, PINO_STEPPER_IN4);

bool segurarParado = false;  // true = bobinas ligadas quando parado (mais força, mais calor)
bool homingFeito = false;
String linha;

long grausParaPassos(float graus) {
  return lround(graus * passosPorVolta / 360.0);
}

float passosParaGraus(long passos) {
  return passos * 360.0 / passosPorVolta;
}

bool microchaveAcionada() {
  return digitalRead(PINO_MICROCHAVE) == LOW;
}

// "s" pelo serial interrompe qualquer movimento longo.
bool pedidoDeParada() {
  while (Serial.available() > 0) {
    char c = Serial.read();

    if (c == 's' || c == 'S') {
      return true;
    }
  }
  return false;
}

void desligarSeLivre() {
  if (!segurarParado) {
    motor.disableOutputs();
  }
}

// Move de forma bloqueante, mas aceitando "s" para parar. Retorna false se foi interrompido.
bool moverRelativo(long passos) {
  motor.enableOutputs();
  motor.move(passos);

  while (motor.distanceToGo() != 0) {
    motor.run();

    if (pedidoDeParada()) {
      motor.stop();
      motor.runToPosition();
      desligarSeLivre();
      Serial.println(F("! Interrompido."));
      return false;
    }
  }

  desligarSeLivre();
  return true;
}

void mostrarPosicao() {
  Serial.print(F("Posicao: "));
  Serial.print(motor.currentPosition());
  Serial.print(F(" passos = "));
  Serial.print(passosParaGraus(motor.currentPosition()), 1);
  Serial.print(F(" graus | homing: "));
  Serial.println(homingFeito ? F("sim") : F("nao"));
}

void girar(float graus) {
  unsigned long inicio = millis();

  Serial.print(F("Girando "));
  Serial.print(graus, 1);
  Serial.println(F(" graus..."));

  if (moverRelativo(grausParaPassos(graus))) {
    Serial.print(F("OK em "));
    Serial.print(millis() - inicio);
    Serial.println(F(" ms"));
  }
  mostrarPosicao();
}

void fazerHoming() {
  long limite = lround(passosPorVolta * VOLTAS_MAX_HOMING);

  Serial.println(F("Homing: girando ate a microchave (s = parar)..."));
  motor.enableOutputs();
  motor.setSpeed(VELOCIDADE_HOMING);

  long percorrido = 0;
  long anterior = motor.currentPosition();

  while (!microchaveAcionada()) {
    if (motor.runSpeed()) {
      percorrido += abs(motor.currentPosition() - anterior);
      anterior = motor.currentPosition();
    }

    if (percorrido > limite || pedidoDeParada()) {
      desligarSeLivre();
      homingFeito = false;
      Serial.println(F("ERR HOME_FALHOU (microchave nao acionada)"));
      return;
    }
  }

  motor.setCurrentPosition(0);
  desligarSeLivre();
  homingFeito = true;
  Serial.print(F("OK homing em "));
  Serial.print(passosParaGraus(percorrido), 1);
  Serial.println(F(" graus. Posicao zerada."));
}

// Faz n giros de +90° e volta ao zero: marque a base com fita e veja se ela volta ao mesmo ponto.
void testeRepeticao(int vezes) {
  long zero = motor.currentPosition();

  Serial.print(F("Repeticao: "));
  Serial.print(vezes);
  Serial.println(F(" x 90 graus no mesmo sentido (s = parar)"));

  for (int i = 1; i <= vezes; i++) {
    if (!moverRelativo(grausParaPassos(90))) {
      return;
    }
    Serial.print(F("  giro "));
    Serial.println(i);
    delay(300);
  }

  long resto = (motor.currentPosition() - zero) % passosPorVolta;

  if (resto != 0) {
    moverRelativo(-resto);
  }
  Serial.println(F("OK. Confira se a marca voltou ao ponto inicial."));
  mostrarPosicao();
}

// Folga: vai +90, volta -90 várias vezes. A diferença visual entre ida e volta é a folga das engrenagens.
void testeFolga() {
  Serial.println(F("Folga: 5 x (+90, -90). Observe o quanto a marca 'atrasa' na troca de sentido."));

  for (int i = 1; i <= 5; i++) {
    if (!moverRelativo(grausParaPassos(90)) || !moverRelativo(grausParaPassos(-90))) {
      return;
    }
    delay(400);
  }
  Serial.println(F("OK."));
  mostrarPosicao();
}

// Torque: gira +90/-90 em velocidades crescentes. Anote a primeira velocidade em que a camada trava ou o motor
// "pula" (zumbido sem girar).
void testeTorque() {
  Serial.println(F("Torque: segure as 2 camadas de cima do cubo; o motor gira a de baixo."));

  for (float velocidade : VELOCIDADES_TORQUE) {
    Serial.print(F("  velocidade "));
    Serial.print(velocidade, 0);
    Serial.print(F(" passos/s (~"));
    Serial.print(velocidade * 60.0 / passosPorVolta, 1);
    Serial.println(F(" RPM)"));

    motor.setMaxSpeed(velocidade);

    if (!moverRelativo(grausParaPassos(90)) || !moverRelativo(grausParaPassos(-90))) {
      break;
    }
    delay(800);
  }

  motor.setMaxSpeed(VELOCIDADE_PADRAO);
  Serial.println(F("OK. Velocidade voltou ao padrao."));
}

void mostrarAjuda() {
  Serial.println(F("--- Teste do motor de passo (28BYJ-48) ---"));
  Serial.println(F("g <graus>   gira relativo (ex.: g 90, g -90, g 180)"));
  Serial.println(F("v <passos/s> velocidade maxima   a <passos/s2> aceleracao"));
  Serial.println(F("h           homing pela microchave"));
  Serial.println(F("r <n>       repeticao: n giros de 90 graus e volta ao zero"));
  Serial.println(F("f           teste de folga (ida e volta)"));
  Serial.println(F("t           teste de torque (velocidades crescentes)"));
  Serial.println(F("c <passos>  calibra passos por volta (padrao 4076)"));
  Serial.println(F("z           zera a posicao atual"));
  Serial.println(F("e           liga/desliga segurar parado (bobinas ligadas)"));
  Serial.println(F("m           le a microchave       p  mostra posicao"));
  Serial.println(F("s           para (durante qualquer movimento)"));
  Serial.println(F("?           esta ajuda"));
}

void executar(String comando) {
  comando.trim();

  if (comando.length() == 0) {
    return;
  }

  char letra = tolower(comando.charAt(0));
  String argumento = comando.substring(1);
  argumento.trim();

  switch (letra) {
    case 'g':
      girar(argumento.toFloat());
      break;
    case 'v':
      motor.setMaxSpeed(argumento.toFloat());
      Serial.print(F("Velocidade maxima: "));
      Serial.println(argumento.toFloat(), 0);
      break;
    case 'a':
      motor.setAcceleration(argumento.toFloat());
      Serial.print(F("Aceleracao: "));
      Serial.println(argumento.toFloat(), 0);
      break;
    case 'h':
      fazerHoming();
      break;
    case 'r':
      testeRepeticao(argumento.length() > 0 ? argumento.toInt() : 8);
      break;
    case 'f':
      testeFolga();
      break;
    case 't':
      testeTorque();
      break;
    case 'c':
      if (argumento.toInt() > 0) {
        passosPorVolta = argumento.toInt();
      }
      Serial.print(F("Passos por volta: "));
      Serial.println(passosPorVolta);
      break;
    case 'z':
      motor.setCurrentPosition(0);
      mostrarPosicao();
      break;
    case 'e':
      segurarParado = !segurarParado;
      segurarParado ? motor.enableOutputs() : motor.disableOutputs();
      Serial.println(segurarParado ? F("Segurar parado: LIGADO") : F("Segurar parado: DESLIGADO"));
      break;
    case 'm':
      Serial.println(microchaveAcionada() ? F("Microchave: ACIONADA") : F("Microchave: livre"));
      break;
    case 'p':
      mostrarPosicao();
      break;
    case 's':
      motor.disableOutputs();
      Serial.println(F("Parado."));
      break;
    default:
      mostrarAjuda();
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PINO_MICROCHAVE, INPUT_PULLUP);

  motor.setMaxSpeed(VELOCIDADE_PADRAO);
  motor.setAcceleration(ACELERACAO_PADRAO);
  motor.disableOutputs();

  mostrarAjuda();
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();

    if (c == '\n' || c == '\r') {
      executar(linha);
      linha = "";
    } else if (linha.length() < 32) {
      linha += c;
    }
  }
}
