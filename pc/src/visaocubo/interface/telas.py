"""Telas da aplicação, seguindo a máquina de estados de docs/arquitetura/README.md.

Rosto → Leitura (câmera) → Cubo (conferir/corrigir) → Solução (animação) → Resultado → Rosto comemorando → Rosto.
O simulador entra direto na tela Cubo, com o botão Embaralhar.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import cv2
import numpy as np
import pygame

from visaocubo.cubo import FACES, EstadoCubo, ResultadoValidacao, embaralhar, validar
from visaocubo.interface import cores
from visaocubo.interface.componentes import (
    AnimadorCubo,
    desenhar_atalhos,
    desenhar_barra_progresso,
    desenhar_paragrafo,
    desenhar_texto,
)
from visaocubo.interface.planificacao import Planificacao
from visaocubo.interface.rosto import desenhar_rosto
from visaocubo.sessao import Sessao, formatar_tempo
from visaocubo.solver import CuboInvalidoError, Solucao, resolver
from visaocubo.visao import PASSOS_DE_LEITURA, AmostraFace, amostrar_face, calcular_celulas, classificar

if TYPE_CHECKING:
    from visaocubo.interface.app import App

logger = logging.getLogger(__name__)


def texto_validacao(resultado: ResultadoValidacao) -> str:
    """Mensagem de validação com o nome da cor no lugar da letra da face."""
    if resultado.face is None:
        return resultado.motivo
    return resultado.motivo.replace("{cor}", cores.NOMES_CORES_PLURAL[resultado.face])


class Tela:
    """Base das telas: recebe eventos, atualiza a cada quadro e desenha."""

    def __init__(self, app: App) -> None:
        self.app = app
        self.tempo = 0.0

    def ao_entrar(self) -> None:
        pass

    def ao_sair(self) -> None:
        pass

    def evento(self, evento: pygame.event.Event) -> None:
        pass

    def atualizar(self, dt: float) -> None:
        self.tempo += dt

    def desenhar(self, superficie: pygame.Surface) -> None:
        pass


# --------------------------------------------------------------------------------------------------------------
# Rosto


class TelaRosto(Tela):
    def __init__(self, app: App, humor: str = "feliz", duracao: float | None = None) -> None:
        super().__init__(app)
        self.humor = humor
        self.duracao = duracao

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type != pygame.KEYDOWN:
            return

        if evento.key in (pygame.K_SPACE, pygame.K_c):
            self.app.ir_para(TelaLeitura(self.app))
        elif evento.key == pygame.K_s:
            self.app.ir_para(TelaCubo(self.app))
        elif evento.key == pygame.K_ESCAPE:
            self.app.rodando = False

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if self.duracao is not None and self.tempo >= self.duracao:
            self.app.ir_para(TelaRosto(self.app))

    def desenhar(self, superficie: pygame.Surface) -> None:
        largura, _ = superficie.get_size()
        fontes = self.app.fontes
        desenhar_rosto(superficie, (largura // 2, 250), 320, self.app.tempo, self.humor)

        if self.humor == "comemorando":
            desenhar_texto(superficie, "Eba! Resolvido!", fontes.titulo, cores.SUCESSO, (largura // 2, 470), "midtop")
        else:
            desenhar_texto(superficie, "VisãoCubo", fontes.titulo, cores.TEXTO, (largura // 2, 450), "midtop")
            desenhar_texto(
                superficie,
                "Embaralhe o cubo e aperte Espaço para eu ler as cores.",
                fontes.texto,
                cores.TEXTO_SECUNDARIO,
                (largura // 2, 505),
                "midtop",
            )

        desenhar_atalhos(
            superficie, fontes.pequena, [("Espaço", "Ler com a câmera"), ("S", "Simulador"), ("Esc", "Sair")]
        )


# --------------------------------------------------------------------------------------------------------------
# Leitura pela câmera


class TelaLeitura(Tela):
    _AREA_VIDEO = pygame.Rect(24, 70, 576, 432)

    def __init__(self, app: App) -> None:
        super().__init__(app)
        self.passo = 0
        self.amostras: dict[str, AmostraFace] = {}
        self.amostra_atual: AmostraFace | None = None
        self.imagem: pygame.Surface | None = None
        self.tamanho_imagem = (0, 0)
        self.camera_ok = False
        self.sessao = Sessao("camera")

    def ao_entrar(self) -> None:
        self.camera_ok = self.app.camera.abrir()
        self.sessao.reiniciar_marco()

        if not self.camera_ok:
            logger.warning("Câmera %s não abriu.", self.app.camera.indice)

    def ao_sair(self) -> None:
        self.app.camera.fechar()

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type != pygame.KEYDOWN:
            return

        if evento.key == pygame.K_ESCAPE:
            self.app.ir_para(TelaRosto(self.app))
        elif evento.key == pygame.K_s and not self.camera_ok:
            self.app.ir_para(TelaCubo(self.app))
        elif evento.key == pygame.K_BACKSPACE and self.passo > 0:
            self.passo -= 1
            self.amostras.pop(PASSOS_DE_LEITURA[self.passo].face, None)
        elif evento.key == pygame.K_SPACE and self.amostra_atual is not None:
            self.capturar()

    def capturar(self) -> None:
        assert self.amostra_atual is not None
        self.amostras[PASSOS_DE_LEITURA[self.passo].face] = self.amostra_atual
        self.passo += 1

        if self.passo == len(PASSOS_DE_LEITURA):
            self.sessao.marcar("leitura")
            self.app.estado = EstadoCubo(classificar(self.amostras))
            self.sessao.estado_lido = self.app.estado.facelets
            self.app.sessao = self.sessao
            self.app.ir_para(TelaCubo(self.app, lido_pela_camera=True))

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if not self.camera_ok:
            return

        quadro = self.app.camera.ler()

        if quadro is None:
            return

        self.amostra_atual = amostrar_face(quadro)
        self.tamanho_imagem = (quadro.shape[1], quadro.shape[0])
        rgb = cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB)
        self.imagem = pygame.image.frombuffer(np.ascontiguousarray(rgb).tobytes(), self.tamanho_imagem, "RGB")

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        desenhar_texto(superficie, "Leitura das faces", fontes.titulo, cores.TEXTO, (24, 18))
        area = self._AREA_VIDEO
        pygame.draw.rect(superficie, cores.PAINEL, area, border_radius=10)

        if not self.camera_ok:
            desenhar_paragrafo(
                superficie,
                f"Não encontrei a câmera (CAMERA_INDICE={self.app.camera.indice}). Confira se ela está ligada ou "
                "mude o índice no arquivo .env. Aperte S para usar o simulador.",
                fontes.texto,
                cores.ERRO,
                (area.x + 24, area.y + 24),
                area.width - 48,
            )
        elif self.imagem is not None:
            self._desenhar_video(superficie, area)

        if self.passo < len(PASSOS_DE_LEITURA):
            self._desenhar_instrucoes(superficie)

        self._desenhar_miniaturas(superficie)
        atalhos = [("Espaço", "Capturar face"), ("Backspace", "Voltar uma face"), ("Esc", "Cancelar")]

        if not self.camera_ok:
            atalhos = [("S", "Simulador"), ("Esc", "Voltar")]

        desenhar_atalhos(superficie, fontes.pequena, atalhos)

    def _desenhar_video(self, superficie: pygame.Surface, area: pygame.Rect) -> None:
        assert self.imagem is not None
        largura, altura = self.tamanho_imagem
        escala = min(area.width / largura, area.height / altura)
        tamanho = (int(largura * escala), int(altura * escala))
        destino = pygame.Rect((0, 0), tamanho)
        destino.center = area.center
        superficie.blit(pygame.transform.smoothscale(self.imagem, tamanho), destino)

        for celula, cor in zip(calcular_celulas(largura, altura), self._cores_atuais(), strict=True):
            retangulo = pygame.Rect(
                destino.x + celula.x * escala, destino.y + celula.y * escala, celula.lado * escala, celula.lado * escala
            )
            pygame.draw.rect(superficie, (255, 255, 255), retangulo, width=2)
            amostra = pygame.Rect(0, 0, retangulo.width * 0.3, retangulo.height * 0.3)
            amostra.center = retangulo.center
            pygame.draw.rect(superficie, cor, amostra, border_radius=4)
            pygame.draw.rect(superficie, cores.BORDA, amostra, width=2, border_radius=4)

    def _cores_atuais(self) -> tuple[cores.Rgb, ...]:
        return self.amostra_atual.rgb if self.amostra_atual else ((60, 60, 60),) * 9

    def _desenhar_instrucoes(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        passo = PASSOS_DE_LEITURA[self.passo]
        x = 630
        desenhar_texto(superficie, f"Face {self.passo + 1} de 6", fontes.texto, cores.TEXTO_SECUNDARIO, (x, 78))
        desenhar_texto(superficie, f"Centro {cores.NOMES_CORES[passo.face]}", fontes.titulo, cores.TEXTO, (x, 108))

        # Desenho: a face a mostrar, com uma faixa da cor que deve ficar em cima.
        face = pygame.Rect(x, 170, 110, 110)
        faixa = pygame.Rect(x, 150, 110, 16)
        pygame.draw.rect(superficie, cores.CORES_CUBO[passo.face], face, border_radius=8)
        pygame.draw.rect(superficie, cores.CORES_CUBO[passo.face_em_cima], faixa, border_radius=4)
        pygame.draw.rect(superficie, cores.BORDA, face, width=3, border_radius=8)
        desenhar_texto(
            superficie,
            f"{cores.NOMES_CORES[passo.face_em_cima]} em cima",
            fontes.texto,
            cores.TEXTO,
            (face.right + 16, face.centery),
            "midleft",
        )
        desenhar_paragrafo(superficie, passo.dica, fontes.pequena, cores.TEXTO_SECUNDARIO, (x, 300), 370)
        desenhar_paragrafo(
            superficie,
            "Encaixe a face na grade branca e aperte Espaço.",
            fontes.pequena,
            cores.PRINCIPAL,
            (x, 380),
            370,
        )

    def _desenhar_miniaturas(self, superficie: pygame.Surface) -> None:
        """As 6 faces lidas até agora, com as cores medidas."""
        lado = 12
        y = 450

        for k, passo in enumerate(PASSOS_DE_LEITURA):
            x0 = 630 + k * (lado * 3 + 22)
            amostra = self.amostras.get(passo.face)

            for i in range(9):
                lin, col = divmod(i, 3)
                cor = amostra.rgb[i] if amostra else cores.PAINEL
                retangulo = pygame.Rect(x0 + col * lado, y + lin * lado, lado, lado)
                pygame.draw.rect(superficie, cor, retangulo)
                pygame.draw.rect(superficie, cores.BORDA, retangulo, width=1)

            if k == self.passo:
                pygame.draw.rect(superficie, cores.DESTAQUE, (x0 - 3, y - 3, lado * 3 + 6, lado * 3 + 6), width=2)


# --------------------------------------------------------------------------------------------------------------
# Cubo: conferir, corrigir, embaralhar e resolver


class TelaCubo(Tela):
    _AREA_3D = pygame.Rect(0, 60, 520, 520)

    def __init__(self, app: App, lido_pela_camera: bool = False) -> None:
        super().__init__(app)
        self.lido_pela_camera = lido_pela_camera
        self.planificacao = Planificacao(548, 110, 36)
        self.animador: AnimadorCubo | None = None
        self.mensagem = ""
        self.mostrar_letras = False
        self.arrastando = False

        if not lido_pela_camera:
            self.app.sessao = None

    @property
    def estado(self) -> EstadoCubo:
        return self.animador.estado if self.animador else self.app.estado

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            posicao = self.app.posicao_base(evento.pos)
            indice = self.planificacao.indice_em(posicao)

            if indice is not None and self.animador is None:
                self.corrigir_cor(indice)
            elif self._AREA_3D.collidepoint(posicao):
                self.arrastando = True
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.arrastando = False
        elif evento.type == pygame.MOUSEMOTION and self.arrastando:
            dx, dy = evento.rel
            self.app.vista.girar_vista(dx * 0.01, dy * 0.01)
        elif evento.type == pygame.KEYDOWN:
            self._tecla(evento.key)

    def _tecla(self, tecla: int) -> None:
        if tecla == pygame.K_ESCAPE:
            self.app.ir_para(TelaRosto(self.app))
        elif tecla == pygame.K_c:
            self.app.ir_para(TelaLeitura(self.app))
        elif tecla == pygame.K_l:
            self.mostrar_letras = not self.mostrar_letras
        elif tecla == pygame.K_v:
            self.app.vista.reiniciar_vista()
        elif self.animador is not None:
            return
        elif tecla == pygame.K_e:
            self.embaralhar()
        elif tecla == pygame.K_z:
            self.app.estado = EstadoCubo()
            self.app.sessao = None
            self.mensagem = ""
        elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
            self.resolver()
        elif tecla in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            dx = {pygame.K_LEFT: -0.15, pygame.K_RIGHT: 0.15}.get(tecla, 0.0)
            dy = {pygame.K_UP: -0.15, pygame.K_DOWN: 0.15}.get(tecla, 0.0)
            self.app.vista.girar_vista(dx, dy)

    def corrigir_cor(self, indice: int) -> None:
        """Clique troca a cor do adesivo pela próxima (RF-011). Os centros definem as cores e não mudam."""
        if indice % 9 == 4:
            self.mensagem = "Os centros não mudam: eles definem a cor de cada face."
            return

        atual = self.app.estado.facelets[indice]
        proxima = FACES[(FACES.index(atual) + 1) % 6]
        self.app.estado = self.app.estado.com_facelet(indice, proxima)
        self.mensagem = ""

    def embaralhar(self) -> None:
        self.app.sessao = None
        self.lido_pela_camera = False
        self.mensagem = ""
        self.animador = AnimadorCubo(self.app.estado, embaralhar(), duracao_movimento=0.12)

    def resolver(self) -> None:
        estado = self.app.estado

        if estado.esta_resolvido() and validar(estado.facelets).valido:
            self.mensagem = "O cubo já está resolvido!"
            return

        sessao = self.app.sessao or Sessao("simulador")
        sessao.estado_lido = estado.facelets
        sessao.reiniciar_marco()

        validacao = validar(estado.facelets)

        if not validacao.valido:
            self.mensagem = texto_validacao(validacao)
            return

        try:
            solucao = resolver(estado)
        except CuboInvalidoError as erro:
            self.mensagem = str(erro)
            return

        sessao.marcar("calculo")
        sessao.solucao = str(solucao)
        sessao.movimentos = solucao.quantidade
        self.app.sessao = sessao
        self.app.ir_para(TelaSolucao(self.app, solucao))

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if self.animador is not None:
            self.animador.atualizar(dt)

            if self.animador.terminou:
                self.app.estado = self.animador.estado
                self.animador = None

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        titulo = "Confira as cores lidas" if self.lido_pela_camera else "Simulador"
        desenhar_texto(superficie, titulo, fontes.titulo, cores.TEXTO, (24, 18))

        animacao = self.animador.animacao() if self.animador else None
        self.app.vista.desenhar(superficie, self.estado.facelets, self._AREA_3D.center, 400, animacao)
        self.planificacao.desenhar(superficie, self.estado.facelets, fontes.pequena if self.mostrar_letras else None)

        y = self.planificacao.y + self.planificacao.altura + 24
        validacao = validar(self.estado.facelets)

        if self.mensagem:
            cor = cores.SUCESSO if "resolvido" in self.mensagem else cores.ERRO
            desenhar_paragrafo(superficie, self.mensagem, fontes.texto, cor, (548, y), 450)
        elif self.animador is not None:
            desenhar_texto(superficie, "Embaralhando...", fontes.texto, cores.TEXTO_SECUNDARIO, (548, y))
        elif validacao.valido:
            desenhar_texto(superficie, "Cubo válido: pronto para resolver!", fontes.texto, cores.SUCESSO, (548, y))
        else:
            desenhar_paragrafo(superficie, texto_validacao(validacao), fontes.texto, cores.ALERTA, (548, y), 450)

        if self.lido_pela_camera and self.animador is None:
            desenhar_texto(
                superficie,
                "Alguma cor errada? Clique no adesivo para trocar.",
                fontes.pequena,
                cores.TEXTO_SECUNDARIO,
                (548, y + 70),
            )

        desenhar_atalhos(
            superficie,
            fontes.pequena,
            [
                ("Enter", "Resolver"),
                ("E", "Embaralhar"),
                ("C", "Câmera"),
                ("Z", "Zerar"),
                ("L", "Letras"),
                ("Setas/mouse", "Girar vista"),
                ("Esc", "Rosto"),
            ],
        )


# --------------------------------------------------------------------------------------------------------------
# Solução animada


class TelaSolucao(Tela):
    _DURACOES = (1.2, 0.8, 0.45, 0.25, 0.12)

    def __init__(self, app: App, solucao: Solucao) -> None:
        super().__init__(app)
        self.solucao = solucao
        self.velocidade = 2
        self.animador = AnimadorCubo(app.estado, list(solucao.movimentos), self._DURACOES[self.velocidade])
        self.espera_final = 0.0
        self.planificacao = Planificacao(780, 400, 18)

    def ao_entrar(self) -> None:
        if self.app.sessao:
            self.app.sessao.reiniciar_marco()

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type != pygame.KEYDOWN:
            return

        if evento.key == pygame.K_SPACE:
            self.animador.pausado = not self.animador.pausado
        elif evento.key == pygame.K_n and self.animador.pausado:
            self.animador.avancar_um_passo()
        elif evento.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self._mudar_velocidade(1)
        elif evento.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self._mudar_velocidade(-1)
        elif evento.key == pygame.K_ESCAPE:
            self.app.estado = self.animador.estado
            self.app.ir_para(TelaCubo(self.app))

    def _mudar_velocidade(self, passo: int) -> None:
        self.velocidade = max(0, min(len(self._DURACOES) - 1, self.velocidade + passo))
        self.animador.duracao_movimento = self._DURACOES[self.velocidade]

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)
        self.animador.atualizar(dt)

        if not self.animador.terminou:
            return

        if self.espera_final == 0.0 and self.app.sessao:
            self.app.sessao.marcar("execucao")

        self.espera_final += dt

        if self.espera_final > 0.8:
            self.app.estado = self.animador.estado
            self.app.ir_para(TelaResultado(self.app))

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        desenhar_texto(superficie, "Resolvendo", fontes.titulo, cores.TEXTO, (24, 18))
        self.app.vista.desenhar(superficie, self.animador.estado.facelets, (300, 320), 420, self.animador.animacao())

        total = len(self.solucao.movimentos)
        feitos = self.animador.indice
        atual = self.animador.movimento_atual
        x = 600

        desenhar_texto(superficie, str(atual) if atual else "OK", fontes.gigante, cores.DESTAQUE, (x, 80))
        desenhar_texto(superficie, f"Passo {min(feitos + 1, total)} de {total}", fontes.texto, cores.TEXTO, (x, 190))
        desenhar_barra_progresso(superficie, pygame.Rect(x, 230, 390, 14), feitos / total if total else 1.0)

        if self.app.sessao:
            decorrido = self.app.sessao.tempo_total_s + (0 if self.animador.terminou else self.tempo)
            desenhar_texto(superficie, formatar_tempo(decorrido), fontes.texto, cores.TEXTO_SECUNDARIO, (x, 256))

        if self.animador.pausado:
            desenhar_texto(superficie, "PAUSADO", fontes.texto, cores.ALERTA, (x + 390, 256), "topright")

        self._desenhar_sequencia(superficie, x, 300, feitos)
        self.planificacao.desenhar(superficie, self.animador.estado.facelets)
        desenhar_atalhos(
            superficie,
            fontes.pequena,
            [("Espaço", "Pausar"), ("N", "Próximo (pausado)"), ("+/-", "Velocidade"), ("Esc", "Parar")],
        )

    def _desenhar_sequencia(self, superficie: pygame.Surface, x0: int, y0: int, feitos: int) -> None:
        fonte = self.app.fontes.texto
        x, y = x0, y0

        for i, movimento in enumerate(self.solucao.movimentos):
            texto = str(movimento)
            largura = fonte.size(texto)[0] + 14

            if x + largura > x0 + 400:
                x, y = x0, y + 32

            cor = cores.TEXTO_SECUNDARIO if i < feitos else cores.TEXTO
            retangulo = pygame.Rect(x, y, largura, 28)

            if i == feitos:
                pygame.draw.rect(superficie, cores.PRINCIPAL, retangulo, border_radius=6)
                cor = cores.FUNDO

            desenhar_texto(superficie, texto, fonte, cor, retangulo.center, "center")
            x += largura + 4


# --------------------------------------------------------------------------------------------------------------
# Resultado


class TelaResultado(Tela):
    DURACAO = 7.0

    def ao_entrar(self) -> None:
        sessao = self.app.sessao

        if sessao is None:
            return

        try:
            arquivo = sessao.salvar(self.app.config.sessoes_pasta)
            logger.info("Sessão salva em %s", arquivo)
        except OSError:
            logger.exception("Não consegui salvar o log da sessão.")

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN:
            self._finalizar()

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if self.tempo >= self.DURACAO:
            self._finalizar()

    def _finalizar(self) -> None:
        self.app.ir_para(TelaRosto(self.app, humor="comemorando", duracao=4.0))

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        largura, _ = superficie.get_size()
        desenhar_rosto(superficie, (largura // 2, 140), 170, self.app.tempo, "comemorando")
        desenhar_texto(superficie, "OK — Resolvido!", fontes.gigante, cores.SUCESSO, (largura // 2, 250), "midtop")
        sessao = self.app.sessao

        if sessao is not None:
            linhas = [
                f"Movimentos: {sessao.movimentos}",
                f"Tempo total: {formatar_tempo(sessao.tempo_total_s)}",
                f"Leitura {formatar_tempo(sessao.tempos_s['leitura'])}  ·  "
                f"Cálculo {sessao.tempos_s['calculo']:.3f} s  ·  "
                f"Execução {formatar_tempo(sessao.tempos_s['execucao'])}",
            ]
            fontes_linhas = (fontes.titulo, fontes.titulo, fontes.texto)

            for k, (linha, fonte) in enumerate(zip(linhas, fontes_linhas, strict=True)):
                cor = cores.TEXTO if k < 2 else cores.TEXTO_SECUNDARIO
                desenhar_texto(superficie, linha, fonte, cor, (largura // 2, 370 + k * 52), "midtop")

        desenhar_atalhos(superficie, fontes.pequena, [("Qualquer tecla", "Continuar")])
