# ADR-0006: Mostrar a tela na janela do PC primeiro e no OLED depois

- **Status:** Proposto
- **Data:** 2026-12-15
- **Decisores:** dono do projeto

## Contexto
O projeto prevê uma "telinha" com rostinho piscando, estado do cubo, mensagem de concluído, número de movimentos e tempo.
O único display disponível foi reaproveitado de uma câmera de ação (estilo GoPro): está funcionando, mas o modelo, a
interface (SPI, RGB ou MIPI) e a tensão ainda são desconhecidos.

## Decisão
- Fases 1 a 5: a tela é a **janela pygame do PC** (mostra tudo, inclusive o cubo colorido).
- Depois de testar o motor de passo, investigar o display da câmera (roteiro em
  [lista-de-materiais.md](../../hardware/lista-de-materiais.md), seção 5). Se for SPI/I2C com controlador conhecido,
  o Arduino mostra nele o rostinho e as mensagens curtas (comandos `TELA` do protocolo). Se não for compatível,
  plano B: **OLED I2C 128x64** (SSD1306/SH1106). O estado colorido do cubo continua na janela do PC, porque o OLED é monocromático.

## Consequências
- **Positivas:** dá para desenvolver toda a interface sem comprar nada.
- **Negativas / custos:** o OLED só mostra preto e branco e ocupa ~1 KB de RAM se usado em modo buffer (por isso U8g2
  em modo página).
- **Neutras:** se preferir uma tela colorida, um display TFT SPI pode substituir o OLED com outro ADR.

## Alternativas consideradas
- TFT colorido no Arduino: pouca RAM no Uno e usa muitos pinos.
- Matriz de LED 8x8: só serve para o rostinho.
