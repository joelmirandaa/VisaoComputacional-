"""Percorre as telas sem janela (SDL dummy) para garantir que nada quebra ao desenhar."""

import random

import pygame
import pytest
from auxiliares import foto_da_face

from visaocubo.config import Config
from visaocubo.cubo import EstadoCubo, embaralhar, ler_sequencia
from visaocubo.interface import cores
from visaocubo.interface.app import App
from visaocubo.interface.componentes import AnimadorCubo
from visaocubo.interface.rosto import HUMORES, desenhar_rosto
from visaocubo.interface.telas import (
    TelaCubo,
    TelaGuiada,
    TelaLeitura,
    TelaPensando,
    TelaResultado,
    TelaRosto,
    TelaSolucao,
    humor_do_mascote,
)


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
    assert isinstance(app.tela, TelaPensando)
    assert app.tela.solucao is not None
    _rodar_ate(app, lambda: isinstance(app.tela, TelaSolucao))

    _rodar(app, 0.1, [_tecla(pygame.K_EQUALS), _tecla(pygame.K_EQUALS)])  # acelera a animação
    _rodar_ate(app, lambda: isinstance(app.tela, TelaResultado))
    assert app.estado.esta_resolvido()
    assert list(tmp_path.glob("*.json"))

    _rodar(app, 0.1, [_tecla(pygame.K_SPACE)])
    assert isinstance(app.tela, TelaRosto)
    assert app.tela.humor == "comemorando"
    _rodar_ate(app, lambda: isinstance(app.tela, TelaRosto) and app.tela.humor == "aguardando")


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


class _CameraFalsa:
    """Devolve a foto sintética da face que a tela de leitura está pedindo."""

    indice = 0

    def __init__(self, estado: EstadoCubo) -> None:
        self.estado = estado
        self.tela: TelaLeitura | None = None
        self.gerador = random.Random(7)

    def abrir(self) -> bool:
        return True

    def ler(self):
        face = "FRBLUD"[min(self.tela.passo, 5)]
        return foto_da_face(self.estado, face, self.gerador)

    def fechar(self) -> None:
        pass


def test_leitura_mostra_imagem_espelhada_e_cores_padrao(app: App) -> None:
    estado = EstadoCubo().aplicar(embaralhar(25, random.Random(8)))
    camera = _CameraFalsa(estado)
    app.camera = camera
    tela = TelaLeitura(app)
    camera.tela = tela
    app.ir_para(tela)
    _rodar(app, 0.1)

    # A pré-visualização só usa as 6 cores padrão, com cada linha invertida (espelho).
    face = estado.face("F")
    espelho = "".join(face[lin * 3 : lin * 3 + 3][::-1] for lin in range(3))
    assert tela._cores_atuais() == tuple(cores.CORES_CUBO[c] for c in espelho)

    for _ in range(6):
        _rodar(app, 0.05, [_tecla(pygame.K_SPACE)])

    assert app.estado.facelets == estado.facelets


def test_resolucao_guiada_ate_o_fim(app: App) -> None:
    app.estado = EstadoCubo().aplicar(ler_sequencia("R U R' U' F2 D L' B"))
    app.ir_para(TelaCubo(app))
    _rodar(app, 0.1, [_tecla(pygame.K_g)])
    _rodar_ate(app, lambda: isinstance(app.tela, TelaGuiada))
    tela = app.tela
    assert not tela.comecou

    _rodar(app, 0.1, [_tecla(pygame.K_SPACE)])  # começar
    _rodar(app, 0.5, [_tecla(pygame.K_SPACE)])  # primeiro movimento feito
    assert tela.indice == 1
    _rodar(app, 0.1, [_tecla(pygame.K_BACKSPACE)])  # voltar desfaz
    assert tela.indice == 0

    for _ in range(tela.total):
        _rodar(app, 0.05, [_tecla(pygame.K_SPACE)])

    assert isinstance(app.tela, TelaResultado)
    assert app.estado.esta_resolvido()
    assert app.sessao is not None and app.sessao.modo == "guiado"


def test_pensando_diz_se_e_facil(app: App) -> None:
    app.estado = EstadoCubo().aplicar(ler_sequencia("R U"))
    app.ir_para(TelaPensando(app))
    _rodar(app, 0.1)
    assert app.tela.facil


def test_mascote_cochila_sem_resposta(app: App) -> None:
    app.ultima_acao = app.tempo - 31.0  # 31 s sem tecla nem mouse
    assert app.ocioso
    assert humor_do_mascote(app, "aguardando") == "sem_resposta"
    assert humor_do_mascote(app, "correndo") == "correndo"
    _rodar(app, 0.1, [_tecla(pygame.K_LSHIFT)])
    assert not app.ocioso


@pytest.mark.parametrize("humor", HUMORES)
def test_todos_os_humores_desenham(app: App, humor: str) -> None:
    superficie = pygame.Surface((300, 300))
    desenhar_rosto(superficie, (150, 140), 160, 1.3, humor)
    assert superficie.get_at((150, 85))[:3] != (0, 0, 0)  # capacete branco desenhado


def _clicar(app: App, tecla: int) -> None:
    retangulo = next(r for r, t in app.botoes if t == tecla)
    app.quadro(1 / 60, [pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=retangulo.center)])


def test_clicar_no_botao_vale_a_tecla(app: App) -> None:
    app.estado = EstadoCubo().aplicar(ler_sequencia("R U F"))
    app.ir_para(TelaCubo(app))
    _rodar(app, 0.1)
    _clicar(app, pygame.K_g)
    assert isinstance(app.tela, TelaPensando)
    assert app.tela.guiado


def test_botao_desativado_nao_e_clicavel(app: App) -> None:
    app.ir_para(TelaCubo(app))
    app.tela.corrigir_cor(0)  # cubo inválido: não dá para resolver
    _rodar(app, 0.1)
    teclas = [tecla for _, tecla in app.botoes]
    assert pygame.K_RETURN not in teclas and pygame.K_g not in teclas
    assert pygame.K_e in teclas


def test_abertura_de_tela_anima_e_termina(app: App) -> None:
    app.ir_para(TelaCubo(app))
    assert app.abertura == 0.0
    _rodar(app, 0.1)
    assert 0.0 < app.abertura < 1.0
    _rodar(app, 0.5)
    assert app.abertura == 1.0
