"""Acesso à webcam com OpenCV."""

from __future__ import annotations

import cv2
import numpy as np


class Camera:
    """Webcam aberta sob demanda. `ler()` devolve a imagem BGR ou None se a câmera falhar."""

    def __init__(self, indice: int = 0, largura: int = 640, altura: int = 480) -> None:
        self.indice = indice
        self.largura = largura
        self.altura = altura
        self._captura: cv2.VideoCapture | None = None

    def abrir(self) -> bool:
        if self._captura is not None and self._captura.isOpened():
            return True

        captura = cv2.VideoCapture(self.indice)

        if not captura.isOpened():
            captura.release()
            return False

        captura.set(cv2.CAP_PROP_FRAME_WIDTH, self.largura)
        captura.set(cv2.CAP_PROP_FRAME_HEIGHT, self.altura)
        self._captura = captura
        return True

    def ler(self) -> np.ndarray | None:
        if self._captura is None:
            return None

        ok, imagem = self._captura.read()
        return imagem if ok else None

    def fechar(self) -> None:
        if self._captura is not None:
            self._captura.release()
            self._captura = None
