# VisãoCubo - Robô que resolve o cubo mágico

> Protótipo autônomo que lê as 6 faces de um cubo mágico 3x3 com uma webcam, calcula a solução e a executa com uma
> base giratória e uma pinça robótica, mostrando tudo em uma telinha.

## Sobre
O usuário embaralha o cubo, coloca na base e aperta o botão. O robô:

1. Mostra um rostinho piscando ao ligar.
2. Fotografa as 6 faces (a pinça vira o cubo, a base gira) e identifica as cores com visão computacional.
3. Mostra o estado do cubo lido na tela e calcula a solução (algoritmo de duas fases de Kociemba, ~20 movimentos).
4. Executa a solução: a pinça segura as camadas de cima e a base gira a camada de baixo; para mexer outras faces a pinça
   tomba o cubo.
5. Mostra "resolvido!", o número de movimentos e o tempo, faz uma dancinha de comemoração e volta ao rostinho.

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
- PlatformIO Core (`pipx install platformio` ou `pip install platformio` num venv) ou a extensão PlatformIO do VS Code
- Webcam USB (Tomate MT-1081) e Arduino Uno R3 ligado via USB (só a partir das fases 2 e 4)

## Instalação

```bash
git clone https://github.com/joelmirandaa/VisaoComputacional-.git visaocubo
cd visaocubo
cp .env.example .env            # ajuste porta serial e índice da câmera
cd pc
uv venv --python 3.12 .venv     # ou: python3.12 -m venv .venv
source .venv/bin/activate
uv pip install -e ".[dev]"      # ou: pip install -e ".[dev]"
```

## Rodando localmente

```bash
# Aplicação do PC, dentro de pc/ com o venv ativo
python -m visaocubo

# Firmware: compilar e gravar no Arduino Uno, dentro de firmware/
pio run --target upload
pio device monitor              # monitor serial a 115200 baud

# Teste de bancada do motor de passo (roteiro em docs/qualidade/testes-de-bancada.md)
pio run -e teste_stepper --target upload
```

### Como usar

1. **Rostinho:** aperte `Espaço` para ler o cubo com a câmera ou `S` para o simulador.
2. **Leitura:** siga a tela. Mostre cada face encaixada na grade branca, com a cor indicada em cima, e aperte
   `Espaço`. A ordem é verde, vermelho, azul, preto, branco (topo) e amarelo (base). `Backspace` volta uma face.
3. **Conferir:** confira as cores na planificação. Se alguma estiver errada, clique nela para trocar. Aperte `Enter`
   para a tela resolver sozinha ou `G` para resolver junto (modo guiado). O mascote pensa e diz se é fácil ou difícil.
4. **Solução:** o cubo 3D anima cada movimento. `Espaço` pausa, `N` avança um passo e `+`/`-` mudam a velocidade.
   **Modo guiado:** segure o cubo com o branco em cima e o verde de frente; a tela mostra um movimento por vez
   ("Gire a DIREITA para cima"). Faça no seu cubo e aperte `Espaço`; `Backspace` volta um passo.
5. **Resultado:** a tela mostra os movimentos e os tempos e depois o mascote comemora. Cada execução fica salva em
   `pc/dados/sessoes/`.

Todas as ações têm botão (clique com o mouse) e tecla de atalho, escrita no próprio botão.

O mascote acompanha todas as telas e muda de expressão (aguardando, pensando, correndo, fácil, difícil, erro,
comemorando). Se ninguém mexer em nada por 30 s, ele cochila.

No simulador, `E` embaralha e `Enter` resolve. Arraste o mouse sobre o cubo 3D para girar a vista.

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
