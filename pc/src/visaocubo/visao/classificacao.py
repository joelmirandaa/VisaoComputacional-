"""Classifica as 54 cores lidas nas 6 faces (RF-008, RF-009).

A referência de cada cor é o próprio centro de cada face, medido na mesma luz. Assim o sistema se calibra sozinho a
cada leitura, e funciona com qualquer esquema de cores do cubo. Cada adesivo vai para o centro mais parecido, com a
restrição de 9 adesivos por cor, o que corrige boa parte das confusões entre branco/amarelo. A face L do cubo é
preta (no lugar da laranja) para não confundir com o vermelho.
"""

from __future__ import annotations

import math

from visaocubo.cubo import FACES
from visaocubo.visao.grade import AmostraFace, CorLab

# Referências fixas (Lab) das 6 cores do cubo numa webcam comum. Só valem até a face daquela cor ser capturada:
# depois o centro medido na luz real passa a ser a referência.
CORES_PADRAO_LAB: dict[str, CorLab] = {
    "U": (90.5, 0.2, 1.7),  # branco
    "R": (41.7, 59.4, 34.9),  # vermelho
    "F": (59.6, -53.9, 34.2),  # verde
    "D": (81.6, -9.1, 76.0),  # amarelo
    "L": (14.0, 1.5, 0.5),  # preto (no lugar do laranja)
    "B": (36.8, 13.4, -51.2),  # azul
}

PESO_LUMINOSIDADE = 0.5  # o brilho varia com a luz e a inclinação; o tom (a, b) é mais confiável
ORDEM_DE_LEITURA = "FRBLUD"  # ordem amigável para quem segura o cubo; o estado continua na ordem URFDLB


def distancia(cor_a: CorLab, cor_b: CorLab) -> float:
    dl = (cor_a[0] - cor_b[0]) * PESO_LUMINOSIDADE
    return math.hypot(dl, cor_a[1] - cor_b[1], cor_a[2] - cor_b[2])


def referencias_parciais(
    amostras: dict[str, AmostraFace], face_atual: AmostraFace | None = None, letra_atual: str | None = None
) -> dict[str, CorLab]:
    """Referências para a pré-visualização: as fixas, trocadas pelos centros já medidos (inclusive o da face atual)."""
    referencias = dict(CORES_PADRAO_LAB)
    referencias.update({face: amostra.lab[4] for face, amostra in amostras.items()})

    if face_atual is not None and letra_atual is not None:
        referencias[letra_atual] = face_atual.lab[4]

    return referencias


def classificar_face(amostra: AmostraFace, referencias: dict[str, CorLab]) -> str:
    """As 9 letras de uma face, cada adesivo na cor padrão mais próxima (usado na pré-visualização)."""
    return "".join(min(referencias, key=lambda face: distancia(cor, referencias[face])) for cor in amostra.lab)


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
