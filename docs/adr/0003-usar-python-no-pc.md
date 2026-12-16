# ADR-0003: Usar Python com OpenCV, kociemba e pygame no PC

- **Status:** Proposto
- **Data:** 2026-12-15
- **Decisores:** dono do projeto

## Contexto
A aplicação do PC precisa de visão computacional, um solver de cubo, uma interface gráfica animada (rostinho, cubo,
resultado) e comunicação serial. A fase 1 é um simulador visual que deve funcionar sem hardware.

## Decisão
- Linguagem: **Python 3.11+** (recomendado 3.12).
- Visão: **OpenCV** (`opencv-python`) com classificação de cor em HSV/Lab e calibração.
- Solver: pacote **`kociemba`** (algoritmo de duas fases, solução em ~20 movimentos em menos de 1 s). Plano B se não
  houver pacote pronto para a versão do Python: `RubikTwoPhase` (Python puro, do próprio Kociemba).
- Interface e simulador: **pygame** (janela única com rostinho, planificação 2D do cubo, vista isométrica e animação).
- Serial: **pyserial**.
- Projeto empacotado com `pyproject.toml` em `pc/`; testes com pytest; lint e formatação com Ruff.

## Consequências
- **Positivas:** uma linguagem só no PC; bibliotecas maduras; fácil de testar sem hardware.
- **Negativas / custos:** pygame é 2D, então a vista 3D é desenhada à mão (isométrica); Python 3.14 ainda pode não ter
  pacotes prontos de `kociemba`, por isso a recomendação de 3.12.
- **Neutras:** a interface pode depois migrar para web sem mudar visão e solver.

## Alternativas consideradas
- Interface web (Three.js) com backend Python: 3D melhor, mas duas linguagens e mais infraestrutura no início.
- C++ no PC: mais rápido, sem necessidade real e muito mais trabalho com OpenCV e interface.
