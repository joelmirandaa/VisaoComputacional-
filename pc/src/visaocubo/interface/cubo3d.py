"""Vista 3D do cubo desenhada com polígonos (algoritmo do pintor) e animação de camadas (RF-003, RF-005)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import pygame

from visaocubo.cubo import FACELETS, Movimento
from visaocubo.interface import cores

Ponto = tuple[float, float, float]

_TAMANHO_ADESIVO = 0.43
_CUBINHOS = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
_DIRECOES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def _eixos_do_plano(normal: tuple[int, int, int]) -> tuple[Ponto, Ponto]:
    eixo = next(k for k in range(3) if normal[k] != 0)
    outros = [k for k in range(3) if k != eixo]
    u = tuple(1.0 if k == outros[0] else 0.0 for k in range(3))
    v = tuple(1.0 if k == outros[1] else 0.0 for k in range(3))
    return u, v  # type: ignore[return-value]


def _quadrado(centro: Ponto, normal: tuple[int, int, int], meio_lado: float) -> list[Ponto]:
    u, v = _eixos_do_plano(normal)
    sinais = ((1, 1), (1, -1), (-1, -1), (-1, 1))
    return [tuple(centro[k] + a * meio_lado * u[k] + b * meio_lado * v[k] for k in range(3)) for a, b in sinais]


def _girar(ponto: Ponto, eixo: int, angulo: float) -> Ponto:
    """Rotação anti-horária (mão direita) em radianos."""
    c, s = math.cos(angulo), math.sin(angulo)
    x, y, z = ponto

    if eixo == 0:
        return (x, y * c - z * s, y * s + z * c)
    if eixo == 1:
        return (x * c + z * s, y, -x * s + z * c)
    return (x * c - y * s, x * s + y * c, z)


@dataclass
class _Poligono:
    pontos: list[Ponto]
    normal: Ponto
    cor: cores.Rgb
    cubinho: tuple[int, int, int]


def _montar_geometria() -> tuple[list[_Poligono], list[tuple[int, _Poligono]]]:
    corpos = []

    for cubinho in _CUBINHOS:
        for direcao in _DIRECOES:
            centro = tuple(cubinho[k] + 0.5 * direcao[k] for k in range(3))
            corpos.append(_Poligono(_quadrado(centro, direcao, 0.5), direcao, (12, 12, 14), cubinho))

    adesivos = []

    for facelet in FACELETS:
        centro = tuple(facelet.posicao[k] + 0.505 * facelet.normal[k] for k in range(3))
        poligono = _Poligono(
            _quadrado(centro, facelet.normal, _TAMANHO_ADESIVO), facelet.normal, (0, 0, 0), facelet.posicao
        )
        adesivos.append((facelet.indice, poligono))

    return corpos, adesivos


class Vista3D:
    """Câmera ortográfica que gira em torno do cubo. Arraste com o mouse para girar a vista."""

    def __init__(self) -> None:
        self.guinada = math.radians(-35)
        self.inclinacao = math.radians(28)
        self._corpos, self._adesivos = _montar_geometria()

    def girar_vista(self, dx: float, dy: float) -> None:
        self.guinada += dx
        self.inclinacao = max(-1.4, min(1.4, self.inclinacao + dy))

    def reiniciar_vista(self) -> None:
        self.guinada = math.radians(-35)
        self.inclinacao = math.radians(28)

    def _transformar(self, ponto: Ponto) -> Ponto:
        return _girar(_girar(ponto, 1, self.guinada), 0, self.inclinacao)

    def desenhar(
        self,
        superficie: pygame.Surface,
        facelets: str,
        centro: tuple[int, int],
        tamanho: float,
        animacao: tuple[Movimento, float] | None = None,
        cores_cubo: dict[str, cores.Rgb] | None = None,
    ) -> None:
        """Desenha o estado; `animacao` = (movimento em andamento, progresso de 0 a 1)."""
        cores_cubo = cores_cubo or cores.CORES_CUBO
        escala = tamanho / 3.6
        eixo_animado, camadas, angulo = None, None, 0.0

        if animacao is not None:
            movimento, progresso = animacao
            eixo_animado, camadas, quartos = movimento.eixo_e_camadas()
            quartos = quartos - 4 if quartos == 3 else quartos
            suave = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, progresso)))
            angulo = quartos * math.pi / 2 * suave

        def preparar(poligono: _Poligono, cor: cores.Rgb, prioridade: float):
            pontos, normal = poligono.pontos, poligono.normal

            if eixo_animado is not None and (camadas is None or poligono.cubinho[eixo_animado] in camadas):
                pontos = [_girar(p, eixo_animado, angulo) for p in pontos]
                normal = _girar(normal, eixo_animado, angulo)

            normal_vista = self._transformar(normal)

            if normal_vista[2] <= 0.01:
                return None

            projetados = [self._transformar(p) for p in pontos]
            profundidade = sum(p[2] for p in projetados) / 4 + prioridade
            tela = [(centro[0] + p[0] * escala, centro[1] - p[1] * escala) for p in projetados]
            luz = 0.62 + 0.38 * normal_vista[2]
            return profundidade, tela, cores.escurecer(cor, luz)

        desenhos = []

        for poligono in self._corpos:
            item = preparar(poligono, poligono.cor, 0.0)
            if item:
                desenhos.append(item)

        for indice, poligono in self._adesivos:
            item = preparar(poligono, cores_cubo[facelets[indice]], 0.002)
            if item:
                desenhos.append(item)

        desenhos.sort(key=lambda d: d[0])

        for _, tela, cor in desenhos:
            pygame.draw.polygon(superficie, cor, tela)
