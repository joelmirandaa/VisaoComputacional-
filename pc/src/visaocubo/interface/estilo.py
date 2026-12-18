"""Visual "painel de nave": molduras escuras, telas azuis com linhas, presilhas amarelas e botões com 4 estados.

Tudo é desenhado com formas e degradês simples (sem imagens), e as partes fixas ficam em cache por tamanho.
Ver docs/design/guia-de-design.md, seções 3 e 5.
"""

from __future__ import annotations

import pygame

from visaocubo.interface import cores

CHANFRO_PAINEL = 16  # corte dos cantos da moldura
CHANFRO_BOTAO = 10
DURACAO_ABERTURA = 0.38  # segundos da animação de abrir tela

ESTADOS_BOTAO = ("normal", "hover", "pressionado", "desativado")

# Degradê (topo, base), borda e texto de cada estado.
_ESTILO_BOTAO: dict[str, tuple[cores.Rgb, cores.Rgb, cores.Rgb, cores.Rgb]] = {
    "normal": (cores.BOTAO_TOPO, cores.BOTAO_BASE, cores.BOTAO_BORDA, cores.TEXTO_BOTAO),
    "hover": (cores.BOTAO_HOVER_TOPO, cores.BOTAO_HOVER_BASE, (255, 226, 140), cores.TEXTO_BOTAO_HOVER),
    "pressionado": (cores.BOTAO_BASE, (10, 52, 98), cores.BOTAO_BORDA, cores.TEXTO_BOTAO),
    "desativado": ((196, 200, 206), (138, 143, 150), (220, 223, 228), (96, 101, 108)),
}

_cache: dict[tuple, pygame.Surface] = {}


def _chanfrado(largura: float, altura: float, corte: float, x: float = 0, y: float = 0) -> list[tuple[float, float]]:
    """Retângulo com os cantos cortados em diagonal."""
    c = min(corte, largura / 3, altura / 3)
    return [
        (x + c, y),
        (x + largura - c, y),
        (x + largura, y + c),
        (x + largura, y + altura - c),
        (x + largura - c, y + altura),
        (x + c, y + altura),
        (x, y + altura - c),
        (x, y + c),
    ]


def _degrade(tamanho: tuple[int, int], topo: cores.Rgb, base: cores.Rgb) -> pygame.Surface:
    """Degradê vertical. Pequeno (1 px de largura) e esticado: rápido de criar."""
    largura, altura = tamanho
    faixa = pygame.Surface((1, max(1, altura)))

    for y in range(altura):
        t = y / max(1, altura - 1)
        faixa.set_at((0, y), [round(a + (b - a) * t) for a, b in zip(topo, base, strict=True)])

    return pygame.transform.scale(faixa, (max(1, largura), max(1, altura)))


