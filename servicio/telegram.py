"""Bot de Telegram mínimo (API HTTP directa con httpx). Solo atiende al chat de Lestard."""
from __future__ import annotations

import logging
from typing import Callable

import httpx

log = logging.getLogger("hq.telegram")
LIMITE_TEXTO = 4000  # Telegram corta en 4096


class Telegram:
    def __init__(self, token: str, chat_id: str, cliente: httpx.Client | None = None):
        self._base = f"https://api.telegram.org/bot{token}"
        self.chat_id = str(chat_id)
        self._http = cliente or httpx.Client(timeout=httpx.Timeout(40.0, connect=10.0))
        self._offset: int | None = None

    def enviar(self, texto: str) -> bool:
        try:
            r = self._http.post(f"{self._base}/sendMessage",
                                data={"chat_id": self.chat_id, "text": texto[:LIMITE_TEXTO],
                                      "disable_web_page_preview": "true"})
            r.raise_for_status()
            return True
        except httpx.HTTPError as e:
            log.warning("no se pudo enviar mensaje a Telegram: %s", type(e).__name__)
            return False

    def recibir(self, espera: int = 25) -> list[dict]:
        """Long polling. Devuelve solo mensajes del chat autorizado."""
        params = {"timeout": espera, "allowed_updates": '["message"]'}
        if self._offset is not None:
            params["offset"] = self._offset
        r = self._http.get(f"{self._base}/getUpdates", params=params, timeout=espera + 15)
        r.raise_for_status()
        mensajes = []
        for upd in r.json().get("result", []):
            self._offset = upd["update_id"] + 1
            msg = upd.get("message") or {}
            if str((msg.get("chat") or {}).get("id")) != self.chat_id:
                log.info("mensaje ignorado: chat no autorizado")
                continue
            mensajes.append(msg)
        return mensajes


def despachar(texto: str, comandos: dict[str, Callable[[list[str]], str]]) -> str | None:
    """'/reserva@HqBot openai 2' -> comandos['/reserva'](['openai', '2']). Desconocido -> ayuda."""
    if not texto or not texto.startswith("/"):
        return None
    partes = texto.split()
    cmd = partes[0].split("@")[0].lower()
    if cmd in comandos:
        return comandos[cmd](partes[1:])
    return "Comando desconocido.\n\n" + comandos["/ayuda"]([])
