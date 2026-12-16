"""Janela principal: laço de quadros, troca de telas e estado compartilhado."""

from __future__ import annotations

import pygame

from visaocubo.config import Config
from visaocubo.cubo import EstadoCubo
from visaocubo.interface import cores
from visaocubo.interface.componentes import Fontes
from visaocubo.interface.cubo3d import Vista3D
from visaocubo.interface.telas import Tela, TelaRosto
from visaocubo.sessao import Sessao
from visaocubo.visao import Camera

TAMANHO_BASE = (1024, 640)  # tudo é desenhado nesse tamanho e escalado para a janela
FPS = 60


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
        self.rodando = True
        self.tela: Tela = TelaRosto(self)
        self.tela.ao_entrar()

    def ir_para(self, tela: Tela) -> None:
        self.tela.ao_sair()
        self.tela = tela
        self.tela.ao_entrar()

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

        for evento in eventos:
            if evento.type == pygame.QUIT:
                self.rodando = False
            else:
                self.tela.evento(evento)

        self.tela.atualizar(dt)
        self.base.fill(cores.FUNDO)
        self.tela.desenhar(self.base)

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
