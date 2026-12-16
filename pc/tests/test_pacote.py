"""Teste de fumaça: o pacote está instalado e com versão definida."""

import visaocubo


def test_pacote_tem_versao() -> None:
    assert visaocubo.__version__ == "0.1.0"
