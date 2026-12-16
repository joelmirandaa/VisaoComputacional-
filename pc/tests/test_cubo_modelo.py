import random

import pytest

from visaocubo.cubo import RESOLVIDO, EstadoCubo, Movimento, embaralhar, formatar_sequencia, ler_sequencia


@pytest.mark.parametrize("face", list("URFDLBxyz"))
def test_quatro_quartos_voltam_ao_inicio(face: str) -> None:
    estado = EstadoCubo().aplicar("R U F'")
    assert estado.aplicar([Movimento(face)] * 4) == estado


def test_sequencia_inversa_desfaz_embaralhamento() -> None:
    movimentos = embaralhar(30, random.Random(7))
    inversa = [m.inverso() for m in reversed(movimentos)]
    assert EstadoCubo().aplicar(movimentos).aplicar(inversa).facelets == RESOLVIDO


def test_sexy_move_seis_vezes_volta_ao_resolvido() -> None:
    assert EstadoCubo().aplicar("R U R' U' " * 6).esta_resolvido()


def test_rn001_movimento_r_leva_frente_para_cima() -> None:
    estado = EstadoCubo().aplicar("R")
    assert estado.face("U")[2::3] == "FFF"
    assert estado.face("F")[2::3] == "DDD"


def test_rotacao_x_mantem_cubo_resolvido() -> None:
    estado = EstadoCubo().aplicar("x y' z2")
    assert estado.esta_resolvido()
    assert estado.facelets != RESOLVIDO


def test_ler_e_formatar_movimentos() -> None:
    texto = "R U' F2 x'"
    assert formatar_sequencia(ler_sequencia(texto)) == texto


@pytest.mark.parametrize("texto", ["", "Q", "R3", "RR"])
def test_movimento_invalido(texto: str) -> None:
    with pytest.raises(ValueError):
        Movimento.ler(texto)


def test_estado_invalido_recusado() -> None:
    with pytest.raises(ValueError):
        EstadoCubo("U" * 53)


def test_embaralhar_nao_repete_face_seguida() -> None:
    movimentos = embaralhar(200, random.Random(3))
    assert all(a.face != b.face for a, b in zip(movimentos, movimentos[1:], strict=False))
