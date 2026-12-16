"""Ponto de entrada: `python -m visaocubo` (ou o comando `visaocubo`)."""

import logging

from visaocubo.config import carregar_config


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    # Importado aqui para `--help`/testes não abrirem janela nem carregarem o pygame à toa.
    from visaocubo.interface.app import App

    App(carregar_config()).executar()


if __name__ == "__main__":
    main()
