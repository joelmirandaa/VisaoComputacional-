"""Peças reutilizáveis da interface: textos, barra de atalhos e animador de movimentos."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pygame

from visaocubo.cubo import EstadoCubo, Movimento
from visaocubo.interface import cores

if TYPE_CHECKING:
    from visaocubo.interface.app import App


@dataclass
class Fontes:
    gigante: pygame.font.Font
    titulo: pygame.font.Font
    texto: pygame.font.Font
    pequena: pygame.font.Font

    @classmethod
    def criar(cls) -> Fontes:
        return cls(
            gigante=pygame.font.Font(None, 120),
            titulo=pygame.font.Font(None, 52),
            texto=pygame.font.Font(None, 30),
            pequena=pygame.font.Font(None, 22),
        )


def desenhar_texto(
    superficie: pygame.Surface,
    texto: str,
    fonte: pygame.font.Font,
    cor: cores.Rgb,
    posicao: tuple[int, int],
    ancora: str = "topleft",
) -> pygame.Rect:
    imagem = fonte.render(texto, True, cor)
    retangulo = imagem.get_rect(**{ancora: posicao})
    superficie.blit(imagem, retangulo)
    return retangulo


def desenhar_paragrafo(
    superficie: pygame.Surface,
    texto: str,
    fonte: pygame.font.Font,
    cor: cores.Rgb,
    posicao: tuple[int, int],
    largura: int,
) -> int:
    """Quebra o texto em linhas que cabem na largura. Retorna o y logo abaixo da última linha."""
    x, y = posicao
    linha = ""

    for palavra in texto.split():
        tentativa = f"{linha} {palavra}".strip()

        if fonte.size(tentativa)[0] > largura and linha:
            desenhar_texto(superficie, linha, fonte, cor, (x, y))
            y += fonte.get_linesize()
            linha = palavra
        else:
            linha = tentativa

    if linha:
        desenhar_texto(superficie, linha, fonte, cor, (x, y))
        y += fonte.get_linesize()

    return y


@dataclass(frozen=True)
class Atalho:
    """Uma ação da barra do rodapé. Com `codigo`, vira botão clicável; sem, é só uma dica (ex.: girar com o mouse)."""

    tecla: str
    acao: str
    codigo: int | None = None
    ativo: bool = True


def desenhar_atalhos(app: App, superficie: pygame.Surface, atalhos: Sequence[Atalho]) -> None:
    """Barra no rodapé com um botão por ação, cada um com a tecla de atalho escrita (`ESPAÇO  CAPTURAR`)."""
    largura, altura = superficie.get_size()
    faixa = pygame.Rect(0, altura - 40, largura, 40)
    pygame.draw.rect(superficie, cores.MOLDURA, faixa)
    pygame.draw.line(superficie, cores.MOLDURA_CLARA, faixa.topleft, faixa.topright, 2)
    fonte = app.fontes.pequena
    x = 12

    for atalho in atalhos:
        if atalho.codigo is None:
            retangulo = desenhar_texto(
                superficie,
                f"{atalho.tecla}: {atalho.acao}",
                fonte,
                cores.TEXTO_SECUNDARIO,
                (x + 4, faixa.centery),
                "midleft",
            )
            x = retangulo.right + 16
            continue

        largura_botao = fonte.size(atalho.tecla.upper())[0] + fonte.size(atalho.acao.upper())[0] + 36
        retangulo = pygame.Rect(x, faixa.y + 6, largura_botao, 28)
        app.botao(superficie, retangulo, atalho.acao, atalho.codigo, atalho.ativo, atalho.tecla, fonte)
        x = retangulo.right + 8


def desenhar_barra_progresso(superficie: pygame.Surface, retangulo: pygame.Rect, fracao: float) -> None:
    pygame.draw.rect(superficie, cores.PAINEL, retangulo, border_radius=retangulo.height // 2)
    cheio = retangulo.copy()
    cheio.width = int(retangulo.width * max(0.0, min(1.0, fracao)))

    if cheio.width > 0:
        pygame.draw.rect(superficie, cores.PRINCIPAL, cheio, border_radius=retangulo.height // 2)


@dataclass
class AnimadorCubo:
    """Aplica uma fila de movimentos ao estado, um por vez, com progresso para a animação 3D."""

    estado: EstadoCubo
    movimentos: list[Movimento]
    duracao_movimento: float = 0.45
    indice: int = 0
    progresso: float = 0.0
    pausado: bool = False
    _avancar_um: bool = field(default=False, repr=False)

    @property
    def terminou(self) -> bool:
        return self.indice >= len(self.movimentos)

    @property
    def movimento_atual(self) -> Movimento | None:
        return None if self.terminou else self.movimentos[self.indice]

    def avancar_um_passo(self) -> None:
        """Com a animação pausada, executa só o próximo movimento."""
        self._avancar_um = True

    def atualizar(self, dt: float) -> None:
        if self.terminou or (self.pausado and not self._avancar_um):
            return

        self.progresso += dt / self.duracao_movimento

        if self.progresso >= 1.0:
            self.estado = self.estado.aplicar(self.movimentos[self.indice])
            self.indice += 1
            self.progresso = 0.0
            self._avancar_um = False

    def animacao(self) -> tuple[Movimento, float] | None:
        movimento = self.movimento_atual
        return None if movimento is None else (movimento, self.progresso)
