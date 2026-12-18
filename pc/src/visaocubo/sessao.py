"""Tempos e registro de cada execução (RN-004, RNF-013)."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Sessao:
    origem: str  # "camera" ou "simulador"
    modo: str = "automatico"  # "automatico" (a tela anima) ou "guiado" (a pessoa gira o cubo junto)
    inicio: datetime = field(default_factory=datetime.now)
    estado_lido: str = ""
    solucao: str = ""
    movimentos: int = 0
    tempos_s: dict[str, float] = field(default_factory=lambda: {"leitura": 0.0, "calculo": 0.0, "execucao": 0.0})
    _marco: float = field(default_factory=time.perf_counter, repr=False)

    def marcar(self, etapa: str) -> None:
        """Soma ao tempo da etapa o tempo desde o último marco."""
        agora = time.perf_counter()
        self.tempos_s[etapa] = self.tempos_s.get(etapa, 0.0) + agora - self._marco
        self._marco = agora

    def reiniciar_marco(self) -> None:
        self._marco = time.perf_counter()

    @property
    def tempo_total_s(self) -> float:
        return sum(self.tempos_s.values())

    def salvar(self, pasta: Path) -> Path:
        pasta.mkdir(parents=True, exist_ok=True)
        arquivo = pasta / f"{self.inicio:%Y%m%d-%H%M%S}.json"
        dados = {
            "inicio": self.inicio.isoformat(timespec="seconds"),
            "origem": self.origem,
            "modo": self.modo,
            "estado_lido": self.estado_lido,
            "solucao": self.solucao.split(),
            "movimentos": self.movimentos,
            "tempos_s": {k: round(v, 2) for k, v in self.tempos_s.items()},
            "resultado": "resolvido",
        }
        arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        return arquivo


def formatar_tempo(segundos: float) -> str:
    minutos, resto = divmod(segundos, 60)
    return f"{int(minutos):02d}:{resto:04.1f}"
