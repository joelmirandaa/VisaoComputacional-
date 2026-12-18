"""Mascote do VisãoCubo: cabeça branca com visor preto e olhos ciano brilhando (RF-006).

Cada humor é uma expressão animada, desenhada só com formas simples para depois caber também no OLED.
"""

from __future__ import annotations

import math

import pygame

from visaocubo.interface import cores

HUMORES = (
    "aguardando",  # olhos abertos, piscando e olhando em volta
    "pensando",  # olhos de lado com um "?" flutuando
    "correndo",  # olhos determinados e linhas de velocidade
    "dificil",  # olhos apertados "> <" e uma gota de suor
    "facil",  # olhos felizes "^ ^"
    "erro",  # olhos em espiral, tontos
    "comemorando",  # olhos de coração, bochechas e pulinhos
    "sem_resposta",  # olhos fechados dormindo, com "z z z"
)

CAPACETE: cores.Rgb = cores.TEXTO
SOMBRA_CAPACETE: cores.Rgb = (203, 213, 225)
VISOR: cores.Rgb = (5, 7, 12)
OLHO: cores.Rgb = cores.PRINCIPAL
CORACAO: cores.Rgb = (244, 114, 182)

_INTERVALOS_PISCADA = (3.2, 4.6, 2.7, 5.1, 3.8)  # segundos entre piscadas, em ciclo
_DURACAO_PISCADA = 0.24
_fontes: dict[int, pygame.font.Font] = {}


def _fonte(tamanho: int) -> pygame.font.Font:
    if not _fontes:
        pygame.register_quit(_fontes.clear)  # fontes antigas não valem depois de pygame.quit()
    if tamanho not in _fontes:
        _fontes[tamanho] = pygame.font.Font(None, tamanho)
    return _fontes[tamanho]


def _abertura_olhos(tempo: float) -> float:
    """1 = olhos abertos, 0 = fechados."""
    t = tempo % sum(_INTERVALOS_PISCADA)

    for intervalo in _INTERVALOS_PISCADA:
        if t < intervalo:
            if t > intervalo - _DURACAO_PISCADA:
                fase = (t - (intervalo - _DURACAO_PISCADA)) / _DURACAO_PISCADA
                return abs(1 - 2 * fase)
            return 1.0
        t -= intervalo

    return 1.0


def _deslocamento(humor: str, tempo: float, tamanho: int) -> tuple[float, float]:
    """Movimento da cabeça inteira: pulinhos, tremidas, cochilo."""
    if humor == "comemorando":
        return 0.0, -abs(math.sin(tempo * 6)) * tamanho * 0.08
    if humor == "facil":
        return 0.0, -abs(math.sin(tempo * 3)) * tamanho * 0.03
    if humor == "correndo":
        return 0.0, math.sin(tempo * 14) * tamanho * 0.015
    if humor == "dificil":
        return math.sin(tempo * 40) * tamanho * 0.006, 0.0
    if humor == "erro":
        tremendo = (tempo % 2.0) < 0.4
        return (math.sin(tempo * 50) * tamanho * 0.02 if tremendo else 0.0), 0.0
    if humor == "sem_resposta":
        return 0.0, math.sin(tempo * 1.2) * tamanho * 0.015
    return 0.0, 0.0


