from visaocubo.cubo import FACES, Movimento
from visaocubo.interface.guia import descrever


def test_descreve_os_18_movimentos() -> None:
    for face in FACES:
        for quartos in (1, 2, 3):
            instrucao = descrever(Movimento(face, quartos))
            assert instrucao.acao.startswith("Gire ")


def test_sentidos_do_ponto_de_vista_de_quem_segura() -> None:
    assert descrever(Movimento.ler("R")).acao == "Gire a DIREITA para cima"
    assert descrever(Movimento.ler("R'")).acao == "Gire a DIREITA para baixo"
    assert descrever(Movimento.ler("U")).acao == "Gire o TOPO para a esquerda"
    assert descrever(Movimento.ler("L")).acao == "Gire a ESQUERDA para baixo"
    assert descrever(Movimento.ler("D")).acao == "Gire a BASE para a direita"
    assert descrever(Movimento.ler("F2")).acao == "Gire a FRENTE meia volta"
