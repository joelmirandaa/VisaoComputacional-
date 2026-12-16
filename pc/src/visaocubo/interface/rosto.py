"""Rostinho do robô: feliz piscando, comemorando ou confuso (RF-006)."""

from __future__ import annotations

import math

import pygame

from visaocubo.interface import cores

_INTERVALOS_PISCADA = (3.2, 4.6, 2.7, 5.1, 3.8)  # segundos entre piscadas, em ciclo
_DURACAO_PISCADA = 0.24


def _abertura_olhos(tempo: float) -> float:
    """1 = olhos abertos, 0 = fechados."""
    ciclo = sum(_INTERVALOS_PISCADA)
    t = tempo % ciclo

    for intervalo in _INTERVALOS_PISCADA:
        if t < intervalo:
            if t > intervalo - _DURACAO_PISCADA:
                fase = (t - (intervalo - _DURACAO_PISCADA)) / _DURACAO_PISCADA
                return abs(1 - 2 * fase)
            return 1.0
        t -= intervalo

    return 1.0


def desenhar_rosto(superficie: pygame.Surface, centro: tuple[int, int], tamanho: int, tempo: float, humor: str) -> None:
    """`humor`: "feliz", "comemorando" ou "confuso"."""
    cx, cy = centro

    if humor == "comemorando":
        cy -= int(abs(math.sin(tempo * 6)) * tamanho * 0.08)

    cabeca = pygame.Rect(0, 0, tamanho, int(tamanho * 0.78))
    cabeca.center = (cx, cy)
    pygame.draw.rect(superficie, cores.PAINEL, cabeca, border_radius=tamanho // 5)
    pygame.draw.rect(superficie, cores.PRINCIPAL, cabeca, width=4, border_radius=tamanho // 5)

    distancia_olhos = tamanho * 0.22
    altura_olhos = cy - tamanho * 0.08
    largura_olho = tamanho * 0.13
    altura_olho = tamanho * 0.22

    for lado in (-1, 1):
        ox = cx + lado * distancia_olhos

        if humor == "comemorando":
            pontos = [
                (ox - largura_olho * 0.7, altura_olhos + altura_olho * 0.15),
                (ox, altura_olhos - altura_olho * 0.3),
                (ox + largura_olho * 0.7, altura_olhos + altura_olho * 0.15),
            ]
            pygame.draw.lines(superficie, cores.PRINCIPAL, False, pontos, max(4, tamanho // 28))
            continue

        abertura = _abertura_olhos(tempo + (0.6 if humor == "confuso" and lado > 0 else 0.0))
        altura = max(tamanho * 0.025, altura_olho * abertura)

        if humor == "confuso" and lado > 0:
            altura *= 0.6

        olho = pygame.Rect(0, 0, largura_olho, altura)
        olho.center = (ox, altura_olhos)
        pygame.draw.ellipse(superficie, cores.PRINCIPAL, olho)

    boca = pygame.Rect(0, 0, tamanho * 0.34, tamanho * 0.16)
    boca.center = (cx, cy + tamanho * 0.17)
    espessura = max(3, tamanho // 40)

    if humor == "confuso":
        pygame.draw.line(
            superficie, cores.PRINCIPAL, (boca.left, boca.centery), (boca.right, boca.centery - 6), espessura
        )
    else:
        pygame.draw.arc(superficie, cores.PRINCIPAL, boca.inflate(0, boca.height), math.pi, 2 * math.pi, espessura)
        if humor == "comemorando":
            for lado in (-1, 1):
                pygame.draw.circle(
                    superficie,
                    (244, 114, 182),
                    (int(cx + lado * tamanho * 0.33), int(cy + tamanho * 0.1)),
                    tamanho // 16,
                )
