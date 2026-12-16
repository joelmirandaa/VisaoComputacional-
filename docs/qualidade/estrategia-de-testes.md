# Estratégia de Testes

## Pirâmide

| Nível | O que cobre | Ferramenta | Onde fica | Quando roda |
| --- | --- | --- | --- | --- |
| Unitário (PC) | `cubo`, `solver`, `planejador`, classificação de cores com imagens de exemplo | pytest | `pc/tests/` | antes de cada commit |
| Unitário (firmware) | Parser de comandos, conversão graus → passos | Unity (`pio test -e native`) | `firmware/test/` | antes de cada commit no firmware |
| Integração | Aplicação Python + robô simulado (RF-013) executando o fluxo completo | pytest | `pc/tests/integracao/` | antes do push |
| Bancada (hardware) | Homing, precisão da base, poses, primitivas, dancinha | roteiro manual | `docs/qualidade/testes-de-bancada.md` | ao mudar mecânica ou firmware |
| Ponta a ponta | Cubo real embaralhado → resolvido | roteiro manual, 10 tentativas | idem | ao fechar cada versão |

## Metas de cobertura

- `cubo`, `solver`, `planejador`: **≥ 80%** (RNF-011).
- Projeto Python geral: **≥ 70%**.
- Nenhuma mudança deve diminuir a cobertura total.

## O que sempre precisa de teste

- Toda regra de negócio tem ao menos um teste com o ID no nome: `test_rn002_recusa_cubo_com_10_brancos`.
- Propriedade-chave: para 1000 embaralhamentos aleatórios, `solução` e `primitivas` deixam o cubo resolvido.
- Todo bug corrigido ganha um teste que reproduz o bug.
- Visão: um conjunto de fotos de referência em `pc/tests/fixtures/` com o estado esperado.

## Boas práticas

- Padrão AAA (Arrange, Act, Assert); um comportamento por teste.
- Testes determinísticos: embaralhamentos com semente fixa.
- Nada de hardware real nos testes automáticos; usar o robô simulado.
