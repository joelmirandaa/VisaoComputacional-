"""Configuração lida do `.env` na raiz do repositório (modelo em `.env.example`)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PASTA_PC = Path(__file__).resolve().parents[2]
PASTA_RAIZ = PASTA_PC.parent


def _texto(nome: str, padrao: str) -> str:
    return os.getenv(nome, padrao).split("#")[0].strip() or padrao


def _inteiro(nome: str, padrao: int) -> int:
    try:
        return int(_texto(nome, str(padrao)))
    except ValueError:
        return padrao


def _booleano(nome: str, padrao: bool) -> bool:
    return _texto(nome, str(padrao)).lower() in ("1", "true", "sim", "yes")


@dataclass(frozen=True)
class Config:
    camera_indice: int = 0
    camera_largura: int = 640
    camera_altura: int = 480
    tela_largura: int = 1024
    tela_altura: int = 640
    tela_cheia: bool = False
    sessoes_pasta: Path = PASTA_PC / "dados" / "sessoes"


def carregar_config() -> Config:
    load_dotenv(PASTA_RAIZ / ".env")
    return Config(
        camera_indice=_inteiro("CAMERA_INDICE", 0),
        camera_largura=_inteiro("CAMERA_LARGURA", 640),
        camera_altura=_inteiro("CAMERA_ALTURA", 480),
        tela_largura=_inteiro("TELA_LARGURA", 1024),
        tela_altura=_inteiro("TELA_ALTURA", 640),
        tela_cheia=_booleano("TELA_CHEIA", False),
        sessoes_pasta=PASTA_PC / _texto("SESSOES_PASTA", "dados/sessoes"),
    )
