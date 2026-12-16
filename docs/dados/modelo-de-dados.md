# Modelo de Dados

O projeto não usa banco de dados. Os dados são estruturas em memória e alguns arquivos JSON locais.

## Estruturas principais (Python)

```mermaid
classDiagram
  class EstadoCubo {
    str facelets  // 54 caracteres URFDLB (RN-001)
    aplicar(movimento) EstadoCubo
    esta_resolvido() bool
    validar() ResultadoValidacao
  }
  class Movimento {
    str face  // U R F D L B x y z
    int quartos  // 1, 2 ou -1
  }
  class Primitiva {
    str tipo  // GIRAR_CUBO, GIRAR_D, TOMBAR
    int graus
  }
  class Sessao {
    datetime inicio
    EstadoCubo estado_lido
    list~Movimento~ solucao
    list~Primitiva~ primitivas
    dict tempos  // leitura, calculo, execucao
  }
  Sessao --> EstadoCubo
  Sessao --> Movimento
  Sessao --> Primitiva
```

## Arquivos

| Arquivo | Conteúdo | Versionado? |
| --- | --- | --- |
| `pc/dados/sessoes/AAAAMMDD-HHMMSS.json` | Log de cada execução (RNF-013) | Não |
| `firmware/include/poses.h` | Ângulos dos servos de cada pose | Sim |

A calibração das cores não usa arquivo: os centros das faces servem de referência a cada leitura (ADR-0007).

### Sessão

Gerado por `pc/src/visaocubo/sessao.py` ao final de cada resolução. O campo `primitivas` entra na fase 3.

```json
{
  "inicio": "2026-12-16T10:05:00",
  "origem": "camera",
  "estado_lido": "DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD",
  "solucao": ["D2", "R'", "D'", "F2"],
  "movimentos": 19,
  "tempos_s": { "leitura": 40.2, "calculo": 0.01, "execucao": 8.5 },
  "resultado": "resolvido"
}
```

## Convenções

- Chaves JSON em `snake_case`.
- Datas em ISO 8601, horário local.
- Arquivos gerados ficam em `pc/dados/` (ignorado pelo Git, exceto `.gitkeep`).
