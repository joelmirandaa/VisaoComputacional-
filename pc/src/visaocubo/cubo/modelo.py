"""Estado do cubo 3x3 em 54 facelets no formato do kociemba e os movimentos da notação padrão (RN-001).

Cada facelet tem uma posição 3D (cubinho em {-1, 0, 1}³) e uma normal. Os movimentos são rotações dessas posições,
o que garante que a convenção bate com o kociemba sem tabelas escritas à mão.
Eixos: x para a direita (R), y para cima (U), z para a frente (F).
"""

from __future__ import annotations

import random
from collections.abc import Iterable
from dataclasses import dataclass

FACES = "URFDLB"
RESOLVIDO = "".join(face * 9 for face in FACES)

Vetor = tuple[int, int, int]

NORMAIS: dict[str, Vetor] = {
    "U": (0, 1, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
    "D": (0, -1, 0),
    "L": (-1, 0, 0),
    "B": (0, 0, -1),
}

# Para cada face vista de fora: cubinho do canto superior esquerdo, direção das colunas e direção das linhas.
# U é vista com B em cima, D com F em cima e as laterais com U em cima (layout do kociemba).
_LAYOUT: dict[str, tuple[Vetor, Vetor, Vetor]] = {
    "U": ((-1, 1, -1), (1, 0, 0), (0, 0, 1)),
    "R": ((1, 1, 1), (0, 0, -1), (0, -1, 0)),
    "F": ((-1, 1, 1), (1, 0, 0), (0, -1, 0)),
    "D": ((-1, -1, 1), (1, 0, 0), (0, 0, -1)),
    "L": ((-1, 1, -1), (0, 0, 1), (0, -1, 0)),
    "B": ((1, 1, -1), (-1, 0, 0), (0, -1, 0)),
}

ROTACOES = "xyz"
_FACE_DA_ROTACAO = {"x": "R", "y": "U", "z": "F"}


@dataclass(frozen=True)
class Facelet:
    """Um adesivo: índice na string, face onde está, cubinho e normal."""

    indice: int
    face: str
    posicao: Vetor
    normal: Vetor


def _gerar_facelets() -> tuple[Facelet, ...]:
    facelets = []

    for face in FACES:
        origem, coluna, linha = _LAYOUT[face]

        for i in range(9):
            lin, col = divmod(i, 3)
            posicao = tuple(origem[k] + col * coluna[k] + lin * linha[k] for k in range(3))
            facelets.append(Facelet(len(facelets), face, posicao, NORMAIS[face]))

    return tuple(facelets)


FACELETS = _gerar_facelets()
_INDICE_POR_LUGAR = {(f.posicao, f.normal): f.indice for f in FACELETS}


def girar_vetor(vetor: Vetor, eixo: int, quartos: int) -> Vetor:
    """Gira um vetor inteiro em `quartos` x 90° no sentido anti-horário (regra da mão direita) em torno do eixo."""
    x, y, z = vetor

    for _ in range(quartos % 4):
        if eixo == 0:
            x, y, z = x, -z, y
        elif eixo == 1:
            x, y, z = z, y, -x
        else:
            x, y, z = -y, x, z

    return (x, y, z)


@dataclass(frozen=True)
class Movimento:
    """Um movimento: face (`URFDLB`) ou rotação do cubo inteiro (`xyz`) e quartos de volta horários (1, 2 ou 3)."""

    face: str
    quartos: int = 1

    def __post_init__(self) -> None:
        if self.face not in FACES + ROTACOES:
            raise ValueError(f"Face desconhecida: {self.face!r}")
        if self.quartos not in (1, 2, 3):
            raise ValueError(f"Quartos de volta inválidos: {self.quartos}")

    @classmethod
    def ler(cls, texto: str) -> Movimento:
        """Lê a notação padrão: `R`, `R'`, `R2`, `x'`..."""
        texto = texto.strip()
        sufixos = {"": 1, "2": 2, "'": 3, "’": 3, "2'": 2}

        if not texto or texto[1:] not in sufixos:
            raise ValueError(f"Movimento inválido: {texto!r}")

        return cls(texto[0], sufixos[texto[1:]])

    @property
    def eh_rotacao(self) -> bool:
        return self.face in ROTACOES

    def inverso(self) -> Movimento:
        return Movimento(self.face, 4 - self.quartos if self.quartos != 2 else 2)

    def eixo_e_camadas(self) -> tuple[int, set[int] | None, int]:
        """Eixo, camadas afetadas (coordenada no eixo; None = todas) e quartos anti-horários em torno do eixo +."""
        normal = NORMAIS[_FACE_DA_ROTACAO.get(self.face, self.face)]
        eixo = next(k for k in range(3) if normal[k] != 0)
        sinal = normal[eixo]
        camadas = None if self.eh_rotacao else {sinal}
        # Horário olhando de fora da face = -90° em torno da normal.
        return eixo, camadas, (-self.quartos * sinal) % 4

    def __str__(self) -> str:
        return self.face + {1: "", 2: "2", 3: "'"}[self.quartos]


def _calcular_permutacao(movimento: Movimento) -> tuple[int, ...]:
    """Permutação `p` em que o novo estado é `novo[i] = velho[p[i]]`."""
    eixo, camadas, quartos = movimento.eixo_e_camadas()
    permutacao = list(range(54))

    for facelet in FACELETS:
        if camadas is None or facelet.posicao[eixo] in camadas:
            destino = _INDICE_POR_LUGAR[
                (girar_vetor(facelet.posicao, eixo, quartos), girar_vetor(facelet.normal, eixo, quartos))
            ]
            permutacao[destino] = facelet.indice

    return tuple(permutacao)


_PERMUTACOES = {
    str(Movimento(face, quartos)): _calcular_permutacao(Movimento(face, quartos))
    for face in FACES + ROTACOES
    for quartos in (1, 2, 3)
}


def ler_sequencia(sequencia: str | Movimento | Iterable[Movimento | str]) -> list[Movimento]:
    """Aceita `"R U R'"`, um Movimento ou uma lista de movimentos/strings."""
    if isinstance(sequencia, Movimento):
        return [sequencia]
    if isinstance(sequencia, str):
        return [Movimento.ler(parte) for parte in sequencia.split()]
    return [m if isinstance(m, Movimento) else Movimento.ler(m) for m in sequencia]


def formatar_sequencia(movimentos: Iterable[Movimento]) -> str:
    return " ".join(str(m) for m in movimentos)


@dataclass(frozen=True)
class EstadoCubo:
    """Estado imutável do cubo: 54 letras `URFDLB` na ordem do kociemba."""

    facelets: str = RESOLVIDO

    def __post_init__(self) -> None:
        if len(self.facelets) != 54 or any(c not in FACES for c in self.facelets):
            raise ValueError("O estado precisa ter 54 letras entre U, R, F, D, L, B.")

    def aplicar(self, sequencia: str | Movimento | Iterable[Movimento | str]) -> EstadoCubo:
        atual = self.facelets

        for movimento in ler_sequencia(sequencia):
            permutacao = _PERMUTACOES[str(movimento)]
            atual = "".join(atual[i] for i in permutacao)

        return EstadoCubo(atual)

    def face(self, face: str) -> str:
        inicio = FACES.index(face) * 9
        return self.facelets[inicio : inicio + 9]

    def esta_resolvido(self) -> bool:
        """Cada face com uma cor só (vale em qualquer orientação do cubo)."""
        return all(len(set(self.face(f))) == 1 for f in FACES)

    def com_facelet(self, indice: int, cor: str) -> EstadoCubo:
        return EstadoCubo(self.facelets[:indice] + cor + self.facelets[indice + 1 :])


def embaralhar(quantidade: int = 20, gerador: random.Random | None = None) -> list[Movimento]:
    """Embaralhamento aleatório sem repetir a face anterior nem alternar faces opostas três vezes (ex.: R L R)."""
    gerador = gerador or random.Random()
    opostas = {"U": "D", "D": "U", "R": "L", "L": "R", "F": "B", "B": "F"}
    movimentos: list[Movimento] = []

    while len(movimentos) < quantidade:
        face = gerador.choice(FACES)

        if movimentos and movimentos[-1].face == face:
            continue
        if len(movimentos) >= 2 and movimentos[-1].face == opostas[face] and movimentos[-2].face == face:
            continue

        movimentos.append(Movimento(face, gerador.choice((1, 2, 3))))

    return movimentos
