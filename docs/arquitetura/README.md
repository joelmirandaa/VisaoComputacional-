# Arquitetura

Diagramas no modelo [C4](https://c4model.com/), escritos como código (Mermaid) para serem versionados.

## Nível 1 — Contexto

```mermaid
flowchart LR
  usuario([Usuário]) -->|embaralha, coloca o cubo e aperta o botão| robo[Robô VisãoCubo]
  robo -->|mostra rostinho, cubo e resultado| usuario
  robo -->|gira e tomba| cubo[(Cubo mágico 3x3)]
  camera[[Webcam]] -->|imagens das faces| robo
```

## Nível 2 — Containers

```mermaid
flowchart LR
  camera[[Webcam USB]] -->|frames| app
  subgraph PC
    app[Aplicação Python<br/>visão · solver · planejador · interface]
  end
  app <-->|USB serial 115200<br/>protocolo de texto| fw[Firmware Arduino Uno<br/>C++]
  fw --> base[Base giratória<br/>28BYJ-48 + ULN2003]
  fw --> braco[Braço e pinça<br/>5 servos]
  botao[Botão / microchave] --> fw
  fw -.-> oled[OLED I2C<br/>opcional]
```

## Nível 3 — Componentes da aplicação Python (`pc/src/visaocubo/`)

```mermaid
flowchart TB
  main[__main__<br/>orquestrador / máquina de estados] --> interface
  main --> visao
  main --> solver
  main --> planejador
  main --> robo
  visao[visao<br/>captura, grade 3x3, cores] --> cubo
  solver[solver<br/>kociemba] --> cubo
  planejador[planejador<br/>solução → primitivas] --> cubo
  robo[robo<br/>serial real ou simulado] --> planejador
  interface[interface<br/>pygame: rosto, cubo, resultado] --> cubo
  cubo[cubo<br/>estado, movimentos, validação]
```

| Módulo | Responsabilidade | Depende de |
| --- | --- | --- |
| `cubo` | Modelo do estado (54 facelets), movimentos, rotações, validação (RN-001, RN-002) | — |
| `solver` | Chama o `kociemba` e devolve a lista de movimentos | `cubo` |
| `visao` | Câmera, localização da grade, classificação das cores, calibração | `cubo`, OpenCV |
| `planejador` | Converte movimentos em primitivas do robô (RN-003) | `cubo` |
| `robo` | Implementa o protocolo serial; versão simulada para testes (RF-013) | `pyserial` |
| `interface` | Telas (mascote, leitura, cubo, pensando, solução, guiada, resultado) | `cubo`, pygame |

Regra: `cubo` não depende de nenhum outro módulo e não tem I/O, para ser 100% testável.

## Fluxo principal (máquina de estados)

```mermaid
stateDiagram-v2
  [*] --> Rosto
  Rosto --> Lendo: botão
  Lendo --> Validando: 6 faces lidas
  Validando --> Lendo: inválido (nova leitura)
  Validando --> Resolvendo: válido
  Validando --> Guiada: válido, modo guiado (a pessoa gira o cubo junto)
  Guiada --> Resultado: último movimento feito
  Resolvendo --> Executando: solução + primitivas
  Executando --> Resultado: cubo resolvido
  Executando --> Erro: ERR do Arduino
  Resultado --> Danca
  Danca --> Rosto
  Erro --> Rosto: PARAR + aviso
```

## Firmware (`firmware/`)

- `main.cpp`: `setup()` faz homing e envia `EVT PRONTO`; `loop()` lê a serial, atualiza o stepper (`AccelStepper.run()`)
  e verifica o botão, sem bloquear.
- `comandos.*`: parser de linhas → estrutura de comando (lógica pura, testável no PC).
- `pinos.h`: mapa de pinos, igual a [hardware/ligacoes.md](../../hardware/ligacoes.md).

## Decisões

As decisões que moldam esta arquitetura estão em [../adr/](../adr/).
