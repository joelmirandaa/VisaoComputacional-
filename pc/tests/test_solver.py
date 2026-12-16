import random

import pytest

from visaocubo.cubo import RESOLVIDO, EstadoCubo, embaralhar
from visaocubo.solver import CuboInvalidoError, resolver


def test_solucao_resolve_100_embaralhamentos() -> None:
    gerador = random.Random(5)
    for _ in range(100):
        estado = EstadoCubo().aplicar(embaralhar(25, gerador))
        solucao = resolver(estado)
        assert estado.aplicar(solucao.movimentos).facelets == RESOLVIDO
        assert solucao.quantidade <= 22  # RNF-002


def test_cubo_resolvido_tem_solucao_vazia() -> None:
    assert resolver(EstadoCubo()).quantidade == 0


def test_estado_invalido_lanca_erro_com_motivo() -> None:
    with pytest.raises(CuboInvalidoError, match="adesivos"):
        resolver(EstadoCubo("R" + RESOLVIDO[1:]))


def test_rnf001_calculo_rapido() -> None:
    solucao = resolver(EstadoCubo().aplicar(embaralhar(25, random.Random(9))))
    assert solucao.tempo_calculo_s < 2.0
