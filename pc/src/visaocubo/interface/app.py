"""Janela principal: laço de quadros, troca de telas e estado compartilhado."""

from __future__ import annotations

import pygame

from visaocubo.config import Config
from visaocubo.cubo import EstadoCubo
from visaocubo.interface import cores
from visaocubo.interface.componentes import Fontes
from visaocubo.interface.cubo3d import Vista3D
from visaocubo.interface.estilo import DURACAO_ABERTURA, desenhar_abertura, desenhar_botao, estado_do_botao
from visaocubo.interface.telas import Tela, TelaRosto
from visaocubo.sessao import Sessao
from visaocubo.visao import Camera

TAMANHO_BASE = (1024, 640)  # tudo é desenhado nesse tamanho e escalado para a janela
FPS = 60
LIMITE_OCIOSO_S = 30.0  # sem tecla nem mouse por esse tempo, o mascote cochila ("sem resposta do usuário")
_EVENTOS_DO_USUARIO = (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEWHEEL)


class App:
    def __init__(self, config: Config) -> None:
        pygame.init()
        pygame.display.set_caption("VisãoCubo")
        tamanho_janela = (config.tela_largura, config.tela_altura)
        flags = pygame.FULLSCREEN if config.tela_cheia else pygame.RESIZABLE
        self.janela = pygame.display.set_mode((0, 0) if config.tela_cheia else tamanho_janela, flags)
        self.base = pygame.Surface(TAMANHO_BASE)
        self.config = config
        self.fontes = Fontes.criar()
        self.vista = Vista3D()
        self.camera = Camera(config.camera_indice, config.camera_largura, config.camera_altura)
        self.estado = EstadoCubo()
        self.sessao: Sessao | None = None
        self.tempo = 0.0
        self.ultima_acao = 0.0
        self.abertura = 0.0  # progresso da animação de abrir a tela atual (1 = aberta)
        self.botoes: list[tuple[pygame.Rect, int]] = []  # botões clicáveis desenhados no último quadro
        self._ultima_tecla: tuple[int, float] = (-1, -1.0)
        self.rodando = True
        self.tela: Tela = TelaRosto(self)
        self.tela.ao_entrar()

    @property
    def ocioso(self) -> bool:
        """O usuário não mexe em nada há `LIMITE_OCIOSO_S` segundos."""
        return self.tempo - self.ultima_acao >= LIMITE_OCIOSO_S

    def ir_para(self, tela: Tela) -> None:
        self.tela.ao_sair()
        self.tela = tela
        self.abertura = 0.0
        self.tela.ao_entrar()

    def botao(
        self,
        superficie: pygame.Surface,
        retangulo: pygame.Rect,
        texto: str,
        tecla: int | None,
        ativo: bool = True,
        dica: str | None = None,
        fonte: pygame.font.Font | None = None,
    ) -> None:
        """Desenha um botão e o deixa clicável: o clique vale o mesmo que apertar `tecla`."""
        mouse = self.posicao_base(pygame.mouse.get_pos()) if pygame.mouse.get_focused() else None
        estado = estado_do_botao(retangulo, mouse, pygame.mouse.get_pressed()[0], ativo)
        tecla_apertada, quando = self._ultima_tecla

        if ativo and tecla is not None and tecla == tecla_apertada and self.tempo - quando < 0.15:
            estado = "pressionado"  # mostra o botão afundando também quando se usa o teclado

        desenhar_botao(superficie, retangulo, texto, fonte or self.fontes.texto, estado, dica, self.fontes.pequena)

        if ativo and tecla is not None:
            self.botoes.append((retangulo.copy(), tecla))

    def _botao_clicado(self, botoes: list[tuple[pygame.Rect, int]], posicao: tuple[int, int]) -> int | None:
        ponto = self.posicao_base(posicao)
        return next((tecla for retangulo, tecla in botoes if retangulo.collidepoint(ponto)), None)

    def _area_na_janela(self) -> pygame.Rect:
        """Retângulo onde a imagem base aparece na janela, mantendo a proporção."""
        largura, altura = self.janela.get_size()
        escala = min(largura / TAMANHO_BASE[0], altura / TAMANHO_BASE[1])
        area = pygame.Rect(0, 0, int(TAMANHO_BASE[0] * escala), int(TAMANHO_BASE[1] * escala))
        area.center = (largura // 2, altura // 2)
        return area

    def posicao_base(self, posicao: tuple[int, int]) -> tuple[int, int]:
        """Converte uma posição do mouse na janela para coordenadas da imagem base."""
        area = self._area_na_janela()
        return (
            int((posicao[0] - area.x) * TAMANHO_BASE[0] / area.width),
            int((posicao[1] - area.y) * TAMANHO_BASE[1] / area.height),
        )

    def quadro(self, dt: float, eventos: list[pygame.event.Event]) -> None:
        """Processa um quadro: eventos, atualização e desenho."""
        self.tempo += dt
        botoes, self.botoes = self.botoes, []

        for evento in eventos:
            if evento.type == pygame.QUIT:
                self.rodando = False
                continue

            if evento.type in _EVENTOS_DO_USUARIO:
                self.ultima_acao = self.tempo

            if evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                tecla = self._botao_clicado(botoes, evento.pos)

                if tecla is not None:
                    evento = pygame.event.Event(pygame.KEYDOWN, key=tecla, mod=0, unicode="")

            if evento.type == pygame.KEYDOWN:
                self._ultima_tecla = (evento.key, self.tempo)

            self.tela.evento(evento)

        self.tela.atualizar(dt)
        self.base.fill(cores.FUNDO)
        self.tela.desenhar(self.base)

        if self.abertura < 1.0:
            self.abertura = min(1.0, self.abertura + dt / DURACAO_ABERTURA)
            desenhar_abertura(self.base, self.base.copy(), self.abertura)

        area = self._area_na_janela()
        self.janela.fill((0, 0, 0))

        if area.size == TAMANHO_BASE:
            self.janela.blit(self.base, area)
        else:
            self.janela.blit(pygame.transform.smoothscale(self.base, area.size), area)

        pygame.display.flip()

    def executar(self) -> None:
        relogio = pygame.time.Clock()

        try:
            while self.rodando:
                dt = relogio.tick(FPS) / 1000.0
                self.quadro(dt, pygame.event.get())
        finally:
            self.camera.fechar()
            pygame.quit()
