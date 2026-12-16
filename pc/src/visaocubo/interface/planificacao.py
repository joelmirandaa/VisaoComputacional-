"""Planificação em cruz com as 6 faces (RF-003) e clique para corrigir uma cor (RF-011)."""

from __future__ import annotations

import pygame

from visaocubo.cubo import FACES
from visaocubo.interface import cores

# Posição de cada face na cruz, em unidades de face (coluna, linha).
_POSICOES = {"U": (1, 0), "L": (0, 1), "F": (1, 1), "R": (2, 1), "B": (3, 1), "D": (1, 2)}


class Planificacao:
    def __init__(self, x: int, y: int, lado_adesivo: int) -> None:
        self.x = x
        self.y = y
        self.lado = lado_adesivo

    @property
    def largura(self) -> int:
        return self.lado * 12

    @property
    def altura(self) -> int:
        return self.lado * 9

    def retangulo_adesivo(self, indice: int) -> pygame.Rect:
        face = FACES[indice // 9]
        lin, col = divmod(indice % 9, 3)
        coluna_face, linha_face = _POSICOES[face]
        return pygame.Rect(
            self.x + (coluna_face * 3 + col) * self.lado,
            self.y + (linha_face * 3 + lin) * self.lado,
            self.lado,
            self.lado,
        )

    def indice_em(self, posicao: tuple[int, int]) -> int | None:
        for indice in range(54):
            if self.retangulo_adesivo(indice).collidepoint(posicao):
                return indice
        return None

    def desenhar(
        self,
        superficie: pygame.Surface,
        facelets: str,
        fonte_letras: pygame.font.Font | None = None,
        destacar: set[int] | None = None,
        cores_cubo: dict[str, cores.Rgb] | None = None,
    ) -> None:
        """Desenha as 54 cores. Com `fonte_letras`, escreve a letra da face por cima (acessibilidade)."""
        cores_cubo = cores_cubo or cores.CORES_CUBO
        destacar = destacar or set()

        for indice, letra in enumerate(facelets):
            retangulo = self.retangulo_adesivo(indice)
            pygame.draw.rect(superficie, cores.BORDA, retangulo)
            pygame.draw.rect(superficie, cores_cubo[letra], retangulo.inflate(-3, -3), border_radius=3)

            if indice in destacar:
                pygame.draw.rect(superficie, cores.DESTAQUE, retangulo.inflate(2, 2), width=3, border_radius=4)

            if fonte_letras is not None:
                texto = fonte_letras.render(letra, True, (20, 20, 20) if letra in "UD" else (250, 250, 250))
                superficie.blit(texto, texto.get_rect(center=retangulo.center))
