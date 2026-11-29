"""Manda un aviso suelto por Telegram. Uso: python -m servicio.aviso "texto"
Lo usa respaldo-hq-aviso.service cuando falla el respaldo diario."""
import sys

from . import registro, secretos
from .telegram import Telegram


def main() -> int:
    texto = " ".join(sys.argv[1:]) or "HQ: aviso sin texto"
    sec = secretos.leer()
    registro.configurar(secretos.valores_a_ocultar(sec))
    return 0 if Telegram(sec["TELEGRAM_BOT_TOKEN"], sec["TELEGRAM_CHAT_ID"]).enviar(texto) else 1


if __name__ == "__main__":
    sys.exit(main())
