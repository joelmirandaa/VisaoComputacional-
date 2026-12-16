"""Percorre as telas sem janela (SDL dummy) para garantir que nada quebra ao desenhar."""

import pygame
import pytest

from visaocubo.config import Config
from visaocubo.cubo import EstadoCubo, ler_sequencia
from visaocubo.interface.app import App
from visaocubo.interface.componentes import AnimadorCubo
from visaocubo.interface.telas import TelaCubo, TelaResultado, TelaRosto, TelaSolucao


@pytest.fixture
def app(tmp_path):
    aplicacao = App(Config(camera_indice=99, sessoes_pasta=tmp_path))
    yield aplicacao
    pygame.quit()


def _tecla(tecla: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=tecla)


def _rodar(app: App, segundos: float, eventos=()) -> None:
    app.quadro(1 / 60, list(eventos))
    for _ in range(int(segundos * 60)):
        app.quadro(1 / 60, [])


def _rodar_ate(app: App, condicao, limite_s: float = 20.0) -> None:
    for _ in range(int(limite_s * 60)):
        if condicao():
            return
        app.quadro(1 / 60, [])
    raise AssertionError("A tela esperada não apareceu a tempo.")


def test_fluxo_simulador_completo(app: App, tmp_path) -> None:
    _rodar(app, 0.2, [_tecla(pygame.K_s)])
    assert isinstance(app.tela, TelaCubo)

    _rodar(app, 4.0, [_tecla(pygame.K_e)])
    assert not app.estado.esta_resolvido()

    _rodar(app, 0.1, [_tecla(pygame.K_RETURN)])
    assert isinstance(app.tela, TelaSolucao)

    _rodar(app, 0.1, [_tecla(pygame.K_EQUALS), _tecla(pygame.K_EQUALS)])  # acelera a animação
    _rodar_ate(app, lambda: isinstance(app.tela, TelaResultado))
    assert app.estado.esta_resolvido()
    assert list(tmp_path.glob("*.json"))

    _rodar(app, 0.1, [_tecla(pygame.K_SPACE)])
    assert isinstance(app.tela, TelaRosto)
    assert app.tela.humor == "comemorando"
    _rodar_ate(app, lambda: isinstance(app.tela, TelaRosto) and app.tela.humor == "feliz")


def test_camera_inexistente_mostra_aviso(app: App) -> None:
    _rodar(app, 0.2, [_tecla(pygame.K_SPACE)])
    assert not app.tela.camera_ok
    _rodar(app, 0.1, [_tecla(pygame.K_s)])
    assert isinstance(app.tela, TelaCubo)


def test_rf011_clique_troca_cor(app: App) -> None:
    app.ir_para(TelaCubo(app))
    tela = app.tela
    tela.corrigir_cor(0)
    assert app.estado.facelets[0] == "R"
    tela.corrigir_cor(4)
    assert app.estado.facelets[4] == "U"


def test_animador_sem_movimentos_ja_terminou() -> None:
    assert AnimadorCubo(EstadoCubo(), [], 0.1).terminou


def test_animador_aplica_movimentos() -> None:
    animador = AnimadorCubo(EstadoCubo(), ler_sequencia("R U"), 0.1)
    for _ in range(30):
        animador.atualizar(0.01)
    assert animador.estado == EstadoCubo().aplicar("R U")


def test_mensagem_de_validacao_usa_nome_da_cor(app: App) -> None:
    app.ir_para(TelaCubo(app))
    app.tela.corrigir_cor(0)
    app.tela.resolver()
    assert app.tela.mensagem == "Achei 8 adesivos brancos (deveriam ser 9)."
