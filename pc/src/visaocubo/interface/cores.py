"""Paleta da interface e cores do cubo (docs/design/guia-de-design.md, seção 3)."""

Rgb = tuple[int, int, int]

PRINCIPAL: Rgb = (34, 211, 238)
SECUNDARIA: Rgb = (167, 139, 250)
DESTAQUE: Rgb = (247, 186, 30)  # amarelo-âmbar das presilhas, do hover e do movimento atual
FUNDO: Rgb = (40, 44, 51)  # grafite
PAINEL: Rgb = (9, 40, 68)  # azul escuro de áreas internas (barras, células vazias)

# Painel "de nave": moldura escura com borda clara e tela azul com linhas.
MOLDURA: Rgb = (22, 25, 30)
MOLDURA_CLARA: Rgb = (74, 81, 92)
TELA_TOPO: Rgb = (18, 82, 132)
TELA_BASE: Rgb = (8, 38, 66)
TELA_BORDA: Rgb = (64, 156, 214)

# Botões: azul (normal), amarelo (hover), azul escuro afundado (pressionado), cinza (desativado).
BOTAO_TOPO: Rgb = (52, 156, 226)
BOTAO_BASE: Rgb = (18, 88, 156)
BOTAO_BORDA: Rgb = (132, 208, 255)
BOTAO_HOVER_TOPO: Rgb = (255, 210, 74)
BOTAO_HOVER_BASE: Rgb = (226, 146, 12)
TEXTO_BOTAO: Rgb = (205, 240, 255)
TEXTO_BOTAO_HOVER: Rgb = (58, 38, 0)
TEXTO: Rgb = (241, 245, 249)
TEXTO_SECUNDARIO: Rgb = (148, 163, 184)
BORDA: Rgb = (0, 0, 0)
SUCESSO: Rgb = (34, 197, 94)
ALERTA: Rgb = (245, 158, 11)
ERRO: Rgb = (239, 68, 68)

# Esquema ocidental (U branco, F verde), com a face L preta no lugar da laranja para não confundir com o vermelho.
# O preto é desenhado em cinza bem escuro para o adesivo não sumir nas bordas pretas.
CORES_CUBO: dict[str, Rgb] = {
    "U": (255, 255, 255),
    "R": (196, 30, 58),
    "F": (0, 158, 96),
    "D": (255, 213, 0),
    "L": (50, 50, 50),
    "B": (0, 81, 186),
}

NOMES_CORES: dict[str, str] = {
    "U": "branco",
    "R": "vermelho",
    "F": "verde",
    "D": "amarelo",
    "L": "preto",
    "B": "azul",
}

NOMES_CORES_PLURAL: dict[str, str] = {
    "U": "brancos",
    "R": "vermelhos",
    "F": "verdes",
    "D": "amarelos",
    "L": "pretos",
    "B": "azuis",
}


def escurecer(cor: Rgb, fator: float) -> Rgb:
    return (int(cor[0] * fator), int(cor[1] * fator), int(cor[2] * fator))
