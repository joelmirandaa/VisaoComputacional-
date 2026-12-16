"""Roteiro de leitura das 6 faces: qual face mostrar e qual face deve ficar no alto da imagem.

A orientação segue o layout do kociemba: as faces laterais com U em cima, U com B em cima e D com F em cima.
Assim a imagem da câmera já fica na mesma ordem dos 9 facelets da face.
"""

from __future__ import annotations

from dataclasses import dataclass

from visaocubo.visao.classificacao import ORDEM_DE_LEITURA


@dataclass(frozen=True)
class PassoLeitura:
    face: str
    face_em_cima: str
    dica: str


_EM_CIMA = {"F": "U", "R": "U", "B": "U", "L": "U", "U": "B", "D": "F"}
_DICAS = {
    "F": "Segure o cubo com o branco em cima e o verde virado para a câmera.",
    "R": "Gire o cubo para a esquerda: agora o vermelho fica de frente.",
    "B": "Gire de novo para a esquerda: azul de frente.",
    "L": "Mais uma vez para a esquerda: laranja de frente.",
    "U": "Volte ao verde de frente e incline o cubo para mostrar o topo (branco). O azul fica no alto.",
    "D": "Volte ao verde de frente e incline para o outro lado, mostrando a base (amarelo). O verde fica no alto.",
}

PASSOS_DE_LEITURA = tuple(PassoLeitura(face, _EM_CIMA[face], _DICAS[face]) for face in ORDEM_DE_LEITURA)
