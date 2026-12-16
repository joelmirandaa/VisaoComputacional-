# VisãoCubo — Robô que resolve o cubo mágico

> Protótipo autônomo que lê as 6 faces de um cubo mágico 3x3 com uma webcam, calcula a solução e a executa com uma
> base giratória e uma pinça robótica, mostrando tudo em uma telinha com um rostinho animado.

## Sobre

O usuário embaralha o cubo, coloca na base e aperta o botão. O robô:

1. Mostra um rostinho feliz piscando ao ligar.
2. Fotografa as 6 faces (a pinça vira o cubo, a base gira) e identifica as cores com visão computacional.
3. Mostra o estado do cubo lido na tela e calcula a solução (algoritmo de duas fases de Kociemba, ~20 movimentos).
4. Executa a solução: a pinça segura as camadas de cima e a base gira a camada de baixo; para mexer outras faces a pinça
   tomba o cubo.
5. Mostra "OK, resolvido!", o número de movimentos e o tempo, faz uma dancinha de comemoração e volta ao rostinho.

O processamento pesado (visão, solução, interface) roda em um **computador** (Python). O **Arduino Uno** (C++) só
controla motores, sensores e botão, recebendo comandos pela USB.

**Principais funcionalidades**

- Simulador visual do cubo: embaralhar, mostrar as faces, resolver e animar a solução (fase 1).
- Leitura das 6 faces pela webcam e classificação das cores (fase 2).
- Planejamento dos movimentos do robô a partir da solução (fase 3).
- Firmware do Arduino com protocolo serial, homing e controle de motores (fase 4).
- Tela com rostinho, estado do cubo, resultado e dancinha de comemoração (fases 1 e 6).

Roteiro completo por fases: [docs/roadmap.md](docs/roadmap.md).

## Stack

| Camada | Tecnologia |
| --- | --- |
| Aplicação no PC | Python 3.11+ |
| Visão computacional | OpenCV |
| Solução do cubo | `kociemba` (algoritmo de duas fases) |
| Interface / simulador | pygame |
| Comunicação | Serial USB (`pyserial`), protocolo de texto próprio |
| Firmware | C++ (framework Arduino) com PlatformIO |
| Bibliotecas do firmware | `Servo`, `AccelStepper`, `U8g2` (tela OLED, opcional) |
| Testes | pytest (PC) · Unity via `pio test` (firmware) |
| Lint / formatação | Ruff (Python) · clang-format (C++) |

Os porquês de cada escolha estão nos [ADRs](docs/adr/).

## Pré-requisitos

- Git
- Python `>= 3.11` (recomendado 3.12, que tem pacotes prontos de todas as dependências)
- PlatformIO Core (`pipx install platformio`) ou a extensão PlatformIO do VS Code
- Webcam USB (Tomate MT-1081) e Arduino Uno R3 ligado via USB (só a partir das fases 2 e 4)

## Instalação

```bash
git clone https://github.com/joelmirandaa/VisaoComputacional-.git visaocubo
cd visaocubo
cp .env.example .env            # ajuste porta serial e índice da câmera
cd pc
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Rodando localmente

```bash
# Aplicação do PC (simulador / interface), dentro de pc/ com o venv ativo
python -m visaocubo

# Firmware: compilar e gravar no Arduino Uno, dentro de firmware/
pio run --target upload
pio device monitor              # monitor serial a 115200 baud
```

## Testes

```bash
# dentro de pc/
pytest                          # testes do PC
ruff check . && ruff format --check .

# dentro de firmware/
pio test -e native              # testes de lógica do firmware no PC
```

## Deploy

Não há servidor. "Deploy" é gravar o firmware no Arduino (`pio run --target upload`) e rodar a aplicação no PC.

## Estrutura de pastas

```
.
├── .claude/       # CLAUDE.md (aponta para o AGENTS.md)
├── .github/       # CONTRIBUTING.md: fluxo de trabalho e padrão de commits
├── docs/          # requisitos, ADRs, arquitetura, protocolo, design, roadmap, STYLEGUIDE, agentes/
├── firmware/      # C++ do Arduino Uno (PlatformIO)
├── hardware/      # lista de materiais, ligações elétricas, peças 3D/CAD
├── pc/            # aplicação Python: visão, solver, planejador, interface
├── AGENTS.md      # regras gerais para agentes de IA (precisa ficar na raiz)
├── CHANGELOG.md
├── LICENSE
└── README.md
```

Índice da documentação: [docs/README.md](docs/README.md).
