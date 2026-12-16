// Mapa de pinos do Arduino Uno. Fonte: hardware/ligacoes.md (mudou lá, mude aqui).
#pragma once

#include <Arduino.h>

// Entradas (INPUT_PULLUP: acionado = LOW)
const uint8_t PINO_BOTAO = 2;
const uint8_t PINO_MICROCHAVE = 4;

// Servos
const uint8_t PINO_SERVO_BRACO = 3;     // S1 giro do braço
const uint8_t PINO_SERVO_ELEVACAO = 5;  // S2 sobe/desce
const uint8_t PINO_SERVO_AVANCO = 6;    // S3 frente/trás
const uint8_t PINO_SERVO_PULSO = 7;     // S4 gira a pinça
const uint8_t PINO_SERVO_PINCA = 12;    // S5 abre/fecha

// Motor de passo 28BYJ-48 via ULN2003 (IN1..IN4)
const uint8_t PINO_STEPPER_IN1 = 8;
const uint8_t PINO_STEPPER_IN2 = 9;
const uint8_t PINO_STEPPER_IN3 = 10;
const uint8_t PINO_STEPPER_IN4 = 11;

const uint8_t PINO_LED = LED_BUILTIN;
