"""Captura da webcam, grade-guia 3x3 e classificação das cores (RF-008, RF-009)."""

from visaocubo.visao.camera import Camera
from visaocubo.visao.classificacao import (
    CORES_PADRAO_LAB,
    ORDEM_DE_LEITURA,
    classificar,
    classificar_face,
    referencias_parciais,
)
from visaocubo.visao.grade import AmostraFace, amostrar_face, calcular_celulas
from visaocubo.visao.leitura import PASSOS_DE_LEITURA, PassoLeitura

__all__ = [
    "CORES_PADRAO_LAB",
    "ORDEM_DE_LEITURA",
    "PASSOS_DE_LEITURA",
    "AmostraFace",
    "Camera",
    "PassoLeitura",
    "amostrar_face",
    "calcular_celulas",
    "classificar",
    "classificar_face",
    "referencias_parciais",
]
