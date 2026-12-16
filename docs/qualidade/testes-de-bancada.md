# Testes de Bancada

Testes manuais com o hardware real. Cada teste tem um roteiro e uma tabela para anotar o resultado com a data.

## TB-001 — Motor de passo 28BYJ-48 (viabilidade da base giratória)

Responde à pergunta: **o 28BYJ-48 consegue girar a camada de baixo do cubo com precisão?**
Riscos ligados: torque, folga e velocidade ([lista de materiais](../../hardware/lista-de-materiais.md), seção 4).

### Material

- Arduino Uno, driver ULN2003, motor 28BYJ-48, fonte 5 V, protoboard, jumpers, microchave.
- Cubo (de preferência speedcube macio) e fita crepe para marcar a posição.
- Um disco ou tampa colado no eixo do motor para servir de "base" (pode ser provisório, com cola quente ou fita).

### Ligações

| Arduino | Ligado em |
| --- | --- |
| D8, D9, D10, D11 | IN1, IN2, IN3, IN4 do ULN2003 |
| D4 | Um terminal da microchave (contato NA); o outro no GND |
| GND | GND da fonte 5 V e `-` do ULN2003 (**GND comum**) |
| — | `+` do ULN2003 no 5 V da **fonte** (não no 5 V do Arduino) |

O Arduino fica ligado no PC pela USB. Detalhes em [ligacoes.md](../../hardware/ligacoes.md).

### Como gravar e abrir o monitor

```bash
cd firmware
pio run -e teste_stepper -t upload
pio device monitor
```

Os comandos são digitados no monitor e enviados com Enter. `?` mostra a ajuda e `s` para qualquer movimento.

| Comando | O que faz |
| --- | --- |
| `g 90` / `g -90` / `g 180` | Gira relativo, em graus |
| `v 600` / `a 400` | Velocidade máxima (passos/s) e aceleração |
| `h` | Homing: gira até a microchave e zera |
| `r 8` | 8 giros de 90° no mesmo sentido e volta ao zero |
| `f` | Folga: 5 × (+90°, −90°) |
| `t` | Torque: +90/−90 em 300, 500, 700, 900 e 1100 passos/s |
| `c 4096` | Ajusta passos por volta (padrão 4076) |
| `e` | Liga/desliga as bobinas quando parado (mais força, mais calor) |
| `m` / `p` / `z` | Lê a microchave / mostra posição / zera posição |

### Roteiro

1. **Calibrar a volta:** marque a base com fita, `z`, depois `g 360`. Se não voltar exatamente à marca, ajuste com
   `c` (tente 4076 e 4096) até fechar a volta. Anote o valor.
2. **Sem carga:** `g 90` quatro vezes, depois `r 8`. A marca deve voltar ao mesmo ponto.
3. **Folga:** `f`. Observe quantos graus a base "atrasa" quando troca de sentido.
4. **Torque com cubo:** apoie o cubo na base, segure as 2 camadas de cima com a mão e rode `t`. Anote a maior
   velocidade em que a camada gira sem travar e sem o motor zumbir parado.
5. **Torque com cubo + segurar:** repita o passo 4 com `e` ligado.
6. **Homing:** posicione a microchave para ser acionada por um ressalto na base. `m` para conferir a leitura, depois
   `h` três vezes, girando a base com `g 37` entre uma e outra. A base deve sempre parar no mesmo ponto.
7. **Temperatura:** depois de 5 minutos de testes, toque no motor. Morno é normal; quente demais para segurar é sinal
   para deixar `e` desligado.

### Critérios de aprovação

| Critério | Meta | Requisito |
| --- | --- | --- |
| Gira a camada do cubo | Sem travar em pelo menos 500 passos/s | Viabilidade |
| Precisão após `r 8` | Erro ≤ 3° | RNF-005 |
| Folga | ≤ 3° (ou compensável no firmware) | RNF-005 |
| Homing repetível | 3 de 3 no mesmo ponto | RF-015 |

Se reprovar no torque: tentar um cubo mais macio ou afrouxar a tensão do cubo; se ainda assim travar, abrir um ADR
para o plano B (NEMA 17 + driver A4988 + fonte 12 V).

### Resultados

| Data | Passos/volta | Erro após `r 8` | Folga | Maior velocidade com cubo | `e` ligado ajudou? | Homing | Aprovado? | Observações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | |
