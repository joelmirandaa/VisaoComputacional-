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

<!--
Categorias: Adicionado | Alterado | Descontinuado | Removido | Corrigido | Segurança

## [1.0.0] - AAAA-MM-DD
### Adicionado
- ...
-->

[Não lançado]: https://github.com/joelmirandaa/VisaoComputacional-/commits/main
