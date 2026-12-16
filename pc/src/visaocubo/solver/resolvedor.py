"""Calcula a solução de um estado válido com o algoritmo de duas fases de Kociemba (RF-004, RNF-001)."""

from __future__ import annotations

import time
from dataclasses import dataclass

import kociemba

from visaocubo.cubo import EstadoCubo, Movimento, formatar_sequencia, ler_sequencia, validar


class CuboInvalidoError(ValueError):
    """O estado não é um cubo possível; a mensagem explica o motivo (RN-002)."""


@dataclass(frozen=True)
class Solucao:
    movimentos: tuple[Movimento, ...]
    tempo_calculo_s: float

    @property
    def quantidade(self) -> int:
        """Número de movimentos em HTM: `U2` conta 1 (RN-004)."""
        return len(self.movimentos)

    def __str__(self) -> str:
        return formatar_sequencia(self.movimentos)


def resolver(estado: EstadoCubo) -> Solucao:
    """Valida e resolve. Lança CuboInvalidoError se o estado não for possível."""
    resultado = validar(estado.facelets)

    if not resultado.valido:
        raise CuboInvalidoError(resultado.motivo)

    inicio = time.perf_counter()

    if estado.esta_resolvido():
        return Solucao((), time.perf_counter() - inicio)

    texto = kociemba.solve(estado.facelets)
    return Solucao(tuple(ler_sequencia(texto)), time.perf_counter() - inicio)