def _recortar(imagem: pygame.Surface, pontos: list[tuple[float, float]]) -> pygame.Surface:
    """Deixa só o que está dentro do polígono (fora fica transparente)."""
    resultado = pygame.Surface(imagem.get_size(), pygame.SRCALPHA)
    resultado.blit(imagem, (0, 0))
    mascara = pygame.Surface(imagem.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(mascara, (255, 255, 255, 255), pontos)
    resultado.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return resultado


# ------------------------------------------------------------------------------------------------------------------
# Painel


def _superficie_painel(largura: int, altura: int) -> pygame.Surface:
    chave = ("painel", largura, altura)

    if chave in _cache:
        return _cache[chave]

    folga = 8  # espaço para a sombra e as presilhas
    superficie = pygame.Surface((largura + folga * 2, altura + folga * 2), pygame.SRCALPHA)
    x0 = y0 = folga

    # Sombra, moldura com borda clara e moldura interna escura.
    pygame.draw.polygon(superficie, (0, 0, 0, 90), _chanfrado(largura, altura, CHANFRO_PAINEL, x0 + 4, y0 + 6))
    pygame.draw.polygon(superficie, cores.MOLDURA_CLARA, _chanfrado(largura, altura, CHANFRO_PAINEL, x0, y0))
    pygame.draw.polygon(
        superficie, cores.MOLDURA, _chanfrado(largura - 4, altura - 4, CHANFRO_PAINEL - 1, x0 + 2, y0 + 2)
    )

    # Tela azul: degradê, linhas horizontais e um reflexo em diagonal no alto.
    margem = 9
    tela_l, tela_a = largura - margem * 2, altura - margem * 2
    tela = _degrade((tela_l, tela_a), cores.TELA_TOPO, cores.TELA_BASE)

    linhas = pygame.Surface((tela_l, tela_a), pygame.SRCALPHA)

    for y in range(0, tela_a, 4):
        pygame.draw.line(linhas, (0, 0, 0, 46), (0, y), (tela_l, y))
        pygame.draw.line(linhas, (255, 255, 255, 9), (0, y + 2), (tela_l, y + 2))

    tela.blit(linhas, (0, 0))
    reflexo = pygame.Surface((tela_l, tela_a), pygame.SRCALPHA)
    pygame.draw.polygon(
        reflexo, (255, 255, 255, 16), [(0, 0), (tela_l * 0.75, 0), (tela_l * 0.45, tela_a * 0.38), (0, tela_a * 0.38)]
    )
    tela.blit(reflexo, (0, 0))

    contorno = _chanfrado(tela_l, tela_a, CHANFRO_PAINEL - 6)
    tela = _recortar(tela, contorno)
    pygame.draw.polygon(tela, cores.TELA_BORDA, contorno, width=1)
    superficie.blit(tela, (x0 + margem, y0 + margem))

    # Presilhas amarelas nas laterais.
    for lado_x in (x0 - 4, x0 + largura - 2):
        for dy in (-22, 10):
            presilha = pygame.Rect(lado_x, y0 + altura // 2 + dy, 6, 12)
            pygame.draw.rect(superficie, cores.DESTAQUE, presilha, border_radius=2)
            pygame.draw.rect(superficie, cores.MOLDURA, presilha, width=1, border_radius=2)

    _cache[chave] = superficie
    return superficie


def desenhar_painel(
    superficie: pygame.Surface,
    retangulo: pygame.Rect,
    titulo: str | None = None,
    fonte: pygame.font.Font | None = None,
) -> pygame.Rect:
    """Moldura com tela azul. Com `titulo`, põe uma aba no alto. Devolve a área interna útil."""
    imagem = _superficie_painel(retangulo.width, retangulo.height)
    superficie.blit(imagem, (retangulo.x - 8, retangulo.y - 8))

    if titulo and fonte is not None:
        texto = fonte.render(titulo.upper(), True, cores.TEXTO_BOTAO)
        aba = pygame.Rect(0, 0, texto.get_width() + 44, 26)
        aba.midbottom = (retangulo.centerx, retangulo.y + 8)
        pontos = [(aba.x + 10, aba.y), (aba.right - 10, aba.y), (aba.right, aba.bottom), (aba.x, aba.bottom)]
        pygame.draw.polygon(superficie, cores.MOLDURA_CLARA, [(x, y - 2) for x, y in pontos])
        interna = [
            (aba.x + 12, aba.y + 1),
            (aba.right - 12, aba.y + 1),
            (aba.right - 3, aba.bottom),
            (aba.x + 3, aba.bottom),
        ]
        pygame.draw.polygon(superficie, cores.BOTAO_BASE, interna)
        for canto in (aba.x + 2, aba.right - 8):
            pygame.draw.rect(superficie, cores.DESTAQUE, (canto, aba.bottom - 6, 6, 6), border_radius=1)
        superficie.blit(texto, texto.get_rect(center=(aba.centerx, aba.centery + 1)))

    return retangulo.inflate(-28, -28)


# ------------------------------------------------------------------------------------------------------------------
# Botão


def _superficie_botao(largura: int, altura: int, estado: str) -> pygame.Surface:
    chave = ("botao", largura, altura, estado)

    if chave in _cache:
        return _cache[chave]

    topo, base, borda, _ = _ESTILO_BOTAO[estado]
    superficie = pygame.Surface((largura, altura + 4), pygame.SRCALPHA)
    afundado = 2 if estado == "pressionado" else 0

    # Base escura que aparece embaixo (dá volume); some quando o botão está pressionado.
    pygame.draw.polygon(superficie, cores.MOLDURA, _chanfrado(largura, altura, CHANFRO_BOTAO, 0, 3))
    contorno = _chanfrado(largura, altura, CHANFRO_BOTAO, 0, afundado)
    pygame.draw.polygon(superficie, cores.MOLDURA, contorno)

    corpo = _degrade((largura - 4, altura - 4), topo, base)
    brilho = pygame.Surface((largura - 4, (altura - 4) // 2), pygame.SRCALPHA)
    brilho.fill((255, 255, 255, 34 if estado != "pressionado" else 10))
    corpo.blit(brilho, (0, 0))
    forma = _chanfrado(largura - 4, altura - 4, CHANFRO_BOTAO - 2)
    corpo = _recortar(corpo, forma)
    pygame.draw.polygon(corpo, borda, forma, width=2)
    superficie.blit(corpo, (2, 2 + afundado))

    _cache[chave] = superficie
    return superficie


def estado_do_botao(retangulo: pygame.Rect, mouse: tuple[int, int] | None, apertado: bool, ativo: bool) -> str:
    if not ativo:
        return "desativado"
    if mouse is not None and retangulo.collidepoint(mouse):
        return "pressionado" if apertado else "hover"
    return "normal"


def desenhar_botao(
    superficie: pygame.Surface,
    retangulo: pygame.Rect,
    texto: str,
    fonte: pygame.font.Font,
    estado: str = "normal",
    dica: str | None = None,
    fonte_dica: pygame.font.Font | None = None,
) -> None:
    """Botão chanfrado com degradê. `dica` (a tecla de atalho) aparece pequena à esquerda do texto."""
    imagem = _superficie_botao(retangulo.width, retangulo.height, estado)
    superficie.blit(imagem, retangulo.topleft)
    cor_texto = _ESTILO_BOTAO[estado][3]
    afundado = 2 if estado == "pressionado" else 0
    centro_y = retangulo.centery + afundado
    rotulo = fonte.render(texto.upper(), True, cor_texto)

    if dica and fonte_dica is not None:
        imagem_dica = fonte_dica.render(dica.upper(), True, cor_texto)
        imagem_dica.set_alpha(170)
        total = imagem_dica.get_width() + 8 + rotulo.get_width()
        x = retangulo.centerx - total // 2
        superficie.blit(imagem_dica, imagem_dica.get_rect(midleft=(x, centro_y)))
        superficie.blit(rotulo, rotulo.get_rect(midleft=(x + imagem_dica.get_width() + 8, centro_y)))
    else:
        superficie.blit(rotulo, rotulo.get_rect(center=(retangulo.centerx, centro_y)))


# ------------------------------------------------------------------------------------------------------------------
# Abertura de tela


def desenhar_abertura(destino: pygame.Surface, tela_nova: pygame.Surface, progresso: float) -> None:
    """Abre a tela nova como um monitor ligando: uma linha cresce do centro e depois se abre na vertical."""
    largura, altura = tela_nova.get_size()
    destino.fill(cores.FUNDO)
    p = max(0.0, min(1.0, progresso))
    suave = 1 - (1 - p) ** 3

    if suave < 0.35:
        fracao_l, fracao_a = suave / 0.35, 0.0
    else:
        fracao_l, fracao_a = 1.0, (suave - 0.35) / 0.65

    janela = pygame.Rect(0, 0, max(2, int(largura * fracao_l)), max(4, int(altura * fracao_a)))
    janela.center = (largura // 2, altura // 2)
    destino.blit(tela_nova, janela, area=janela)

    # Faixa de luz ciano nas bordas da abertura e cantoneiras amarelas.
    brilho = int(200 * (1 - p))
    linha = pygame.Surface((janela.width, 3), pygame.SRCALPHA)
    linha.fill((*cores.PRINCIPAL, max(40, brilho)))
    destino.blit(linha, (janela.x, janela.y))
    destino.blit(linha, (janela.x, janela.bottom - 3))
    tamanho = 22

    for cx, cy, sx, sy in (
        (janela.left, janela.top, 1, 1),
        (janela.right - 1, janela.top, -1, 1),
        (janela.left, janela.bottom - 1, 1, -1),
        (janela.right - 1, janela.bottom - 1, -1, -1),
    ):
        pygame.draw.line(destino, cores.DESTAQUE, (cx, cy), (cx + sx * tamanho, cy), 4)
        pygame.draw.line(destino, cores.DESTAQUE, (cx, cy), (cx, cy + sy * min(tamanho, janela.height // 2)), 4)
