"""Ponto de entrada: `python -m visaocubo`."""

from visaocubo import __version__


def main() -> None:
    """Inicia a aplicação. Na fase 0 só confirma que o pacote está instalado."""
    print(f"VisãoCubo v{__version__} — esqueleto pronto. Próximo passo: simulador visual (fase 1).")


if __name__ == "__main__":
    main()
