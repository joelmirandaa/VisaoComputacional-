"""Gera fotos sintéticas das faces do cubo para testar a visão sem câmera."""

from __future__ import annotations

import random

import numpy as np

from visaocubo.cubo import EstadoCubo
from visaocubo.visao import calcular_celulas

# Cores BGR parecidas com as de uma webcam comum.
CORES_BGR = {
    "U": (225, 228, 230),
    "R": (45, 35, 190),
    "F": (80, 165, 25),
    "D": (40, 205, 225),
    "L": (25, 115, 245),
    "B": (170, 85, 15),
}


def foto_da_face(estado: EstadoCubo, face: str, gerador: random.Random, largura=640, altura=480) -> np.ndarray:
    """Imagem com a face encaixada na grade, brilho variando por face e ruído por pixel."""
    imagem = np.full((altura, largura, 3), 40, dtype=np.float32)
    brilho = gerador.uniform(0.8, 1.1)
    letras = estado.face(face)

    for celula, letra in zip(calcular_celulas(largura, altura), letras, strict=True):
        margem = celula.lado // 12
        cor = np.array(CORES_BGR[letra], dtype=np.float32) * brilho * gerador.uniform(0.95, 1.05)
        y0, y1 = celula.y + margem, celula.y + celula.lado - margem
        x0, x1 = celula.x + margem, celula.x + celula.lado - margem
        imagem[y0:y1, x0:x1] = cor

    ruido = np.random.default_rng(gerador.randrange(10**6)).normal(0, 8, imagem.shape)
    return np.clip(imagem + ruido, 0, 255).astype(np.uint8)
