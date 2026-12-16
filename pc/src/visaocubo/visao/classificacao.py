"""Classifica as 54 cores lidas nas 6 faces (RF-008, RF-009).

A referência de cada cor é o próprio centro de cada face, medido na mesma luz. Assim o sistema se calibra sozinho a
cada leitura, e funciona com qualquer esquema de cores do cubo. Cada adesivo vai para o centro mais parecido, com a
restrição de 9 adesivos por cor, o que corrige boa parte das confusões entre vermelho/laranja e branco/amarelo.
"""

from __future__ import annotations

import math

from visaocubo.cubo import FACES
from visaocubo.visao.grade import AmostraFace, CorLab

PESO_LUMINOSIDADE = 0.5  # o brilho varia com a luz e a inclinação; o tom (a, b) é mais confiável
ORDEM_DE_LEITURA = "FRBLUD"  # ordem amigável para quem segura o cubo; o estado continua na ordem URFDLB


def distancia(cor_a: CorLab, cor_b: CorLab) -> float:
    dl = (cor_a[0] - cor_b[0]) * PESO_LUMINOSIDADE
    return math.hypot(dl, cor_a[1] - cor_b[1], cor_a[2] - cor_b[2])


def classificar(amostras: dict[str, AmostraFace]) -> str:
    """Recebe as amostras por face (`URFDLB`) e devolve a string de 54 letras no formato do kociemba."""
    if set(amostras) != set(FACES):
        raise ValueError("É preciso ler as 6 faces antes de classificar.")

    cores = [cor for face in FACES for cor in amostras[face].lab]
    referencias = {face: amostras[face].lab[4] for face in FACES}
    resultado: list[str | None] = [None] * 54
    usados = dict.fromkeys(FACES, 0)

    for k, face in enumerate(FACES):
        resultado[9 * k + 4] = face
        usados[face] += 1

    pares = sorted(
        (distancia(cores[i], referencias[face]), i, face) for i in range(54) if resultado[i] is None for face in FACES
    )

    for _, i, face in pares:
        if resultado[i] is None and usados[face] < 9:
            resultado[i] = face
            usados[face] += 1

    return "".join(resultado)  # type: ignore[arg-type]
