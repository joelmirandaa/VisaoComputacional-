"""Textos da resolução guiada: cada movimento explicado para quem resolve o cubo na mão junto com a tela.

O cubo fica seguro do mesmo jeito da leitura: branco em cima e verde de frente. Assim cada face tem um lugar fixo
(topo, base, frente, trás, direita, esquerda) e o sentido do giro pode ser dito do ponto de vista de quem segura.
"""

from __future__ import annotations

from dataclasses import dataclass

from visaocubo.cubo import Movimento

POSICAO_INICIAL = "Segure o cubo com o branco em cima e o verde de frente para você. Não troque mais a posição."

_LUGAR = {"U": "o TOPO", "D": "a BASE", "F": "a FRENTE", "B": "a face de TRÁS", "R": "a DIREITA", "L": "a ESQUERDA"}

# Sentido de cada face num giro horário (olhando para ela de fora), dito do ponto de vista de quem segura o cubo.
_HORARIO = {
    "U": "para a esquerda",
    "D": "para a direita",
    "F": "no sentido horário",
    "B": "no sentido anti-horário (olhando de frente)",
    "R": "para cima",
    "L": "para baixo",
}
_ANTI_HORARIO = {
    "U": "para a direita",
    "D": "para a esquerda",
    "F": "no sentido anti-horário",
    "B": "no sentido horário (olhando de frente)",
    "R": "para baixo",
    "L": "para cima",
}


@dataclass(frozen=True)
class Instrucao:
    acao: str  # frase principal, ex.: "Gire a DIREITA para cima"
    detalhe: str  # quanto girar


def descrever(movimento: Movimento) -> Instrucao:
    """Explica um movimento de face (`URFDLB`) em português simples."""
    if movimento.eh_rotacao:
        raise ValueError("A resolução guiada só usa movimentos de face.")

    lugar = _LUGAR[movimento.face]

    if movimento.quartos == 2:
        return Instrucao(f"Gire {lugar} meia volta", "2 quartos de volta: tanto faz o sentido.")
    if movimento.quartos == 1:
        return Instrucao(f"Gire {lugar} {_HORARIO[movimento.face]}", "1 quarto de volta.")
    return Instrucao(f"Gire {lugar} {_ANTI_HORARIO[movimento.face]}", "1 quarto de volta.")
