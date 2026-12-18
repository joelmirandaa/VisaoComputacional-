# ADR-0007: Ler as cores com grade fixa e usar os centros como referência

- **Status:** Aceito
- **Data:** 2026-12-16
- **Decisores:** dono do projeto

## Contexto
A câmera precisa transformar 6 fotos em 54 cores confiáveis (RF-008, RNF-003). A luz muda de lugar para lugar, e
vermelho/laranja e branco/amarelo se confundem com facilidade. No robô o cubo fica sempre na mesma posição diante da
câmera.

## Decisão
- **Grade fixa:** a tela mostra uma grade 3x3 no centro da imagem; a pessoa (e depois o robô) encaixa a face nela.
  A cor de cada célula é a mediana de um quadrado central (40% da célula), o que ignora bordas pretas e reflexos.
- **Comparação em Lab:** as cores são comparadas no espaço Lab, com peso 0,5 na luminosidade, porque o brilho varia
  mais com a luz do que o tom.
- **Centros como referência:** a referência de cada cor é o centro da própria face, medido na mesma luz. Não há
  arquivo de calibração: o sistema se calibra a cada leitura e aceita qualquer esquema de cores.
- **9 por cor:** cada adesivo vai para o centro mais próximo, em ordem do par mais parecido para o menos parecido, sem
  passar de 9 adesivos por cor.
- **Face L preta (2026-12-18):** os adesivos laranja foram trocados por pretos no cubo físico, porque mesmo com os
  centros como referência o laranja ainda se confundia com o vermelho. O preto se separa pela luminosidade.
- **Correção manual:** se algo sair errado, a validação (RN-002) avisa e a pessoa clica no adesivo para trocar a cor.

## Consequências
- **Positivas:** simples, rápido, sem calibração prévia, e o mesmo código serve para o robô.
- **Negativas / custos:** a pessoa precisa encaixar a face na grade; luz muito colorida ou reflexo forte no centro
  da face ainda pode confundir.
- **Neutras:** se precisar, dá para acrescentar a detecção automática do cubo na imagem sem mudar a classificação.

## Alternativas consideradas
- Detectar os quadradinhos por contornos (Canny + `findContours`): mais flexível, mas falha com fundos poluídos e
  cubos sem bordas pretas.
- Faixas fixas de HSV para cada cor: quebra quando a luz muda.
- Arquivo de calibração (o plano original do RF-009): substituído pela referência dos centros.
