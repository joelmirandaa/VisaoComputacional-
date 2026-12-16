# Protocolo Serial PC ↔ Arduino

Este projeto não tem API HTTP: o contrato entre o PC e o firmware é este protocolo de texto pela USB serial. Ele
substitui o `openapi.yaml` do modelo. Escrito antes do código: mudou aqui, mude no PC e no firmware.

## Transporte

- Serial USB, **115200 baud**, 8N1.
- Uma mensagem por linha, ASCII, terminada em `\n`. Máximo de 32 caracteres por linha.
- O PC é o mestre: envia um comando e espera a resposta antes do próximo (exceto `PARAR`, que pode ser enviado a
  qualquer momento).
- Toda resposta começa com `OK` ou `ERR`. Eventos espontâneos do Arduino começam com `EVT`.
- Ao ligar, o Arduino envia `EVT PRONTO v<versao>`.

## Comandos

| Comando | Parâmetros | O que faz | Resposta |
| --- | --- | --- | --- |
| `PING` | — | Teste de comunicação | `OK PONG` |
| `HOME` | — | Gira a base até a microchave e zera (RF-015) | `OK` · `ERR HOME_FALHOU` |
| `BASE <graus>` | `-360..360`, múltiplo de 90 | Gira a base (relativo); positivo = horário visto de cima | `OK` · `ERR SEM_HOME` |
| `SERVO <id> <graus>` | id `1..5`, `0..180` | Move um servo (1 braço, 2 elevação, 3 avanço, 4 pulso, 5 pinça) | `OK` · `ERR PARAM` |
| `POSE <nome>` | `REPOUSO`, `FOTO`, `SEGURA_TOPO`, `PEGA_CUBO`, ... | Move vários servos para uma pose salva no firmware | `OK` · `ERR POSE` |
| `PRIM <nome> [arg]` | `GIRAR_CUBO ±90/180`, `GIRAR_D ±90/180`, `TOMBAR` | Executa uma primitiva completa (ADR-0005) | `OK` |
| `DANCA` | — | Executa a dancinha (RF-018) | `OK` · `ERR CUBO_PRESO` |
| `TELA <modo> [texto]` | `ROSTO`, `PISCA`, `MSG <texto>` | Desenha no OLED (RF-019) | `OK` · `ERR SEM_TELA` |
| `PARAR` | — | Para todos os motores na hora e solta o stepper | `OK` |
| `STATUS` | — | Estado atual | `OK HOME=1 BASE=90 S=90,60,30,0,120` |

## Eventos do Arduino

| Evento | Quando |
| --- | --- |
| `EVT PRONTO v0.1.0` | Ao ligar |
| `EVT BOTAO` | Botão Iniciar apertado (com debounce de 50 ms) |
| `EVT FIM_DE_CURSO` | Microchave acionada fora do homing (possível batida) |

## Erros

| Código | Significado |
| --- | --- |
| `ERR CMD` | Comando desconhecido |
| `ERR PARAM` | Parâmetro ausente ou fora da faixa |
| `ERR SEM_HOME` | Movimento da base antes do homing (RN-005) |
| `ERR HOME_FALHOU` | Microchave não acionada em 1,2 volta |
| `ERR OCUPADO` | Comando recebido durante um movimento |
| `ERR SEM_TELA` | Display não encontrado no I2C |

## Exemplo de sessão

```
<- EVT PRONTO v0.1.0
-> PING
<- OK PONG
-> HOME
<- OK
<- EVT BOTAO
-> POSE FOTO
<- OK
-> PRIM TOMBAR
<- OK
-> PRIM GIRAR_D 90
<- OK
-> DANCA
<- OK
```
