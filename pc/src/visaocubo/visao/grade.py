"""Grade-guia 3x3 no centro da imagem e amostragem da cor de cada quadradinho (RF-008).

O usuário (e depois o robô) encaixa a face do cubo na grade desenhada na tela. Amostrar uma região fixa é mais
confiável que procurar o cubo na imagem, e no robô a posição do cubo será sempre a mesma.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

FRACAO_DA_GRADE = 0.6  # lado da grade em relação ao menor lado da imagem
FRACAO_DA_AMOSTRA = 0.4  # lado da região amostrada em relação ao lado de cada célula

CorLab = tuple[float, float, float]
CorRgb = tuple[int, int, int]


@dataclass(frozen=True)
class Celula:
    x: int
    y: int
    lado: int

    def regiao_amostra(self) -> tuple[int, int, int, int]:
        """x0, y0, x1, y1 da região central usada para medir a cor."""
        margem = round(self.lado * (1 - FRACAO_DA_AMOSTRA) / 2)
        return (self.x + margem, self.y + margem, self.x + self.lado - margem, self.y + self.lado - margem)


@dataclass(frozen=True)
class AmostraFace:
    """As 9 cores medidas em uma face, em Lab (para classificar) e RGB (para mostrar)."""

    lab: tuple[CorLab, ...]
    rgb: tuple[CorRgb, ...]


def calcular_celulas(largura: int, altura: int) -> list[Celula]:
    """As 9 células da grade, linha a linha, do canto superior esquerdo ao inferior direito."""
    lado_grade = int(min(largura, altura) * FRACAO_DA_GRADE)
    lado = lado_grade // 3
    x0 = (largura - lado * 3) // 2
    y0 = (altura - lado * 3) // 2
    return [Celula(x0 + col * lado, y0 + lin * lado, lado) for lin in range(3) for col in range(3)]


def amostrar_face(imagem_bgr: np.ndarray) -> AmostraFace:
    """Mede a cor mediana do centro de cada célula. A mediana ignora reflexos e bordas pretas."""
    altura, largura = imagem_bgr.shape[:2]
    lab_imagem = cv2.cvtColor(imagem_bgr.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
    labs, rgbs = [], []

    for celula in calcular_celulas(largura, altura):
        x0, y0, x1, y1 = celula.regiao_amostra()
        lab = np.median(lab_imagem[y0:y1, x0:x1].reshape(-1, 3), axis=0)
        bgr = np.median(imagem_bgr[y0:y1, x0:x1].reshape(-1, 3), axis=0)
        labs.append((float(lab[0]), float(lab[1]), float(lab[2])))
        rgbs.append((int(bgr[2]), int(bgr[1]), int(bgr[0])))

    return AmostraFace(tuple(labs), tuple(rgbs))
