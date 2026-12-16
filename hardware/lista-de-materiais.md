# Lista de Materiais e Análise de Viabilidade

Última revisão: 2026-12-15.

## 1. O que já temos e para que serve

| Item | Qtd | Uso no projeto | Observação |
| --- | --- | --- | --- |
| Webcam Tomate MT-1081 | 1 | Ler as cores das 6 faces | Liga no PC, não no Arduino |
| Arduino Uno R3 SMD | 1 | Controla motores, sensores e botão | Recebe comandos do PC pela USB |
| Protoboard 830 pontos | 1 | Ligações do protótipo | |
| Micro servo MG90S | 4 | S5 pinça, S4 pulso, S3 avanço e S2 elevação (provisório) | 1 original + 3 novos. O 5º eixo (S1 giro do braço) fica para depois (seção 3) |
| Motor de passo 28BYJ-48 | 1 | Base giratória (gira a camada de baixo) | Lento e com pouco torque: ver riscos |
| Driver ULN2003 | 1 | Aciona o 28BYJ-48 | |
| Microchave (microswitch) | 1 | Fim de curso / *homing* da base giratória | Dá a posição zero da base |
| Push button 4 terminais | 1 | Botão "Iniciar" | Usa `INPUT_PULLUP` do Arduino |
| Chave liga/desliga | 1 | Liga/desliga a alimentação dos motores | |
| Motor DC 130 | 1 | Opcional: efeito na dancinha (ex.: hélice/bandeirinha) | Precisa de transistor + diodo; ULN2003 já está ocupado |
| Resistor 100 kΩ | 1 | Reserva (pull-down) | Os pull-ups internos do Uno dispensam o resistor |
| Conector bateria 9V com P4 | 1 | Só para testar o Arduino sem USB | **Não serve** para servos e motor de passo |
| Fonte 5 V | 1 | Alimenta servos e motor de passo | Conferir a corrente na etiqueta: precisa de **≥ 2 A** (ideal 3 A) para 4 servos + stepper |
| Display reaproveitado de câmera de ação | 1 | Candidato à "telinha" | Funciona, mas o modelo e a interface ainda são desconhecidos (ver seção 5) |

## 2. O que falta para o protótipo completo

| Item | Qtd | Por quê | Prioridade | Preço aproximado |
| --- | --- | --- | --- | --- |
| Servo MG996R | 1 | Elevação (sobe/desce): o MG90S pode não aguentar braço + cubo; também libera um MG90S para o S1 | Should (testar o MG90S antes na fase 5) | R$ 30–45 |
| Plug P4 fêmea com borne (se a fonte não tiver saída em fios) | 1 | Ligar a fonte 5 V na protoboard | Must (fase 4) | R$ 5 |
| Display OLED 0,96" ou 1,3" I2C (SSD1306/SH1106) | 1 | Plano B se o display da câmera não funcionar | Could | R$ 20–35 |
| Capacitor eletrolítico 470–1000 µF / 16 V | 1–2 | Segurar picos de corrente dos servos | Must (fase 4) | R$ 2 |
| Jumpers macho-macho e macho-fêmea | ~40 | Ligações | Must | R$ 15 |
| Cubo "speedcube" 3x3 (magnético, macio) | 1 | Gira com pouca força; adesivos de cor sólida ajudam a visão | Must | R$ 30–60 |
| Iluminação (fita/anel de LED branco 5 V) | 1 | Luz constante melhora muito a leitura das cores | Should (fase 2) | R$ 15–30 |
| Estrutura: MDF/acrílico/peças impressas em 3D, parafusos M3 | — | Base, braço e pinça | Must (fase 5) | variável |
| Módulo PCA9685 (16 canais PWM) | 1 | Opcional: libera pinos e dá PWM mais estável aos servos | Could | R$ 25–35 |

## 3. Dá para começar com o que temos? Sim, nesta ordem

Com 4 servos, o braço começa sem o S1 (giro do braço): a base giratória já cuida de girar o cubo, e a dancinha usa a
base + elevação + pulso. O S1 entra quando houver um 5º servo.

| Fase | O que dá para fazer só com o material atual |
| --- | --- |
| 1 — Simulador visual | Tudo. É só software no PC. |
| 2 — Visão computacional | Tudo. Webcam + PC. |
| 3 — Planejador de movimentos | Tudo. É só software no PC. |
| 4 — Firmware | Tudo. **Primeiro teste: motor de passo** (base giratória + microchave), depois servos um a um, todos na fonte 5 V. |
| 5 — Mecânica do braço | Possível com 4 servos (sem S1). Falta a estrutura (MDF/3D) e testar se o MG90S aguenta a elevação. |
| 6 — Integração | Depende da fase 5; a tela pode ser a janela do PC enquanto o display não estiver resolvido. |

## 4. Riscos técnicos

| Risco | Impacto | Mitigação |
| --- | --- | --- |
| Torque do 28BYJ-48 (~0,3 kgf·cm) pode não girar a camada de um cubo duro | Base trava ou perde passos | Usar speedcube macio e com pouca tensão; acionar em meio passo com aceleração suave; plano B: NEMA 17 + driver A4988 + fonte 12 V |
| Folga das engrenagens do 28BYJ-48 (~1–3°) | Camada não alinha a 90° | *Homing* pela microchave, compensação de folga no firmware e giro um pouco além (overshoot) com retorno |
| Velocidade do 28BYJ-48 (~10–15 RPM) | Solução leva alguns minutos | Aceitável para protótipo; metas de tempo em [RNF](../docs/requisitos/requisitos-nao-funcionais.md) |
| MG90S fraco para levantar braço + cubo | Braço cai ou treme | Braço curto e leve, contrapeso; se não der, MG996R na elevação |
| Display da câmera de ação sem documentação | Não consegue ligar no Arduino | Ver seção 5; plano B: OLED I2C barato ou só a janela do PC |
| Alimentação pela bateria 9 V / pela USB | Arduino reinicia quando os motores puxam corrente | Fonte 5 V 3 A separada, GND comum, capacitor perto dos servos |
| Variação de luz muda as cores lidas | Estado do cubo errado | Luz própria constante, calibração de cores, validação do estado antes de resolver |
| Pinos do Uno (14 digitais + 6 analógicos) | Pouca folga | Plano de pinos em [ligacoes.md](ligacoes.md); PCA9685 se faltar pino |

## 5. Display reaproveitado da câmera de ação

Telas de câmeras de ação costumam ser TFT/OLED pequenas com cabo flat (FPC) e interface SPI, RGB paralela ou MIPI.
Só as de **SPI** (ou I2C) dão para usar no Arduino Uno. Roteiro para descobrir:

1. Fotografar o cabo flat e anotar o código impresso nele e no verso da tela (ex.: `FPC-xxxx`, `ST7789`, `SSD1306`).
2. Contar os pinos do flat e procurar o código + "datasheet"/"pinout".
3. Se o controlador for ST7735, ST7789, ILI9341, SSD1306 ou SH1106 em SPI/I2C: comprar uma plaquinha adaptadora de
   FPC com o número de pinos certo e usar a biblioteca correspondente (Adafruit GFX/ST77xx ou U8g2).
4. Atenção à tensão: a maioria é **3,3 V**. Ligar direto nos 5 V do Uno pode queimar; usar divisor de tensão ou
   conversor de nível nas linhas de dados.
5. Se for RGB paralela ou MIPI: não funciona no Uno. Usar a janela do PC ou um OLED I2C (seção 2).

Esse teste fica para depois do motor de passo (decisão de 2026-12-15).
