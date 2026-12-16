"""Paleta da interface e cores do cubo (docs/design/guia-de-design.md, seção 3)."""

Rgb = tuple[int, int, int]

PRINCIPAL: Rgb = (34, 211, 238)
SECUNDARIA: Rgb = (167, 139, 250)
DESTAQUE: Rgb = (250, 204, 21)
FUNDO: Rgb = (15, 23, 42)
PAINEL: Rgb = (30, 41, 59)
TEXTO: Rgb = (241, 245, 249)
TEXTO_SECUNDARIO: Rgb = (148, 163, 184)
BORDA: Rgb = (0, 0, 0)
SUCESSO: Rgb = (34, 197, 94)
ALERTA: Rgb = (245, 158, 11)
ERRO: Rgb = (239, 68, 68)

# Esquema ocidental: U branco, F verde.
CORES_CUBO: dict[str, Rgb] = {
    "U": (255, 255, 255),
    "R": (196, 30, 58),
    "F": (0, 158, 96),
    "D": (255, 213, 0),
    "L": (255, 88, 0),
    "B": (0, 81, 186),
}

NOMES_CORES: dict[str, str] = {
    "U": "branco",
    "R": "vermelho",
    "F": "verde",
    "D": "amarelo",
    "L": "laranja",
    "B": "azul",
}

NOMES_CORES_PLURAL: dict[str, str] = {
    "U": "brancos",
    "R": "vermelhos",
    "F": "verdes",
    "D": "amarelos",
    "L": "laranja",
    "B": "azuis",
}


def escurecer(cor: Rgb, fator: float) -> Rgb:
    return (int(cor[0] * fator), int(cor[1] * fator), int(cor[2] * fator))
