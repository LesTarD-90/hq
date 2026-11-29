"""Logging del servicio hq: va al journal (stdout) y tapa cualquier secreto."""
from __future__ import annotations

import logging
import sys


class FormatoSinSecretos(logging.Formatter):
    """Reemplaza en el texto final (mensaje + traceback) cada valor secreto por <oculto>."""

    def __init__(self, ocultar: list[str], fmt: str):
        super().__init__(fmt)
        self.ocultar = list(ocultar)

    def format(self, record: logging.LogRecord) -> str:
        texto = super().format(record)
        for v in self.ocultar:
            texto = texto.replace(v, "<oculto>")
        return texto


def configurar(ocultar: list[str]) -> None:
    manejador = logging.StreamHandler(sys.stdout)
    manejador.setFormatter(FormatoSinSecretos(ocultar, "%(levelname)s %(name)s: %(message)s"))
    raiz = logging.getLogger()
    raiz.handlers[:] = [manejador]
    raiz.setLevel(logging.INFO)
    # httpx registra la URL de cada pedido, y la de Telegram lleva el token: no se registra.
    for ruidoso in ("httpx", "httpcore", "anthropic", "openai", "google_genai"):
        logging.getLogger(ruidoso).setLevel(logging.WARNING)
