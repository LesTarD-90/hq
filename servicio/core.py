"""Servicio hq (fase 1): bot de Telegram (/estado, /gasto, /ayuda), ping a healthchecks
cada 5 minutos y avisos de gasto. No llama a ninguna IA ni tiene código de órdenes.

Salida 78 = secrets/.env falta o está mal: systemd no reintenta (RestartPreventExitStatus=78).
"""
from __future__ import annotations

import logging
import os
import shutil
import signal
import socket
import sys
import threading
import time
from datetime import datetime, timezone

import httpx

from llm import gasto
from . import registro, secretos
from .telegram import Telegram, despachar

log = logging.getLogger("hq")
INTERVALO_PING = 300      # 5 min
SALIDA_CONFIG = 78


class Servicio:
    def __init__(self, sec: dict[str, str]):
        self.sec = sec
        self.tg = Telegram(sec["TELEGRAM_BOT_TOKEN"], sec["TELEGRAM_CHAT_ID"])
        self.http = httpx.Client(timeout=15)
        self.parar = threading.Event()
        self.inicio = datetime.now(timezone.utc)
        self.ultimo_ping: tuple[datetime, bool] | None = None
        self.presupuesto = gasto.leer_presupuesto()
        gasto.abrir().close()  # crea el esquema si falta

    # ---- comandos ----
    def cmd_ayuda(self) -> str:
        return ("HQ — comandos:\n"
                "/estado  servidor, servicio, healthchecks y llaves cargadas\n"
                "/gasto   gasto de IA del mes contra los topes\n"
                "/ayuda   esta lista\n\n"
                "Fase 1: HQ no llama a IAs por su cuenta y no tiene código de órdenes.")

    def cmd_estado(self) -> str:
        ahora = datetime.now(timezone.utc)
        horas = (ahora - self.inicio).total_seconds() / 3600
        c1, c5, _ = os.getloadavg()
        mem = _meminfo()
        disco = shutil.disk_usage("/home")
        if self.ultimo_ping:
            t, ok = self.ultimo_ping
            ping = f"{'ok' if ok else 'FALLÓ'} hace {int((ahora - t).total_seconds() // 60)} min"
        else:
            ping = "todavía no"
        llaves = ", ".join(f"{k.split('_')[0].lower()}: {'sí' if self.sec.get(k) else 'no'}"
                           for k in secretos.LLAVES_IA)
        try:
            tam = os.path.getsize(gasto.DB_POR_DEFECTO) / 1e6
        except OSError:
            tam = 0.0
        return (f"HQ en {socket.gethostname()} — activo hace {horas:.1f} h\n"
                f"Carga: {c1:.2f} / {c5:.2f}  ·  RAM libre: {mem:.1f} GB  ·  "
                f"disco libre: {disco.free / 1e9:.0f} GB\n"
                f"healthchecks: {ping}\n"
                f"Llaves de IA cargadas — {llaves}\n"
                f"registro.db: {tam:.2f} MB")

    def cmd_gasto(self) -> str:
        conn = gasto.abrir()
        try:
            return gasto.texto_gasto(conn, self.presupuesto, gasto.mes_ny())
        finally:
            conn.close()

    # ---- tareas ----
    def ping(self) -> None:
        try:
            self.http.get(self.sec["HEALTHCHECKS_PING_URL"]).raise_for_status()
            ok = True
        except httpx.HTTPError as e:
            log.warning("ping a healthchecks falló: %s", type(e).__name__)
            ok = False
        self.ultimo_ping = (datetime.now(timezone.utc), ok)

    def revisar_avisos(self) -> None:
        conn = gasto.abrir()
        try:
            for a in gasto.avisos_pendientes(conn, self.presupuesto, gasto.mes_ny()):
                if a["umbral"] >= 100:
                    txt = (f"HQ: {a['proveedor']} llegó al tope (${a['gasto']:.2f} de "
                           f"${a['tope']:.0f}). Las llamadas quedan BLOQUEADAS hasta el mes que viene.")
                else:
                    txt = (f"HQ: {a['proveedor']} va en {a['umbral']}% del tope "
                           f"(${a['gasto']:.2f} de ${a['tope']:.0f}).")
                if self.tg.enviar(txt):
                    log.info("aviso de gasto enviado: %s %s%%", a["proveedor"], a["umbral"])
                else:
                    # no salió: se desmarca para reintentar en la próxima vuelta (5 min)
                    gasto.desmarcar_aviso(conn, a)
                    log.warning("aviso de gasto no enviado, se reintenta: %s %s%%",
                                a["proveedor"], a["umbral"])
        finally:
            conn.close()

    def bucle_periodico(self) -> None:
        while not self.parar.is_set():
            self.ping()
            try:
                self.revisar_avisos()
            except Exception:
                log.exception("error revisando avisos de gasto")
            self.parar.wait(INTERVALO_PING)

    def bucle_telegram(self) -> None:
        comandos = {"/estado": self.cmd_estado, "/gasto": self.cmd_gasto,
                    "/ayuda": self.cmd_ayuda, "/start": self.cmd_ayuda}
        espera = 5
        while not self.parar.is_set():
            try:
                for msg in self.tg.recibir(espera=25):
                    resp = despachar(msg.get("text", ""), comandos)
                    if resp:
                        self.tg.enviar(resp)
                espera = 5
            except Exception as e:
                log.warning("Telegram: %s; reintento en %s s", type(e).__name__, espera)
                self.parar.wait(espera)
                espera = min(espera * 2, 300)

    def correr(self) -> None:
        signal.signal(signal.SIGTERM, lambda *_: self.parar.set())
        signal.signal(signal.SIGINT, lambda *_: self.parar.set())
        hilos = [threading.Thread(target=self.bucle_periodico, name="periodico", daemon=True),
                 threading.Thread(target=self.bucle_telegram, name="telegram", daemon=True)]
        for h in hilos:
            h.start()
        llaves = sum(1 for k in secretos.LLAVES_IA if self.sec.get(k))
        self.tg.enviar(f"HQ arrancó en {socket.gethostname()}. Llaves de IA cargadas: {llaves} de 3. "
                       "Escribe /ayuda.")
        log.info("servicio hq arrancado")
        self.parar.wait()
        log.info("servicio hq detenido")


def _meminfo() -> float:
    try:
        with open("/proc/meminfo") as f:
            for linea in f:
                if linea.startswith("MemAvailable:"):
                    return int(linea.split()[1]) / 1e6
    except OSError:
        pass
    return 0.0


def main() -> None:
    try:
        sec = secretos.leer()
    except (secretos.ErrorSecretos, OSError) as e:
        registro.configurar([])
        log.error("configuración inválida: %s", e)
        sys.exit(SALIDA_CONFIG)
    registro.configurar(secretos.valores_a_ocultar(sec))
    en_entorno = secretos.llaves_en_entorno()
    if en_entorno:
        log.warning("hay llaves de IA en el entorno del proceso (no deberían): %s", ", ".join(en_entorno))
    Servicio(sec).correr()
