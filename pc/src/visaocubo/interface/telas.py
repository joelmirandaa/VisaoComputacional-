"""Telas da aplicação, seguindo a máquina de estados de docs/arquitetura/README.md.

Rosto → Leitura (câmera) → Cubo (conferir/corrigir) → Pensando → Solução (animação) ou Guiada (a pessoa gira junto)
→ Resultado → Rosto comemorando → Rosto. O simulador entra direto na tela Cubo, com o botão Embaralhar.
O mascote aparece em todas as telas; se a pessoa não mexe em nada por um tempo, ele cochila.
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
    Atalho,
    desenhar_atalhos,
    desenhar_barra_progresso,
    desenhar_paragrafo,
    desenhar_texto,
)
from visaocubo.interface.estilo import desenhar_painel
from visaocubo.interface.guia import POSICAO_INICIAL, descrever
from visaocubo.interface.planificacao import Planificacao
from visaocubo.interface.rosto import desenhar_rosto
from visaocubo.sessao import Sessao, formatar_tempo
from visaocubo.solver import CuboInvalidoError, Solucao, resolver
from visaocubo.visao import (
    PASSOS_DE_LEITURA,
    AmostraFace,
    amostrar_face,
    calcular_celulas,
    classificar,
    classificar_face,
    referencias_parciais,
)

if TYPE_CHECKING:
    from visaocubo.interface.app import App

logger = logging.getLogger(__name__)

LIMITE_FACIL = 18  # soluções com até esse número de movimentos deixam o mascote com cara de "fácil"


def humor_do_mascote(app: App, humor: str) -> str:
    """Enquanto espera o usuário, o mascote cochila se ninguém mexe em nada há um tempo."""
    return "sem_resposta" if humor == "aguardando" and app.ocioso else humor


def desenhar_mascote_falando(
    superficie: pygame.Surface,
    app: App,
    centro: tuple[int, int],
    tamanho: int,
    humor: str,
    fala: str,
    largura_fala: int,
) -> None:
    """Mascote pequeno com uma frase ao lado, para guiar a pessoa."""
    desenhar_rosto(superficie, centro, tamanho, app.tempo, humor)
    fonte = app.fontes.texto
    x = centro[0] + tamanho // 2 + 16
    linhas = max(1, round(fonte.size(fala)[0] / largura_fala + 0.5))
    y = centro[1] - linhas * fonte.get_linesize() // 2 - tamanho // 20
    desenhar_paragrafo(superficie, fala, fonte, cores.TEXTO, (x, y), largura_fala)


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
    def __init__(self, app: App, humor: str = "aguardando", duracao: float | None = None) -> None:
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
        humor = humor_do_mascote(self.app, self.humor)
        centro_x = 300
        desenhar_rosto(superficie, (centro_x, 235), 300, self.app.tempo, humor)

        if humor == "comemorando":
            titulo, subtitulo, cor = "Eba! Resolvido!", "Vamos de novo? Embaralhe o cubo.", cores.SUCESSO
        elif humor == "sem_resposta":
            titulo, subtitulo, cor = "Ei, ainda está aí?", "Escolha uma opção no menu.", cores.TEXTO
        else:
            titulo, subtitulo, cor = "VisãoCubo", "Embaralhe o cubo e me mostre as cores.", cores.TEXTO

        desenhar_texto(superficie, titulo, fontes.titulo, cor, (centro_x, 470), "midtop")
        desenhar_texto(superficie, subtitulo, fontes.texto, cores.TEXTO_SECUNDARIO, (centro_x, 520), "midtop")

        desenhar_painel(superficie, pygame.Rect(616, 120, 352, 380), "Menu", fontes.pequena)
        opcoes = [
            ("Ler o cubo", pygame.K_SPACE, "Espaço"),
            ("Simulador", pygame.K_s, "S"),
            ("Sair", pygame.K_ESCAPE, "Esc"),
        ]

        for k, (rotulo, tecla, dica) in enumerate(opcoes):
            retangulo = pygame.Rect(646, 162 + k * 104, 292, 70)
            self.app.botao(superficie, retangulo, rotulo, tecla, dica=dica, fonte=fontes.texto)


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
        self.ultima_captura: tuple[str, float] | None = None  # face capturada e quando, para o mascote comemorar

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
        self.ultima_captura = (PASSOS_DE_LEITURA[self.passo].face, self.tempo)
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

        # A amostra usa a imagem original (é como a câmera vê a face); a tela mostra o espelho, para o movimento da
        # mão aparecer no mesmo sentido.
        self.amostra_atual = amostrar_face(quadro)
        self.tamanho_imagem = (quadro.shape[1], quadro.shape[0])
        rgb = cv2.cvtColor(cv2.flip(quadro, 1), cv2.COLOR_BGR2RGB)
        self.imagem = pygame.image.frombuffer(np.ascontiguousarray(rgb).tobytes(), self.tamanho_imagem, "RGB")

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        desenhar_texto(superficie, "Leitura das faces", fontes.titulo, cores.TEXTO, (24, 14))
        area = self._AREA_VIDEO
        desenhar_painel(superficie, area.inflate(28, 28))
        desenhar_painel(superficie, pygame.Rect(624, 70, 388, 432), "Instruções", fontes.pequena)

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
        humor, fala = self._mascote()
        desenhar_mascote_falando(superficie, self.app, (676, 550), 80, humor, fala, 270)
        atalhos = [
            Atalho("Espaço", "Capturar face", pygame.K_SPACE, self.amostra_atual is not None),
            Atalho("Backspace", "Voltar uma face", pygame.K_BACKSPACE, self.passo > 0),
            Atalho("Esc", "Cancelar", pygame.K_ESCAPE),
        ]

        if not self.camera_ok:
            atalhos = [Atalho("S", "Simulador", pygame.K_s), Atalho("Esc", "Voltar", pygame.K_ESCAPE)]

        desenhar_atalhos(self.app, superficie, atalhos)

    def _mascote(self) -> tuple[str, str]:
        """Humor e fala do mascote durante a coleta das imagens."""
        if not self.camera_ok:
            return "erro", "Não estou enxergando nada..."

        if self.ultima_captura is not None and self.tempo - self.ultima_captura[1] < 1.2:
            return "facil", f"Boa! Peguei a face {cores.NOMES_CORES[self.ultima_captura[0]]}."

        if self.passo >= len(PASSOS_DE_LEITURA):
            return "pensando", "Juntando as cores..."

        cor = cores.NOMES_CORES[PASSOS_DE_LEITURA[self.passo].face]

        if self.app.ocioso:
            return "sem_resposta", f"Psiu... ainda espero a face {cor}."

        return "aguardando", f"Mostre o centro {cor} para mim!"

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
        """Cor padrão de cada célula, na ordem da tela (espelhada: cada linha invertida)."""
        if self.amostra_atual is None or self.passo >= len(PASSOS_DE_LEITURA):
            return ((60, 60, 60),) * 9

        letra = PASSOS_DE_LEITURA[self.passo].face
        referencias = referencias_parciais(self.amostras, self.amostra_atual, letra)
        letras = classificar_face(self.amostra_atual, referencias)
        espelhadas = "".join(letras[lin * 3 : lin * 3 + 3][::-1] for lin in range(3))
        return tuple(cores.CORES_CUBO[c] for c in espelhadas)

    def _desenhar_instrucoes(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        passo = PASSOS_DE_LEITURA[self.passo]
        x = 648
        desenhar_texto(superficie, f"Face {self.passo + 1} de 6", fontes.texto, cores.TEXTO_SECUNDARIO, (x, 90))
        desenhar_texto(superficie, f"Centro {cores.NOMES_CORES[passo.face]}", fontes.titulo, cores.TEXTO, (x, 112))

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
        desenhar_paragrafo(superficie, passo.dica, fontes.pequena, cores.TEXTO_SECUNDARIO, (x, 300), 340)
        desenhar_paragrafo(
            superficie,
            "Encaixe a face na grade branca e aperte Espaço.",
            fontes.pequena,
            cores.PRINCIPAL,
            (x, 380),
            340,
        )

    def _desenhar_miniaturas(self, superficie: pygame.Surface) -> None:
        """As 6 faces lidas até agora, já nas cores padrão."""
        lado = 12
        y = 450
        referencias = referencias_parciais(self.amostras)

        for k, passo in enumerate(PASSOS_DE_LEITURA):
            x0 = 648 + k * (lado * 3 + 22)
            amostra = self.amostras.get(passo.face)
            letras = classificar_face(amostra, referencias) if amostra else None

            for i in range(9):
                lin, col = divmod(i, 3)
                cor = cores.CORES_CUBO[letras[i]] if letras else cores.PAINEL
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
        self.planificacao = Planificacao(572, 100, 32)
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
        elif tecla == pygame.K_g:
            self.resolver(guiado=True)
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

    def resolver(self, guiado: bool = False) -> None:
        """Valida e passa para a tela Pensando. `guiado`: a pessoa resolve o cubo na mão, passo a passo."""
        estado = self.app.estado

        if estado.esta_resolvido() and validar(estado.facelets).valido:
            self.mensagem = "O cubo já está resolvido!"
            return

        validacao = validar(estado.facelets)

        if not validacao.valido:
            self.mensagem = texto_validacao(validacao)
            return

        sessao = self.app.sessao or Sessao("simulador")
        sessao.estado_lido = estado.facelets
        sessao.modo = "guiado" if guiado else "automatico"
        self.app.sessao = sessao
        self.app.ir_para(TelaPensando(self.app, guiado))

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
        desenhar_texto(superficie, titulo, fontes.titulo, cores.TEXTO, (24, 14))
        desenhar_rosto(superficie, (968, 38), 60, self.app.tempo, self._humor())

        animacao = self.animador.animacao() if self.animador else None
        self.app.vista.desenhar(superficie, self.estado.facelets, self._AREA_3D.center, 400, animacao)
        desenhar_painel(superficie, pygame.Rect(552, 80, 424, 328), "Planificação", fontes.pequena)
        self.planificacao.desenhar(superficie, self.estado.facelets, fontes.pequena if self.mostrar_letras else None)

        x, y = 556, 420
        validacao = validar(self.estado.facelets)
        livre = self.animador is None

        if self.mensagem:
            cor = cores.SUCESSO if "resolvido" in self.mensagem else cores.ERRO
            desenhar_paragrafo(superficie, self.mensagem, fontes.texto, cor, (x, y), 420)
        elif not livre:
            desenhar_texto(superficie, "Embaralhando...", fontes.texto, cores.TEXTO_SECUNDARIO, (x, y))
        elif validacao.valido:
            desenhar_texto(superficie, "Cubo válido: pronto para resolver!", fontes.texto, cores.SUCESSO, (x, y))
        else:
            desenhar_paragrafo(superficie, texto_validacao(validacao), fontes.pequena, cores.ALERTA, (x, y), 420)

        if self.lido_pela_camera and livre:
            texto = "Alguma cor errada? Clique no adesivo para trocar."
            desenhar_texto(superficie, texto, fontes.pequena, cores.TEXTO_SECUNDARIO, (x, y + 40))

        pode_resolver = livre and validacao.valido
        self.app.botao(superficie, pygame.Rect(552, 500, 206, 58), "Resolver", pygame.K_RETURN, pode_resolver, "Enter")
        self.app.botao(superficie, pygame.Rect(770, 500, 206, 58), "Guiado", pygame.K_g, pode_resolver, "G")

        desenhar_atalhos(
            self.app,
            superficie,
            [
                Atalho("E", "Embaralhar", pygame.K_e, livre),
                Atalho("C", "Câmera", pygame.K_c),
                Atalho("Z", "Zerar", pygame.K_z, livre),
                Atalho("L", "Letras", pygame.K_l),
                Atalho("V", "Vista", pygame.K_v),
                Atalho("Esc", "Rosto", pygame.K_ESCAPE),
                Atalho("Mouse", "girar"),
            ],
        )

    def _humor(self) -> str:
        if self.animador is not None:
            return "correndo"
        if self.mensagem and "resolvido" in self.mensagem:
            return "facil"
        if self.mensagem or not validar(self.estado.facelets).valido:
            return "erro"
        return humor_do_mascote(self.app, "aguardando")


# --------------------------------------------------------------------------------------------------------------
# Pensando: calcula a solução e diz se ficou fácil ou difícil


class TelaPensando(Tela):
    TEMPO_PENSANDO = 1.2
    TEMPO_VEREDITO = 1.8

    def __init__(self, app: App, guiado: bool = False) -> None:
        super().__init__(app)
        self.guiado = guiado
        self.solucao: Solucao | None = None

    @property
    def facil(self) -> bool:
        return self.solucao is not None and self.solucao.quantidade <= LIMITE_FACIL

    def ao_entrar(self) -> None:
        if self.app.sessao:
            self.app.sessao.reiniciar_marco()

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN and self.solucao is not None and self.tempo >= self.TEMPO_PENSANDO:
            self._seguir()

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if self.solucao is None:
            self._calcular()
        elif self.tempo >= self.TEMPO_PENSANDO + self.TEMPO_VEREDITO:
            self._seguir()

    def _calcular(self) -> None:
        try:
            self.solucao = resolver(self.app.estado)
        except CuboInvalidoError as erro:
            tela = TelaCubo(self.app, lido_pela_camera=self.app.sessao is not None)
            tela.mensagem = str(erro)
            self.app.ir_para(tela)
            return

        sessao = self.app.sessao

        if sessao is not None:
            sessao.marcar("calculo")
            sessao.solucao = str(self.solucao)
            sessao.movimentos = self.solucao.quantidade

    def _seguir(self) -> None:
        assert self.solucao is not None
        proxima = TelaGuiada if self.guiado else TelaSolucao
        self.app.ir_para(proxima(self.app, self.solucao))

    def desenhar(self, superficie: pygame.Surface) -> None:
        largura, _ = superficie.get_size()
        fontes = self.app.fontes

        if self.solucao is None or self.tempo < self.TEMPO_PENSANDO:
            humor, titulo, cor = "pensando", "Deixa eu pensar...", cores.TEXTO
            subtitulo = "Procurando o caminho mais curto."
        elif self.facil:
            humor, titulo, cor = "facil", "Essa é fácil!", cores.SUCESSO
            subtitulo = f"Só {self.solucao.quantidade} movimentos."
        else:
            humor, titulo, cor = "dificil", "Essa vai dar trabalho!", cores.ALERTA
            subtitulo = f"{self.solucao.quantidade} movimentos."

        desenhar_rosto(superficie, (largura // 2, 200), 280, self.app.tempo, humor)
        painel = pygame.Rect(0, 0, 520, 150)
        painel.midtop = (largura // 2, 420)
        desenhar_painel(superficie, painel, "Solução", fontes.pequena)
        desenhar_texto(superficie, titulo, fontes.titulo, cor, (largura // 2, 448), "midtop")
        desenhar_texto(superficie, subtitulo, fontes.texto, cores.TEXTO_SECUNDARIO, (largura // 2, 504), "midtop")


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
        self.planificacao = Planificacao(812, 424, 15)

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
        x = 612
        desenhar_painel(superficie, pygame.Rect(592, 64, 420, 342), "Passo a passo", fontes.pequena)

        desenhar_texto(superficie, str(atual) if atual else "OK", fontes.gigante, cores.DESTAQUE, (x, 80))
        desenhar_texto(superficie, f"Passo {min(feitos + 1, total)} de {total}", fontes.texto, cores.TEXTO, (x, 190))
        desenhar_barra_progresso(superficie, pygame.Rect(x, 230, 380, 14), feitos / total if total else 1.0)

        if self.app.sessao:
            decorrido = self.app.sessao.tempo_total_s + (0 if self.animador.terminou else self.tempo)
            desenhar_texto(superficie, formatar_tempo(decorrido), fontes.texto, cores.TEXTO_SECUNDARIO, (x, 256))

        if self.animador.pausado:
            desenhar_texto(superficie, "PAUSADO", fontes.texto, cores.ALERTA, (x + 380, 256), "topright")

        self._desenhar_sequencia(superficie, x, 300, feitos)
        self.planificacao.desenhar(superficie, self.animador.estado.facelets)
        humor = "aguardando" if self.animador.pausado else "correndo"
        desenhar_rosto(superficie, (690, 500), 110, self.app.tempo, humor)
        pausado = self.animador.pausado
        desenhar_atalhos(
            self.app,
            superficie,
            [
                Atalho("Espaço", "Continuar" if pausado else "Pausar", pygame.K_SPACE),
                Atalho("N", "Próximo", pygame.K_n, pausado),
                Atalho("-", "Mais devagar", pygame.K_MINUS, self.velocidade > 0),
                Atalho("+", "Mais rápido", pygame.K_EQUALS, self.velocidade < len(self._DURACOES) - 1),
                Atalho("Esc", "Parar", pygame.K_ESCAPE),
            ],
        )

    def _desenhar_sequencia(self, superficie: pygame.Surface, x0: int, y0: int, feitos: int) -> None:
        fonte = self.app.fontes.texto
        x, y = x0, y0

        for i, movimento in enumerate(self.solucao.movimentos):
            texto = str(movimento)
            largura = fonte.size(texto)[0] + 14

            if x + largura > x0 + 380:
                x, y = x0, y + 32

            cor = cores.TEXTO_SECUNDARIO if i < feitos else cores.TEXTO
            retangulo = pygame.Rect(x, y, largura, 28)

            if i == feitos:
                pygame.draw.rect(superficie, cores.PRINCIPAL, retangulo, border_radius=6)
                cor = cores.FUNDO

            desenhar_texto(superficie, texto, fonte, cor, retangulo.center, "center")
            x += largura + 4


# --------------------------------------------------------------------------------------------------------------
# Resolução guiada: a pessoa gira o cubo de verdade junto com a tela, um movimento por vez


class TelaGuiada(Tela):
    _AREA_3D = pygame.Rect(0, 60, 560, 520)
    _DURACAO_MOVIMENTO = 0.9
    _PAUSA_ENTRE_REPETICOES = 0.6

    def __init__(self, app: App, solucao: Solucao) -> None:
        super().__init__(app)
        self.solucao = solucao
        self.estado = app.estado  # estado antes do movimento atual
        self.indice = 0
        self.comecou = False
        self.arrastando = False
        self.animador: AnimadorCubo | None = None
        self.espera = 0.0

    @property
    def total(self) -> int:
        return len(self.solucao.movimentos)

    def evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self.arrastando = self._AREA_3D.collidepoint(self.app.posicao_base(evento.pos))
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.arrastando = False
        elif evento.type == pygame.MOUSEMOTION and self.arrastando:
            self.app.vista.girar_vista(evento.rel[0] * 0.01, evento.rel[1] * 0.01)
        elif evento.type == pygame.KEYDOWN:
            self._tecla(evento.key)

    def _tecla(self, tecla: int) -> None:
        if tecla == pygame.K_ESCAPE:
            self.app.estado = self.estado
            self.app.ir_para(TelaCubo(self.app))
        elif tecla == pygame.K_v:
            self.app.vista.reiniciar_vista()
        elif tecla in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RIGHT):
            self.avancar()
        elif tecla in (pygame.K_BACKSPACE, pygame.K_LEFT):
            self.voltar()

    def avancar(self) -> None:
        """Começa, ou marca o movimento atual como feito e passa para o próximo."""
        if not self.comecou:
            self.comecou = True
            if self.app.sessao:
                self.app.sessao.reiniciar_marco()
        else:
            self.estado = self.estado.aplicar(self.solucao.movimentos[self.indice])
            self.indice += 1

        if self.indice >= self.total:
            self._terminar()
            return

        self._repetir_animacao()

    def voltar(self) -> None:
        if self.indice == 0:
            return

        self.indice -= 1
        self.estado = self.estado.aplicar(self.solucao.movimentos[self.indice].inverso())
        self._repetir_animacao()

    def _repetir_animacao(self) -> None:
        movimento = self.solucao.movimentos[self.indice]
        self.animador = AnimadorCubo(self.estado, [movimento], self._DURACAO_MOVIMENTO)
        self.espera = 0.0

    def _terminar(self) -> None:
        if self.app.sessao:
            self.app.sessao.marcar("execucao")

        self.app.estado = self.estado
        self.app.ir_para(TelaResultado(self.app))

    def atualizar(self, dt: float) -> None:
        super().atualizar(dt)

        if self.animador is None:
            return

        self.animador.atualizar(dt)

        if self.animador.terminou:
            self.espera += dt

            if self.espera >= self._PAUSA_ENTRE_REPETICOES:
                self._repetir_animacao()

    def desenhar(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        desenhar_texto(superficie, "Resolução guiada", fontes.titulo, cores.TEXTO, (24, 18))

        if self.animador is not None and not self.animador.terminou:
            facelets, animacao = self.estado.facelets, self.animador.animacao()
        else:
            # Entre uma repetição e outra, mostra o cubo já com o movimento feito.
            facelets, animacao = (self.animador.estado if self.animador else self.estado).facelets, None

        self.app.vista.desenhar(superficie, facelets, (290, 330), 400, animacao)
        desenhar_painel(
            superficie, pygame.Rect(580, 64, 432, 384), "Movimento" if self.comecou else "Preparar", fontes.pequena
        )

        if self.comecou:
            self._desenhar_passo(superficie)
        else:
            self._desenhar_inicio(superficie)

        humor = humor_do_mascote(self.app, "aguardando")
        desenhar_rosto(superficie, (640, 522), 96, self.app.tempo, humor)
        rotulo = "Feito, próximo" if self.comecou else "Começar"
        self.app.botao(superficie, pygame.Rect(712, 490, 300, 64), rotulo, pygame.K_SPACE, dica="Espaço")

        desenhar_atalhos(
            self.app,
            superficie,
            [
                Atalho("Backspace", "Voltar", pygame.K_BACKSPACE, self.comecou and self.indice > 0),
                Atalho("V", "Vista", pygame.K_v),
                Atalho("Esc", "Sair", pygame.K_ESCAPE),
                Atalho("Mouse", "girar o cubo"),
            ],
        )

    def _desenhar_inicio(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        x = 604
        desenhar_texto(superficie, f"{self.total} movimentos", fontes.texto, cores.TEXTO_SECUNDARIO, (x, 90))
        desenhar_texto(superficie, "Vamos resolver juntos!", fontes.titulo, cores.TEXTO, (x, 120))
        desenhar_paragrafo(superficie, POSICAO_INICIAL, fontes.texto, cores.TEXTO, (x, 190), 390)
        desenhar_paragrafo(
            superficie,
            "Eu mostro um movimento por vez. Faça no seu cubo e aperte o botão para o próximo.",
            fontes.texto,
            cores.TEXTO_SECUNDARIO,
            (x, 300),
            390,
        )

    def _desenhar_passo(self, superficie: pygame.Surface) -> None:
        fontes = self.app.fontes
        x = 604
        movimento = self.solucao.movimentos[self.indice]
        instrucao = descrever(movimento)

        desenhar_texto(superficie, f"Passo {self.indice + 1} de {self.total}", fontes.texto, cores.TEXTO, (x, 80))
        desenhar_barra_progresso(superficie, pygame.Rect(x, 112, 384, 14), self.indice / self.total)

        # Notação do movimento ao lado de um quadradinho com a cor da face que gira.
        chip = pygame.Rect(x, 150, 70, 70)
        pygame.draw.rect(superficie, cores.CORES_CUBO[movimento.face], chip, border_radius=12)
        pygame.draw.rect(superficie, cores.BORDA, chip, width=3, border_radius=12)
        desenhar_texto(
            superficie, str(movimento), fontes.gigante, cores.DESTAQUE, (chip.right + 20, chip.centery), "midleft"
        )

        y = desenhar_paragrafo(superficie, instrucao.acao, fontes.titulo, cores.TEXTO, (x, 240), 390)
        nome = cores.NOMES_CORES[movimento.face]
        detalhe = f"Face {nome}. {instrucao.detalhe}"
        desenhar_paragrafo(superficie, detalhe, fontes.texto, cores.TEXTO_SECUNDARIO, (x, y + 6), 390)

        if self.indice + 1 < self.total:
            proximo = self.solucao.movimentos[self.indice + 1]
            desenhar_texto(superficie, f"Depois: {proximo}", fontes.pequena, cores.TEXTO_SECUNDARIO, (x, 412))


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
        desenhar_rosto(superficie, (largura // 2, 104), 150, self.app.tempo, "comemorando")
        painel = pygame.Rect(0, 0, 480, 352)
        painel.midtop = (largura // 2, 222)
        desenhar_painel(superficie, painel, "Resolvido!", fontes.pequena)
        desenhar_texto(superficie, "OK — Resolvido!", fontes.titulo, cores.SUCESSO, (largura // 2, 244), "midtop")
        sessao = self.app.sessao

        if sessao is not None:
            linhas = [("Movimentos", str(sessao.movimentos)), ("Tempo total", formatar_tempo(sessao.tempo_total_s))]

            for k, (rotulo, valor) in enumerate(linhas):
                faixa = pygame.Rect(painel.x + 30, 300 + k * 58, painel.width - 60, 46)
                pygame.draw.rect(superficie, cores.PAINEL, faixa, border_radius=6)
                pygame.draw.rect(superficie, cores.TELA_BORDA, faixa, width=1, border_radius=6)
                desenhar_texto(
                    superficie,
                    rotulo.upper(),
                    fontes.pequena,
                    cores.TEXTO_BOTAO,
                    (faixa.x + 14, faixa.centery),
                    "midleft",
                )
                desenhar_texto(
                    superficie, valor, fontes.titulo, cores.TEXTO, (faixa.right - 14, faixa.centery), "midright"
                )

            detalhe = (
                f"Leitura {formatar_tempo(sessao.tempos_s['leitura'])}  ·  "
                f"Cálculo {sessao.tempos_s['calculo']:.3f} s  ·  "
                f"Execução {formatar_tempo(sessao.tempos_s['execucao'])}"
            )
            desenhar_texto(superficie, detalhe, fontes.pequena, cores.TEXTO_SECUNDARIO, (largura // 2, 424), "midtop")

        botao = pygame.Rect(0, 0, 240, 60)
        botao.midtop = (largura // 2, 476)
        self.app.botao(superficie, botao, "Continuar", pygame.K_SPACE, dica="Espaço")
