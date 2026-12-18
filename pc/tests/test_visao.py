import random

from auxiliares import foto_da_face

from visaocubo.cubo import FACES, EstadoCubo, embaralhar
from visaocubo.visao import (
    CORES_PADRAO_LAB,
    amostrar_face,
    calcular_celulas,
    classificar,
    classificar_face,
    referencias_parciais,
)


def _ler(estado: EstadoCubo, gerador: random.Random) -> str:
    amostras = {face: amostrar_face(foto_da_face(estado, face, gerador)) for face in FACES}
    return classificar(amostras)


def test_grade_tem_9_celulas_centralizadas() -> None:
    celulas = calcular_celulas(640, 480)
    assert len(celulas) == 9
    assert celulas[4].x + celulas[4].lado // 2 == 320


def test_rf008_le_cubo_resolvido() -> None:
    estado = EstadoCubo()
    assert _ler(estado, random.Random(1)) == estado.facelets


def test_rf008_le_50_embaralhamentos_sinteticos() -> None:
    gerador = random.Random(2)
    for _ in range(50):
        estado = EstadoCubo().aplicar(embaralhar(25, gerador))
        assert _ler(estado, gerador) == estado.facelets


def test_classificacao_respeita_9_por_cor() -> None:
    lido = _ler(EstadoCubo().aplicar("R U F"), random.Random(4))
    assert all(lido.count(face) == 9 for face in FACES)


def test_previa_usa_so_as_6_cores_padrao() -> None:
    estado = EstadoCubo().aplicar(embaralhar(25, random.Random(5)))
    amostra = amostrar_face(foto_da_face(estado, "F", random.Random(6)))
    letras = classificar_face(amostra, referencias_parciais({}, amostra, "F"))
    assert letras == estado.face("F")


def test_referencias_fixas_cobrem_as_6_cores() -> None:
    assert set(CORES_PADRAO_LAB) == set(FACES)
