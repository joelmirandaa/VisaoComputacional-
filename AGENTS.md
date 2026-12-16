# AGENTS.md — Instruções para Agentes de IA

Este arquivo é lido por agentes de IA (Claude Code, Codex, Cursor, Copilot etc.) antes de trabalhar no projeto. Projeto solo: o dono do projeto é o único revisor.

## 1. Antes de começar qualquer tarefa

1. Leia o [README.md](README.md) para entender o projeto, a stack e os comandos.
2. Leia os requisitos e regras ligados à tarefa em [docs/requisitos/](docs/requisitos/):
   requisitos funcionais (RF), não funcionais (RNF) e regras de negócio (RN).
3. Consulte os [ADRs](docs/adr/) antes de propor mudança de arquitetura ou tecnologia.
4. Analise os arquivos existentes e reutilize o que já existe.

## 2. Comandos do projeto

Monorepo com duas partes: `pc/` (Python) e `firmware/` (C++ Arduino Uno, PlatformIO).

```bash
# pc/ (com o venv ativo)
pip install -e ".[dev]"            # instalar
python -m visaocubo                # rodar o simulador / aplicação
ruff check . && ruff format .      # lint + formatação
pytest                             # testes

# firmware/
pio run                            # compilar (build)
pio run --target upload            # gravar no Arduino
pio test -e native                 # testes da lógica do firmware no PC
pio run -e teste_stepper -t upload # teste de bancada do motor de passo (src/bancada/)
```

Rode lint e testes da parte alterada antes de considerar uma tarefa concluída.

**Contexto do projeto:** robô que lê um cubo mágico com webcam, resolve e executa com base giratória + pinça.
O PC é o cérebro (visão, solver, interface) e o Arduino executa comandos do
[protocolo serial](docs/api/protocolo-serial.md). Mudou o protocolo? Atualize o documento, o PC e o firmware juntos.
Mudou pinos? Atualize [hardware/ligacoes.md](hardware/ligacoes.md) e `firmware/include/pinos.h` juntos.
O módulo `pc/src/visaocubo/cubo` não pode ter I/O nem depender de outros módulos.

## 3. Regras obrigatórias

- Siga o [docs/STYLEGUIDE.md](docs/STYLEGUIDE.md) e [docs/agentes/formatacao.md](docs/agentes/formatacao.md).
- Siga o padrão de commits do [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md): `tipo: descrição curta`.
- **Não faça commit nem push sem autorização explícita.** Analise o `git diff` antes de qualquer commit.
- Não descarte alterações existentes.
- Não introduza dependências ou mudanças estruturais desnecessárias.
- Não remova funcionalidades nem altere regras de negócio sem pedido explícito.
- Validações e permissões sempre no backend.
- Nunca coloque segredos no código; use variáveis de ambiente e atualize o [.env.example](.env.example).
- Não invente requisitos: se algo não estiver definido, pergunte.

## 4. Agentes especializados

| Agente | Arquivo | Quando usar |
| --- | --- | --- |
| Formatação | [docs/agentes/formatacao.md](docs/agentes/formatacao.md) | Sempre ao criar, editar ou formatar código |
| Design | [docs/agentes/design.md](docs/agentes/design.md) | Criar ou alterar interfaces |
| Performance | [docs/agentes/otimizacao-performance.md](docs/agentes/otimizacao-performance.md) | Auditoria e otimização de velocidade |
| Segurança | [docs/agentes/auditoria-seguranca.md](docs/agentes/auditoria-seguranca.md) | Auditoria de segurança antes de publicar |

## 5. Ao terminar uma tarefa

- Informe os arquivos alterados, os testes executados e o resultado.
- Liste o que ficou pendente ou não pôde ser verificado.
- Atualize a documentação afetada (requisitos, ADR, CHANGELOG, `.env.example`).
