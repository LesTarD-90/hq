"""Servicio hq (fase 1): bot de Telegram (/estado, /gasto, /ayuda), ping a healthchecks
cada 5 minutos y avisos de gasto. No llama a ninguna IA ni tiene código de órdenes.

Salida 78 = secrets/.env falta o está mal: systemd no reintenta (RestartPreventExitStatus=78).
"""
from __future__ import annotations

import logging
import os
import shutil
import signal
import re
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

from llm import gasto, precios, router
from . import registro, secretos
from .telegram import Telegram, despachar

log = logging.getLogger("hq")
UNIDADES_CAJA = ("hq-caja.service", "hq-caja.path")
COLA_CAJA = Path(__file__).resolve().parent.parent / "datos" / "sandbox" / "cola"
REINICIO_CAJA = ("ssh -t homelab2 'sudo systemctl reset-failed hq-caja.service hq-caja.path "
                 "&& sudo systemctl restart hq-caja.path'")


def estado_caja(correr=subprocess.run) -> dict:
    """Estado del sandbox sin sudo (F3-04). Que una corrida termine en error es normal (las
    estrategias detenidas por la caja dejan hq-caja.service en `failed`): solo es falla que el
    .path quede en `failed` o que systemd frene el servicio por arranques (`start-limit-hit`)."""
    unidades: dict[str, dict] = {}
    try:
        r = correr(["systemctl", "show", *UNIDADES_CAJA, "-p", "Id", "-p", "ActiveState", "-p", "Result"],
                   capture_output=True, text=True, timeout=10)
        for bloque in r.stdout.strip().split("\n\n"):
            d = dict(l.split("=", 1) for l in bloque.splitlines() if "=" in l)
            if d.get("Id"):
                unidades[d["Id"]] = d
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        en_cola = sum(1 for p in COLA_CAJA.iterdir() if re.match(r"^\d{14}-[0-9a-f]{8}$", p.name))
    except OSError:
        en_cola = None
    ruta = unidades.get("hq-caja.path", {})
    srv = unidades.get("hq-caja.service", {})
    caidas = []
    if ruta.get("ActiveState") == "failed":
        caidas.append(f"hq-caja.path ({ruta.get('Result')})")
    if srv.get("Result") == "start-limit-hit":
        caidas.append("hq-caja.service (frenado por arranques)")
    return {"unidades": {k: v.get("ActiveState", "?") for k, v in unidades.items()},
            "ultima_corrida": srv.get("Result"), "en_cola": en_cola, "falla": bool(caidas), "caidas": caidas}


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
        self.caja_avisada = False
        self.coord = None                  # Coordinador (F4-01); lo crea su hilo
        self.coord_ciclo: datetime | None = None
        self.coord_error: str | None = None
        gasto.abrir().close()  # crea el esquema si falta

    # ---- comandos ----
    def cmd_ayuda(self, args=()) -> str:
        return ("HQ — comandos:\n"
                "/estado  servidor, servicio, healthchecks y llaves cargadas\n"
                "/gasto   gasto de IA del mes contra los topes\n"
                "/reserva <proveedor> <monto>  habilita reserva este mes (tope en presupuesto.yaml)\n"
                "/idea <texto>  deja una idea para el Coordinador\n"
                "/ideas   la cola y en qué paso va cada una\n"
                "/si N · /no N  aprobar o cancelar la idea N\n"
                "/seguir N  sigue una idea detenida por gasto (una vez)\n"
                "/modo [normal|confirmar_todas]  regla de aprobación\n"
                "/ayuda   esta lista\n\n"
                "HQ no tiene código de órdenes. Las IAs proponen y el motor decide.")

    def cmd_estado(self, args=()) -> str:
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
                f"registro.db: {tam:.2f} MB\n" + self._texto_caja() + self._texto_intentos()
                + self._texto_schwab() + self._texto_coordinador() + self._texto_bloqueados())

    # ---- Coordinador (F4-01) ----
    def _texto_coordinador(self) -> str:
        from coordinador.pasos import leer_config
        if not leer_config().get("activo"):
            return "\nCoordinador: apagado (falta el ensayo general)"
        if self.coord_ciclo is None:
            return "\nCoordinador: el hilo no arrancó" + (f" ({self.coord_error})" if self.coord_error else "")
        hace = int((datetime.now(timezone.utc) - self.coord_ciclo).total_seconds())
        vivo = "vivo" if hace < 600 else "SIN CICLOS"
        return f"\nCoordinador: hilo {vivo} (último ciclo hace {hace} s)" + (
            f" · último error: {self.coord_error}" if self.coord_error else "")

    def _cmd_coord(self, nombre: str):
        def cmd(args):
            from coordinador.pasos import leer_config
            if not leer_config().get("activo") or self.coord is None:
                return "El Coordinador todavía no está activo (falta el ensayo general)."
            return getattr(self.coord, nombre)(args)
        return cmd

    def cmd_idea_texto(self, texto: str) -> str:
        """/idea con el texto tal cual (con sus saltos de línea)."""
        from coordinador.pasos import leer_config
        if not leer_config().get("activo") or self.coord is None:
            return "El Coordinador todavía no está activo (falta el ensayo general)."
        cuerpo = texto.split(None, 1)[1] if len(texto.split(None, 1)) > 1 else ""
        return self.coord.cmd_idea(cuerpo)

    def crear_coordinador(self):
        from coordinador import estado as c_estado
        from coordinador.pasos import Coordinador, ia_real, leer_config
        from motor import corrida
        from motor import registro as reg_motor
        cfg = leer_config()
        ensayo = gasto.DB_POR_DEFECTO.parent / "ensayo"
        ensayo.mkdir(mode=0o750, exist_ok=True)
        return Coordinador(con=c_estado.abrir(), reg=reg_motor.abrir(), ia=ia_real(cfg),
                           ejecutor=corrida.ejecutor_caja, avisar=self.tg.enviar, cfg=cfg,
                           reg_ensayo=reg_motor.abrir(ensayo / "registro.db"))

    def ciclo_coordinador(self) -> None:
        """Un ciclo. Una excepción aquí se anota y no tumba el hilo ni los demás (ajuste 11 de Claude)."""
        try:
            if self.coord is None:
                self.coord = self.crear_coordinador()
                self.coord.arrancar()
            self.coord.reanudar_mes()
            self.coord.tick()
            self.coord_error = None
        except Exception as e:  # noqa: BLE001
            log.exception("error en el ciclo del Coordinador")
            self.coord_error = f"{type(e).__name__}: {str(e)[:200]}"
        finally:
            self.coord_ciclo = datetime.now(timezone.utc)

    def bucle_coordinador(self) -> None:
        from coordinador.pasos import leer_config
        while not self.parar.is_set():
            cfg = leer_config()
            if cfg.get("activo"):
                self.ciclo_coordinador()
            self.parar.wait(int(cfg.get("intervalo_s", 30)))

    def _texto_schwab(self) -> str:
        """F3-10: solo los días que le quedan al token de Schwab (lee la fecha, nunca los tokens)."""
        try:
            from fuentes import schwab
            d = schwab.dias_restantes()
        except Exception:  # noqa: BLE001
            log.exception("no se pudo leer el estado de Schwab")
            return "\nSchwab: no disponible"
        if d is None:
            return "\nSchwab: sin login"
        return f"\nSchwab: al token le quedan {d:.1f} días" if d > 0 else "\nSchwab: token vencido (hace falta login)"

    def _texto_intentos(self) -> str:
        """Intentos usados / presupuesto por conjunto de datos (F3-06)."""
        try:
            from motor import registro as reg_motor
            con = reg_motor.abrir()
            try:
                uso = reg_motor.uso_por_conjunto(con)
            finally:
                con.close()
        except Exception:  # noqa: BLE001
            log.exception("no se pudo leer el uso de intentos")
            return "\nintentos: no disponible"
        if not uso:
            return "\nintentos: ninguno todavía"
        return "".join(f"\nintentos {u['conjunto'].split(':')[-1]}: {u['usados']} / {u['presupuesto']}" for u in uso)

    def _texto_caja(self) -> str:
        e = estado_caja()
        u = ", ".join(f"{k.split('.')[-1]} {v}" for k, v in e["unidades"].items()) or "desconocido"
        cola = "?" if e["en_cola"] is None else e["en_cola"]
        ultima = {"success": "ok", "exit-code": "error (normal si la caja detuvo la estrategia)"}.get(
            e.get("ultima_corrida") or "", e.get("ultima_corrida") or "—")
        return (f"sandbox: {u} · última corrida: {ultima} · en cola: {cola}"
                + ("  ⚠️ EN FALLA: " + ", ".join(e["caidas"]) if e["falla"] else ""))

    def revisar_caja(self) -> None:
        """Si hq-caja.service o hq-caja.path quedan en failed, un aviso por episodio."""
        e = estado_caja()
        if not e["falla"]:
            self.caja_avisada = False
        self.coord = None                  # Coordinador (F4-01); lo crea su hilo
        self.coord_ciclo: datetime | None = None
        self.coord_error: str | None = None
            return
        if self.caja_avisada:
            return
        caidas = e["caidas"]
        if self.tg.enviar("HQ: el sandbox quedó en falla (" + ", ".join(caidas) + "). Las corridas no "
                          "avanzan. Para reiniciarlo, después de revisar el log:\n" + REINICIO_CAJA):
            self.caja_avisada = True
            log.warning("sandbox en falla: %s (aviso enviado)", ", ".join(caidas))

    def _texto_bloqueados(self) -> str:
        conn = gasto.abrir()
        try:
            b = gasto.modelos_bloqueados(conn)
        finally:
            conn.close()
        return ("\nModelos bloqueados: " + ", ".join(f"{p}/{m}" for p, m in b)) if b else ""

    def cmd_reserva(self, args) -> str:
        if len(args) != 2:
            return "Uso: /reserva <anthropic|openai|gemini> <monto en dólares>, por ejemplo /reserva openai 2"
        proveedor = args[0].lower()
        try:
            monto = round(float(args[1].replace(",", ".").lstrip("$")), 2)
        except ValueError:
            return "Monto inválido. Ejemplo: /reserva openai 2"
        conn = gasto.abrir()
        try:
            queda = gasto.habilitar_reserva(conn, self.presupuesto, gasto.mes_ny(), proveedor, monto,
                                            "telegram")
        except ValueError as e:
            return f"No se habilitó la reserva: {e}"
        finally:
            conn.close()
        log.info("reserva habilitada por Telegram: %s $%.2f", proveedor, monto)
        return (f"Reserva habilitada: ${monto:.2f} para {proveedor} este mes. "
                f"Quedan ${queda:.2f} de reserva sin habilitar.")

    def cmd_gasto(self, args=()) -> str:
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

    def aviso_precios_mensual(self) -> None:
        """En los primeros días de cada mes (NY), una vez: revisar precios.yaml."""
        ahora = datetime.now(gasto.NY)
        if ahora.day > 7:
            return
        conn = gasto.abrir()
        try:
            aviso = {"mes": ahora.strftime("%Y-%m"), "proveedor": "precios", "umbral": 0}
            cur = conn.execute("INSERT OR IGNORE INTO avisos_gasto VALUES (?, 'precios', 0, ?)",
                               (aviso["mes"], datetime.now(timezone.utc).isoformat(timespec="seconds")))
            conn.commit()
            if cur.rowcount == 1 and not self.tg.enviar(
                    "HQ: mes nuevo. Revisar config/precios.yaml contra las páginas oficiales "
                    "(Anthropic, OpenAI y Gemini) y anotar la fecha de consulta."):
                gasto.desmarcar_aviso(conn, aviso)
        finally:
            conn.close()

    def revisar_modelos(self) -> None:
        """Al arrancar: los modelos aprobados que ya no salen en models.list quedan bloqueados."""
        try:
            disponibles = router.listar_modelos(self.sec)
            conn = gasto.abrir()
            try:
                nuevos = router.revisar_modelos(conn, precios.leer(), disponibles)
            finally:
                conn.close()
        except Exception:
            log.exception("error revisando modelos")
            return
        if nuevos:
            self.tg.enviar("HQ: estos modelos aprobados ya no aparecen en la lista de la API y quedan "
                           "BLOQUEADOS: " + ", ".join(nuevos) + ". Revisar precios.yaml.")
            log.warning("modelos bloqueados: %s", ", ".join(nuevos))
        sin_lista = [p for p, ids in disponibles.items() if ids is None]
        if sin_lista:
            log.warning("no se pudo revisar la lista de modelos de: %s", ", ".join(sin_lista))

    def bucle_periodico(self) -> None:
        self.revisar_modelos()
        while not self.parar.is_set():
            self.ping()
            for tarea in (self.revisar_avisos, self.aviso_precios_mensual, self.revisar_caja):
                try:
                    tarea()
                except Exception:
                    log.exception("error en %s", tarea.__name__)
            self.parar.wait(INTERVALO_PING)

    def bucle_telegram(self) -> None:
        comandos = {"/estado": self.cmd_estado, "/gasto": self.cmd_gasto, "/reserva": self.cmd_reserva,
                    "/ayuda": self.cmd_ayuda, "/start": self.cmd_ayuda,
                    "/ideas": self._cmd_coord("cmd_ideas"), "/si": self._cmd_coord("cmd_si"),
                    "/no": self._cmd_coord("cmd_no"), "/seguir": self._cmd_coord("cmd_seguir"),
                    "/modo": self._cmd_coord("cmd_modo")}
        espera = 5
        while not self.parar.is_set():
            try:
                for msg in self.tg.recibir(espera=25):
                    texto = msg.get("text", "")
                    if texto.split(None, 1)[:1] and texto.split(None, 1)[0].split("@")[0].lower() == "/idea":
                        resp = self.cmd_idea_texto(texto)
                    else:
                        resp = despachar(texto, comandos)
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
                 threading.Thread(target=self.bucle_telegram, name="telegram", daemon=True),
                 threading.Thread(target=self.bucle_coordinador, name="coordinador", daemon=True)]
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
