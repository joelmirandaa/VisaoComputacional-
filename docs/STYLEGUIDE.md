# Style Guide — Padrões de Código

Define nomenclatura, estrutura de pastas, formatação e regras de lint. Base pública de referência: [Google Style Guides](https://google.github.io/styleguide/) e [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript). Regras detalhadas de formatação para agentes de IA: [agentes/formatacao.md](agentes/formatacao.md).

## 1. Princípios

- Legibilidade acima de esperteza: código é lido muito mais vezes do que escrito.
- Consistência com o que já existe no projeto vence preferência pessoal.
- Funções pequenas, com uma responsabilidade.
- Sem código morto, sem `console.log`/`print` de debug no commit.
- Comente o **porquê**, não o **o quê**.

## 2. Nomenclatura

| Elemento                         | Padrão              | Exemplo                       |
| -------------------------------- | ------------------- | ----------------------------- |
| Variáveis e funções (JS/TS/Java) | `camelCase`         | `calcularTotal`, `userId`     |
| Variáveis e funções (Python/PHP) | `snake_case`        | `calcular_total`              |
| Classes, tipos, componentes      | `PascalCase`        | `PedidoService`, `UserCard`   |
| Constantes                       | `UPPER_SNAKE_CASE`  | `MAX_TENTATIVAS`              |
| Arquivos (JS/TS)                 | `kebab-case`        | `pedido-service.ts`           |
| Arquivos de componente (React)   | `PascalCase`        | `UserCard.tsx`                |
| Tabelas e colunas (SQL)          | `snake_case`, plural nas tabelas | `pedidos.criado_em` |
| Variáveis de ambiente            | `UPPER_SNAKE_CASE`  | `DATABASE_URL`                |
| Branches                         | `tipo/ID-descricao` | `feature/123-login`           |

- Booleanos começam com `is`, `has`, `can`, `should` (ou `esta`, `tem`, `pode`).
- Funções começam com verbo: `buscarUsuario`, `validarCpf`.
- Evite abreviações confusas (`usr`, `tmp2`, `dt`).
- Idioma do código: **português** (nomes, comentários, mensagens), sem acentos nos identificadores
  (`calcular_solucao`, `EstadoCubo`). Exceção: a notação do cubo segue o padrão internacional (`U R F D L B`, `x y z`).
- C++ (firmware): funções e variáveis em `camelCase`, classes em `PascalCase`, constantes e pinos em
  `UPPER_SNAKE_CASE` (`PINO_BOTAO`), arquivos em `kebab-case` ou `snake_case` (`comandos.cpp`, `pinos.h`).

## 3. Formatação e indentação

| Linguagem             | Indentação                                  |
| --------------------- | ------------------------------------------- |
| HTML / XML            | 2 espaços                                   |
| CSS / SCSS            | 2 espaços                                   |
| JavaScript / TypeScript / Node.js | 2 espaços                       |
| PHP                   | 4 espaços (PHP puro), 2 na estrutura HTML   |
| Java                  | 4 espaços                                   |
| Python                | 4 espaços (PEP 8)                           |
| JSON / YAML           | 2 espaços                                   |
| SQL                   | Cláusulas em linhas separadas               |

- Limite de linha: **~120 caracteres** (respeitando a convenção da linguagem).
- Nunca misture tabs e espaços no mesmo arquivo (exceto `Makefile`).
- Arquivos terminam com uma linha em branco; sem espaços sobrando no fim da linha.
- Codificação UTF-8, fim de linha LF. Tudo isso está em [.editorconfig](../.editorconfig).

**SQL**

```sql
SELECT
  p.id,
  p.total,
  c.nome
FROM pedidos AS p
INNER JOIN clientes AS c ON c.id = p.cliente_id
WHERE p.status = :status
ORDER BY p.criado_em DESC;
```

## 4. Estrutura de pastas

Organização por módulo de domínio:

```
pc/
├── pyproject.toml
├── src/visaocubo/
│   ├── __main__.py      # ponto de entrada e máquina de estados
│   ├── config.py        # leitura do .env
│   ├── cubo/            # estado, movimentos, validação (sem I/O)
│   ├── solver/          # integração com kociemba
│   ├── visao/           # câmera e cores
│   ├── planejador/      # solução → primitivas do robô
│   ├── robo/            # protocolo serial (real e simulado)
│   └── interface/       # telas pygame
└── tests/               # testes unitários espelhando src/, integracao/, fixtures/
firmware/
├── platformio.ini
├── include/             # pinos.h, poses.h, cabeçalhos
├── src/                 # main.cpp e módulos
├── lib/                 # código próprio reutilizável (lógica pura testável)
└── test/                # testes Unity
hardware/                # materiais, ligações, cad/
```

- Em Python os testes ficam em `pc/tests/`, espelhando a estrutura de `src/` (padrão do pytest).
- Regras do cubo vivem em `cubo/` e `planejador/`, nunca na interface.

## 5. Linter e formatter

| Stack           | Linter                  | Formatter            |
| --------------- | ----------------------- | -------------------- |
| JS / TS         | ESLint                  | Prettier             |
| Python          | Ruff / Flake8           | Black                |
| PHP             | PHP_CodeSniffer (PSR-12)| PHP-CS-Fixer         |
| Java            | Checkstyle              | google-java-format   |
| CSS             | Stylelint               | Prettier             |
| C++ (Arduino)   | `pio check` (cppcheck)  | clang-format (`firmware/.clang-format`) |

**Neste projeto:** Python usa **Ruff** para lint e formatação (substitui Flake8 e Black); C++ usa clang-format.

- O lint roda no pre-commit (ex.: Husky + lint-staged / pre-commit) e no CI.
- Código com erro de lint não vai para a `main`.
- Desabilitar regra pontualmente exige comentário com justificativa.

## 6. Tratamento de erros e logs

- Nunca engula exceções em silêncio.
- Erros para o usuário: mensagem amigável, sem stack trace ou detalhe interno.
- Logs estruturados (JSON), com nível (`debug`, `info`, `warn`, `error`) e ID de correlação.
- Nunca logar senha, token, cartão, documento pessoal ou dado sensível.

## 7. Documentação no código

- Funções públicas e APIs documentadas com docstring (JSDoc, TSDoc, PHPDoc, Javadoc, docstring Python).
- Trechos não óbvios ganham um comentário curto explicando a decisão.
