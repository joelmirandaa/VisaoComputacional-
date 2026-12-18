# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e versionamento [SemVer](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado
- Estrutura inicial do projeto e documentação base (modelo Projeto Solo).
- Requisitos (RF/RNF/RN), ADRs 0002–0006, arquitetura, protocolo serial PC ↔ Arduino e roteiro por fases.
- Lista de materiais com análise de viabilidade (4 servos MG90S, fonte 5 V, display de câmera de ação a investigar) e mapa de ligações do Arduino Uno.
- Roteiro começa pelo teste de viabilidade do motor de passo 28BYJ-48.
- Esqueleto da aplicação Python (`pc/`) e do firmware PlatformIO (`firmware/`).
- Programa de teste de bancada do motor de passo (`pio run -e teste_stepper`) e roteiro TB-001.
- Modelo do cubo (54 facelets, movimentos, rotações) e validação com mensagens claras (RN-001, RN-002).
- Solução com o algoritmo de duas fases de Kociemba.
- Leitura das 6 faces pela webcam com grade-guia e classificação de cores pelos centros (ADR-0007).
- Interface pygame: rostinho piscando, leitura guiada, cubo 3D animado, planificação com correção por clique,
  solução passo a passo, tela de resultado e log de cada sessão em JSON.

- Resolução guiada (`G` na tela de conferência): a pessoa resolve o cubo na mão junto com a tela, um movimento por
  vez, com frase simples, cor da face e animação repetida (RF-020).
- Tela "Pensando": o mascote calcula a solução e diz se ela é fácil (até 18 movimentos) ou difícil.

- Visual "painel de nave": painéis com moldura chanfrada, tela azul com linhas e presilhas amarelas; botões com 4
  estados (normal, hover, pressionado, desativado), todos clicáveis com o mouse e com tecla de atalho.
- Menu inicial com botões grandes (Ler o cubo, Simulador, Sair) e botões Resolver/Guiado, Feito/Próximo e Continuar.
- Abertura de tela animada: uma linha cresce do centro e a tela se abre na vertical, com cantoneiras amarelas.

### Alterado
- Paleta: fundo grafite `#282C33`, painéis azuis e destaque âmbar `#F7BA1E` (guia de design, seções 3 e 5).
- Rostinho redesenhado como mascote (cabeça branca, visor preto, olhos ciano brilhando) com 8 expressões: aguardando,
  pensando, correndo, difícil, fácil, erro, comemorando e sem resposta (cochila após 30 s sem interação) (RF-006).
- O mascote aparece na leitura das faces, falando qual face mostrar e comemorando cada captura.
- Leitura: a imagem da câmera aparece espelhada na tela (o cubo se move no mesmo sentido da mão); a amostragem
  continua na imagem original.
- Leitura: a grade e as miniaturas mostram só as 6 cores padrão do cubo, em vez do tom medido pela câmera.
- Cubo: a face L passa a ser preta no lugar da laranja, que se confundia com o vermelho na câmera.

<!--
Categorias: Adicionado | Alterado | Descontinuado | Removido | Corrigido | Segurança

## [1.0.0] - AAAA-MM-DD
### Adicionado
- ...
-->

[Não lançado]: https://github.com/joelmirandaa/VisaoComputacional-/commits/main
