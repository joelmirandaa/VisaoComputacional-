import random

import pytest

from visaocubo.cubo import RESOLVIDO, EstadoCubo, embaralhar, validar
from visaocubo.cubo.validacao import ARESTAS, QUINAS


def _trocar(facelets: str, pares: list[tuple[int, int]]) -> str:
    lista = list(facelets)
    for a, b in pares:
        lista[a], lista[b] = lista[b], lista[a]
    return "".join(lista)


def test_rn002_aceita_embaralhamentos_reais() -> None:
    gerador = random.Random(11)
    for _ in range(300):
        assert validar(EstadoCubo().aplicar(embaralhar(25, gerador)).facelets).valido


def test_rn002_recusa_cor_com_10_adesivos() -> None:
    facelets = "R" + RESOLVIDO[1:]
    resultado = validar(facelets)
    assert not resultado.valido
    assert resultado.codigo == "contagem"


def test_rn002_recusa_quina_torcida() -> None:
    i, j, k = QUINAS[0]
    lista = list(RESOLVIDO)
    lista[i], lista[j], lista[k] = lista[j], lista[k], lista[i]
    assert validar("".join(lista)).codigo == "torcao"


def test_rn002_recusa_aresta_invertida() -> None:
    assert validar(_trocar(RESOLVIDO, [ARESTAS[0]])).codigo == "inversao"


def test_rn002_recusa_duas_arestas_trocadas() -> None:
    (a0, a1), (b0, b1) = ARESTAS[0], ARESTAS[1]
    # UR <-> UF mantendo a orientação.
    assert validar(_trocar(RESOLVIDO, [(a0, b0), (a1, b1)])).codigo == "paridade"


def test_rn002_recusa_quina_espelhada() -> None:
    i, j, _ = QUINAS[0]
    assert validar(_trocar(RESOLVIDO, [(i, j)])).codigo in {"quina", "contagem"}


@pytest.mark.parametrize("texto", ["", "X" * 54])
def test_formato_invalido(texto: str) -> None:
    assert validar(texto).codigo == "formato"