def desenhar_rosto(superficie: pygame.Surface, centro: tuple[int, int], tamanho: int, tempo: float, humor: str) -> None:
    """Desenha o mascote com `tamanho` px de largura de cabeça. `humor` é um dos `HUMORES`."""
    if humor not in HUMORES:
        raise ValueError(f"Humor desconhecido: {humor!r}")

    dx, dy = _deslocamento(humor, tempo, tamanho)
    cx, cy = centro[0] + dx, centro[1] + dy

    # Corpinho por baixo da cabeça.
    corpo = pygame.Rect(0, 0, tamanho * 0.5, tamanho * 0.3)
    corpo.midtop = (centro[0], centro[1] + tamanho * 0.3)
    pygame.draw.rect(superficie, SOMBRA_CAPACETE, corpo, border_radius=int(tamanho * 0.1))
    pygame.draw.rect(
        superficie, CAPACETE, corpo.inflate(-tamanho * 0.04, -tamanho * 0.04), border_radius=int(tamanho * 0.09)
    )

    # Cabeça: sombra embaixo, capacete branco e visor preto.
    cabeca = pygame.Rect(0, 0, tamanho, tamanho * 0.78)
    cabeca.center = (round(cx), round(cy))
    raio = int(tamanho * 0.3)
    pygame.draw.rect(superficie, SOMBRA_CAPACETE, cabeca, border_radius=raio)
    pygame.draw.rect(
        superficie, CAPACETE, cabeca.inflate(-4, -tamanho * 0.05).move(0, -tamanho * 0.02), border_radius=raio
    )

    visor = pygame.Rect(0, 0, tamanho * 0.8, tamanho * 0.56)
    visor.center = (round(cx), round(cy - tamanho * 0.02))
    pygame.draw.rect(superficie, VISOR, visor, border_radius=int(tamanho * 0.22))

    # Olhos numa camada própria, com um brilho desfocado por baixo.
    camada = pygame.Surface(visor.size, pygame.SRCALPHA)
    camada.fill((*OLHO, 0))  # transparente, mas na cor do olho: o desfoque vira brilho ciano, não sombra
    _desenhar_expressao(camada, tamanho, tempo, humor)
    brilho = pygame.transform.gaussian_blur(camada, max(3, tamanho // 22))
    for _ in range(3):
        superficie.blit(brilho, visor)
    superficie.blit(camada, visor)

    # Reflexo discreto no canto do visor.
    reflexo = pygame.Rect(0, 0, tamanho * 0.12, tamanho * 0.03)
    reflexo.topleft = (visor.x + tamanho * 0.08, visor.y + tamanho * 0.05)
    pygame.draw.ellipse(superficie, (40, 48, 64), reflexo)


def _desenhar_expressao(camada: pygame.Surface, tamanho: int, tempo: float, humor: str) -> None:
    largura, altura = camada.get_size()
    meio_x, meio_y = largura / 2, altura / 2
    separacao = tamanho * 0.17
    espessura = max(3, round(tamanho * 0.035))
    olhos = [(meio_x - separacao, meio_y), (meio_x + separacao, meio_y)]

    if humor == "aguardando":
        olhar = _olhar_em_volta(tempo) * tamanho * 0.05
        abertura = _abertura_olhos(tempo)

        for ox, oy in olhos:
            _pilula(camada, (ox + olhar, oy), tamanho * 0.075, max(tamanho * 0.02, tamanho * 0.17 * abertura))

    elif humor == "pensando":
        for k, (ox, oy) in enumerate(olhos):
            subida = tamanho * 0.025 if k == 1 else 0.0
            _pilula(camada, (ox + tamanho * 0.03, oy - tamanho * 0.02 - subida), tamanho * 0.11, tamanho * 0.035)

        flutua = math.sin(tempo * 3) * tamanho * 0.015
        _texto(camada, "?", round(tamanho * 0.16), (largura * 0.86, altura * 0.24 + flutua))

    elif humor == "correndo":
        for k, (ox, oy) in enumerate(olhos):
            _pilula(camada, (ox + tamanho * 0.03, oy + tamanho * 0.01), tamanho * 0.08, tamanho * 0.13)
            # Corta o alto do olho em diagonal, descendo para o meio: cara de concentrado.
            interno = 1 if k == 0 else -1
            x_ext, x_int = (
                ox + tamanho * 0.03 - interno * tamanho * 0.07,
                ox + tamanho * 0.03 + interno * tamanho * 0.07,
            )
            topo = oy - tamanho * 0.09
            corte = [(x_ext, topo - 2), (x_int, topo - 2), (x_int, oy + tamanho * 0.005), (x_ext, oy - tamanho * 0.055)]
            pygame.draw.polygon(camada, (*OLHO, 0), corte)

        for k in range(3):
            fase = (tempo * 1.6 + k / 3) % 1.0
            x = largura * (0.1 - fase * 0.35)
            y = altura * (0.3 + 0.2 * k)
            pygame.draw.line(camada, (*OLHO, 140), (x, y), (x + tamanho * 0.08, y), max(2, espessura // 2))
    elif humor == "dificil":
        for k, (ox, oy) in enumerate(olhos):
            _divisa(camada, (ox, oy), tamanho * 0.055, "direita" if k == 0 else "esquerda", espessura)

        queda = (tempo * 0.8) % 1.0
        _gota(camada, (largura * 0.84, altura * (0.15 + 0.2 * queda)), tamanho * 0.03)

    elif humor == "facil":
        for ox, oy in olhos:
            _divisa(camada, (ox, oy), tamanho * 0.06, "cima", espessura)

    elif humor == "erro":
        for k, (ox, oy) in enumerate(olhos):
            _espiral(camada, (ox, oy), tamanho * 0.085, tempo * (5 if k == 0 else -5), max(2, espessura - 2))

    elif humor == "comemorando":
        pulso = 1 + 0.12 * math.sin(tempo * 8)

        for ox, oy in olhos:
            _coracao(camada, (ox, oy), tamanho * 0.075 * pulso)
            bochecha = pygame.Rect(0, 0, tamanho * 0.1, tamanho * 0.035)
            bochecha.center = (round(ox), round(oy + tamanho * 0.12))
            pygame.draw.ellipse(camada, (*CORACAO, 90), bochecha)

    elif humor == "sem_resposta":
        for ox, oy in olhos:
            arco = pygame.Rect(0, 0, tamanho * 0.13, tamanho * 0.08)
            arco.center = (round(ox), round(oy))
            pygame.draw.arc(camada, OLHO, arco, math.pi, 2 * math.pi, espessura)

        for k in range(3):
            fase = (tempo * 0.4 + k / 3) % 1.0
            alfa = int(255 * math.sin(fase * math.pi))
            tamanho_z = round(tamanho * (0.09 + 0.07 * fase))
            posicao = (largura * (0.72 + 0.12 * fase), altura * (0.45 - 0.3 * fase))
            _texto(camada, "z", tamanho_z, posicao, alfa)


def _olhar_em_volta(tempo: float) -> float:
    """-1 esquerda, 0 frente, 1 direita: de vez em quando o mascote olha para os lados."""
    t = tempo % 9.0

    if 3.0 < t < 4.2:
        return -1.0
    if 6.0 < t < 7.0:
        return 1.0
    return 0.0


def _pilula(camada: pygame.Surface, centro: tuple[float, float], largura: float, altura: float) -> None:
    retangulo = pygame.Rect(0, 0, largura, altura)
    retangulo.center = (round(centro[0]), round(centro[1]))
    pygame.draw.rect(camada, OLHO, retangulo, border_radius=round(min(largura, altura) * 0.45))


def _divisa(camada: pygame.Surface, centro: tuple[float, float], tamanho: float, ponta: str, espessura: int) -> None:
    """Olho em "^", ">" ou "<", com a ponta virada para `ponta`."""
    x, y = centro

    if ponta == "cima":
        pontos = [(x - tamanho, y + tamanho * 0.5), (x, y - tamanho * 0.5), (x + tamanho, y + tamanho * 0.5)]
    elif ponta == "direita":
        pontos = [
            (x - tamanho * 0.6, y - tamanho * 0.8),
            (x + tamanho * 0.6, y),
            (x - tamanho * 0.6, y + tamanho * 0.8),
        ]
    else:
        pontos = [
            (x + tamanho * 0.6, y - tamanho * 0.8),
            (x - tamanho * 0.6, y),
            (x + tamanho * 0.6, y + tamanho * 0.8),
        ]

    pygame.draw.lines(camada, OLHO, False, pontos, espessura)

    for ponto in pontos:
        pygame.draw.circle(camada, OLHO, ponto, espessura / 2)


def _espiral(camada: pygame.Surface, centro: tuple[float, float], raio: float, giro: float, espessura: int) -> None:
    voltas = 1.8
    pontos = []

    for i in range(60):
        fracao = i / 59
        angulo = giro + fracao * voltas * 2 * math.pi
        pontos.append((centro[0] + math.cos(angulo) * raio * fracao, centro[1] + math.sin(angulo) * raio * fracao))

    pygame.draw.lines(camada, OLHO, False, pontos, espessura)


def _coracao(camada: pygame.Surface, centro: tuple[float, float], tamanho: float) -> None:
    x, y = centro
    raio = tamanho * 0.52
    pygame.draw.circle(camada, CORACAO, (x - raio * 0.9, y - raio * 0.3), raio)
    pygame.draw.circle(camada, CORACAO, (x + raio * 0.9, y - raio * 0.3), raio)
    pygame.draw.polygon(
        camada,
        CORACAO,
        [(x - raio * 1.85, y - raio * 0.05), (x + raio * 1.85, y - raio * 0.05), (x, y + tamanho * 1.15)],
    )


def _gota(camada: pygame.Surface, centro: tuple[float, float], raio: float) -> None:
    x, y = centro
    pygame.draw.circle(camada, OLHO, (x, y), raio)
    pygame.draw.polygon(
        camada, OLHO, [(x - raio * 0.95, y - raio * 0.3), (x + raio * 0.95, y - raio * 0.3), (x, y - raio * 2.2)]
    )


def _texto(camada: pygame.Surface, texto: str, tamanho: int, centro: tuple[float, float], alfa: int = 255) -> None:
    imagem = _fonte(max(8, tamanho)).render(texto, True, OLHO)
    imagem.set_alpha(alfa)
    camada.blit(imagem, imagem.get_rect(center=(round(centro[0]), round(centro[1]))))
