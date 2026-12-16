# Requisitos Não Funcionais (RNF)

Descrevem **como** o sistema deve se comportar: qualidade, restrições técnicas e operacionais. Sempre que possível, use
números mensuráveis. Metas iniciais de protótipo; revisar depois dos primeiros testes reais.

## Resumo

| ID | Categoria | Requisito | Métrica / meta |
| --- | --- | --- | --- |
| RNF-001 | Desempenho | Tempo para calcular a solução | < 2 s no PC |
| RNF-002 | Desempenho | Tamanho da solução | ≤ 22 movimentos (média ~20) |
| RNF-003 | Confiabilidade | Leitura de cores correta | ≥ 98% dos adesivos com luz do robô |
| RNF-004 | Desempenho | Tempo total de execução no robô | < 8 min (meta do protótipo) |
| RNF-005 | Confiabilidade | Precisão do giro da base | Erro ≤ 3° após 90° (camada encaixa sozinha) |
| RNF-006 | Confiabilidade | Execuções sem travar ou derrubar o cubo | ≥ 8 de 10 tentativas |
| RNF-007 | Usabilidade | Interface do simulador | 60 FPS em notebook comum, janela ≥ 960x600 |
| RNF-008 | Restrição técnica | Memória do firmware | ≤ 75% da RAM do Uno (1,5 KB de 2 KB) |
| RNF-009 | Restrição técnica | Comunicação | Serial USB 115200 baud, linhas ASCII terminadas em `\n` |
| RNF-010 | Segurança física | Parada | Chave liga/desliga corta a energia dos motores; `PARAR` interrompe tudo |
| RNF-011 | Manutenibilidade | Cobertura de testes | ≥ 80% nos módulos `cubo`, `solver` e `planejador` |
| RNF-012 | Portabilidade | Sistemas do PC | Linux (principal) e Windows |
| RNF-013 | Observabilidade | Log da sessão | Cada execução gera um log com estado lido, solução, primitivas e tempos |

## Detalhamento

### RNF-005 — Precisão do giro da base
- **Categoria:** Confiabilidade
- **Descrição:** O 28BYJ-48 tem folga de engrenagem; a camada precisa terminar alinhada para o próximo movimento.
- **Métrica / meta:** erro ≤ 3° após 90°, medido com marcação na base em 20 giros seguidos.
- **Como verificar:** teste manual de bancada documentado em `docs/qualidade/`.
- **Requisitos funcionais impactados:** RF-012, RF-015, RF-017.

### RNF-010 — Parada
- **Categoria:** Segurança física
- **Descrição:** Servos e motor podem prender dedos ou quebrar peças. O usuário precisa conseguir parar tudo na hora.
- **Como verificar:** com o robô em movimento, desligar a chave e enviar `PARAR`; os motores param em menos de 0,5 s.
