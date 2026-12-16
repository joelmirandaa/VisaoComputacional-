"""Validação de um estado lido: verifica se é um cubo que existe de verdade (RN-002)."""

from __future__ import annotations

from dataclasses import dataclass

from visaocubo.cubo.modelo import FACELETS, FACES, Vetor

# Ordem das peças igual à do kociemba.
_POSICOES_QUINAS: tuple[Vetor, ...] = (
    (1, 1, 1),
    (-1, 1, 1),
    (-1, 1, -1),
    (1, 1, -1),
    (1, -1, 1),
    (-1, -1, 1),
    (-1, -1, -1),
    (1, -1, -1),
)
_POSICOES_ARESTAS: tuple[Vetor, ...] = (
    (1, 1, 0),
    (0, 1, 1),
    (-1, 1, 0),
    (0, 1, -1),
    (1, -1, 0),
    (0, -1, 1),
    (-1, -1, 0),
    (0, -1, -1),
    (1, 0, 1),
    (-1, 0, 1),
    (-1, 0, -1),
    (1, 0, -1),
)


def _produto_vetorial(a: Vetor, b: Vetor) -> Vetor:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _produto_escalar(a: Vetor, b: Vetor) -> int:
    return sum(x * y for x, y in zip(a, b, strict=True))


def _facelets_da_quina(posicao: Vetor) -> tuple[int, int, int]:
    """Os 3 facelets da quina em sentido horário (visto de fora), começando pelo de U ou D."""
    pecas = [f for f in FACELETS if f.posicao == posicao]
    topo = next(f for f in pecas if f.normal[1] != 0)
    outros = [f for f in pecas if f is not topo]

    if _produto_escalar(_produto_vetorial(topo.normal, outros[0].normal), posicao) > 0:
        outros.reverse()

    return (topo.indice, outros[0].indice, outros[1].indice)


def _facelets_da_aresta(posicao: Vetor) -> tuple[int, int]:
    """Os 2 facelets da aresta, começando pelo de referência (U/D; nas arestas do meio, F/B)."""
    pecas = sorted(
        (f for f in FACELETS if f.posicao == posicao),
        key=lambda f: (f.normal[1] == 0, f.normal[2] == 0),
    )
    return (pecas[0].indice, pecas[1].indice)


QUINAS = tuple(_facelets_da_quina(p) for p in _POSICOES_QUINAS)
ARESTAS = tuple(_facelets_da_aresta(p) for p in _POSICOES_ARESTAS)
_CORES_QUINAS = tuple(tuple(FACELETS[i].face for i in q) for q in QUINAS)
_CORES_ARESTAS = tuple(tuple(FACELETS[i].face for i in a) for a in ARESTAS)


@dataclass(frozen=True)
class ResultadoValidacao:
    """Resultado da validação. `codigo` é estável para testes; `motivo` é a mensagem para o usuário.

    Quando `face` vem preenchida, `motivo` tem o marcador `{cor}`, que a interface troca pelo nome da cor.
    """

    valido: bool
    codigo: str = "ok"
    motivo: str = ""
    face: str | None = None


def _paridade(permutacao: list[int]) -> int:
    visitados = [False] * len(permutacao)
    trocas = 0

    for inicio in range(len(permutacao)):
        tamanho = 0
        i = inicio

        while not visitados[i]:
            visitados[i] = True
            i = permutacao[i]
            tamanho += 1

        if tamanho > 0:
            trocas += tamanho - 1

    return trocas % 2


def validar(facelets: str) -> ResultadoValidacao:
    """Verifica contagem de cores, centros, peças, torção das quinas, inversão das arestas e paridade."""
    if len(facelets) != 54 or any(c not in FACES for c in facelets):
        return ResultadoValidacao(False, "formato", "O estado precisa ter 54 adesivos com cores conhecidas.")

    for face in FACES:
        quantidade = facelets.count(face)

        if quantidade != 9:
            return ResultadoValidacao(False, "contagem", f"Achei {quantidade} adesivos {{cor}} (deveriam ser 9).", face)

    for k, face in enumerate(FACES):
        if facelets[9 * k + 4] != face:
            return ResultadoValidacao(False, "centros", "Os centros das faces estão fora de ordem.")

    quinas_pecas, quinas_torcao = [], []

    for indices in QUINAS:
        cores = [facelets[i] for i in indices]
        topo = [k for k, cor in enumerate(cores) if cor in "UD"]

        if len(topo) != 1:
            return ResultadoValidacao(False, "quina", "Existe uma quina com cores impossíveis.")

        girada = tuple(cores[topo[0] :] + cores[: topo[0]])

        if girada not in _CORES_QUINAS:
            return ResultadoValidacao(False, "quina", "Existe uma quina com cores impossíveis.")

        quinas_pecas.append(_CORES_QUINAS.index(girada))
        quinas_torcao.append(topo[0])

    arestas_pecas, arestas_inversao = [], []

    for indices in ARESTAS:
        cores = tuple(facelets[i] for i in indices)

        if cores in _CORES_ARESTAS:
            arestas_pecas.append(_CORES_ARESTAS.index(cores))
            arestas_inversao.append(0)
        elif cores[::-1] in _CORES_ARESTAS:
            arestas_pecas.append(_CORES_ARESTAS.index(cores[::-1]))
            arestas_inversao.append(1)
        else:
            return ResultadoValidacao(False, "aresta", "Existe uma aresta com cores impossíveis.")

    if len(set(quinas_pecas)) != 8:
        return ResultadoValidacao(False, "quina_repetida", "Há uma quina repetida (e outra faltando).")
    if len(set(arestas_pecas)) != 12:
        return ResultadoValidacao(False, "aresta_repetida", "Há uma aresta repetida (e outra faltando).")
    if sum(quinas_torcao) % 3 != 0:
        return ResultadoValidacao(False, "torcao", "Uma quina está torcida: confira as cores das quinas.")
    if sum(arestas_inversao) % 2 != 0:
        return ResultadoValidacao(False, "inversao", "Uma aresta está invertida: confira as cores das arestas.")
    if _paridade(quinas_pecas) != _paridade(arestas_pecas):
        return ResultadoValidacao(False, "paridade", "Duas peças estão trocadas: confira as cores lidas.")

    return ResultadoValidacao(True)
