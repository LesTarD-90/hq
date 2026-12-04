"""El Coordinador (F4-01): lleva cada idea por el camino de la Biblia §4 con pasos fijos.

Cada paso lee los archivos de la idea (datos/ideas/Ixxxx/), hace una cosa y guarda su resultado
antes de pasar al siguiente. Si HQ se cae, la idea retoma el paso que no terminó. Las IAs reciben solo
texto (sin herramientas, red ni archivos); lo que devuelven se valida con `esquemas` y nunca se ejecuta
fuera de `hq-caja`.

Dependencias inyectadas (los tests usan IAs y caja falsas):
- ia(papel, prompt, prefijo, tarea, topes_extra) -> objeto con .texto y .costo_usd
- ejecutor(trabajo, src, barras) -> dict de la caja (motor.corrida.ejecutor_caja en producción)
- avisar(texto): Telegram a Lestard
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

import numpy as np
import yaml

from llm import router
from motor import corrida, datos, registro, simulacion

from . import comprobaciones, contexto, esquemas, estado

log = logging.getLogger("hq.coordinador")
RAIZ = Path(__file__).resolve().parent.parent
NY = ZoneInfo("America/New_York")
LEJOS = "9999-12-31T00:00:00+00:00"
SESIONES_ENSAYO = 2265            # ~9 años de sesiones, como el tramo de trabajo


def leer_config(ruta: Path = RAIZ / "config" / "coordinador.yaml") -> dict:
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def sha(texto: str | bytes) -> str:
    return hashlib.sha256(texto.encode() if isinstance(texto, str) else texto).hexdigest()


def ia_real(cfg: dict):
    """La IA de producción: todo pasa por llm.router.pedir con sus topes."""
    def llamar(papel, prompt, prefijo, tarea, topes_extra):
        p = cfg["papeles"][papel]
        return router.pedir(tarea, p["proveedor"], p["modelo"], prompt, prefijo_fijo=prefijo,
                            max_salida=int(p["max_salida"]), topes_extra=topes_extra, esfuerzo=p.get("esfuerzo"))
    return llamar


class Espera(Exception):
    """El paso no puede seguir ahora (la idea ya quedó en el estado que corresponde)."""


@dataclass
class Coordinador:
    con: object                                   # datos/coordinador.db
    reg: object                                   # registro.db (o el del ensayo)
    ia: Callable
    ejecutor: Callable
    avisar: Callable[[str], object] = lambda t: None
    cfg: dict = field(default_factory=leer_config)
    prompts: Path = contexto.PROMPTS
    carpeta_ideas: Path = estado.IDEAS
    carpeta_hipotesis: Path = estado.HIPOTESIS
    reg_ensayo: object | None = None
    disponibles: dict | None = None
    cargar_barras: Callable = datos.cargar
    buscar_fichas: Callable | None = None
    reloj: Callable[[], datetime] = lambda: datetime.now(timezone.utc)

    # ------------------------------------------------------------------ utilidades
    def carpeta(self, iid: str) -> Path:
        d = self.carpeta_ideas / iid
        d.mkdir(parents=True, exist_ok=True)
        return d

    def leer(self, iid: str, nombre: str, como_json: bool = False):
        t = (self.carpeta(iid) / nombre).read_text(encoding="utf-8")
        return json.loads(t) if como_json else t

    def guardar(self, iid: str, nombre: str, contenido) -> str:
        if not isinstance(contenido, str):
            contenido = json.dumps(contenido, ensure_ascii=False, indent=1, default=float)
        p = self.carpeta(iid) / nombre
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(contenido, encoding="utf-8")
        tmp.replace(p)
        return sha(contenido)

    def existe(self, iid: str, nombre: str) -> bool:
        return (self.carpeta(iid) / nombre).exists()

    def _disp(self) -> dict:
        if self.disponibles is None:
            self.disponibles = datos.disponibles()
        return self.disponibles

    def _iso(self, t: datetime) -> str:
        return t.astimezone(timezone.utc).isoformat(timespec="seconds")

    def _dia_ny(self) -> tuple[str, str]:
        """[inicio, fin) del día de Nueva York de ahora, en UTC: "la noche" (decisión de Lestard)."""
        d = self.reloj().astimezone(NY).date()
        ini = datetime(d.year, d.month, d.day, tzinfo=NY)
        return self._iso(ini), self._iso(ini + timedelta(days=1))

    def _registro(self, idea: dict):
        return self.reg_ensayo if idea["ensayo"] else self.reg

    # ------------------------------------------------------------------ llamadas a IA
    def _tope_idea(self, idea: dict) -> float:
        return float(self.cfg["topes"]["por_idea_usd"]) + float(idea["tope_extra_usd"])

    def llamar(self, idea: dict, papel: str, prompt: str, validar: Callable, pid: int, llamadas: list):
        """Llama a una IA y valida su respuesta. Si no cumple el esquema, una vuelta con el error.
        Devuelve lo validado, o lanza FueraDeEsquema tras la vuelta."""
        iid = idea["id"]
        pre = contexto.prefijo(self.prompts)
        ini, _ = self._dia_ny()
        topes = [{"nombre": f"idea {iid}", "prefijo": f"coord:{iid}:", "tope": self._tope_idea(idea)}]
        if not idea["ensayo"]:
            # El ensayo tiene su propio tope, que fija Lestard (retomar-ensayo --tope-extra); los del mes siguen.
            topes.append({"nombre": "día del Coordinador", "prefijo": "coord:",
                          "tope": float(self.cfg["topes"]["por_dia_usd"]), "desde_utc": ini})
        vueltas = int(self.cfg["reintentos"]["vueltas_esquema"])
        texto_prompt = prompt
        for vuelta in range(vueltas + 1):
            tarea = f"coord:{iid}:{papel}:{pid}.{vuelta}"
            r = self.ia(papel, texto_prompt, pre, tarea, topes)      # TopeAlcanzado/ErrorProveedor suben
            costo = float(getattr(r, "costo_usd", 0.0) or 0.0)
            llamadas.append({"papel": papel, "tarea": tarea, "id": getattr(r, "id_llamada", None), "costo_usd": costo})
            self._sumar_gasto(idea, costo)
            # Respuesta cruda, para poder ver qué escribió la IA si algo falla (ensayo F4-01).
            crudas = self.carpeta(iid) / "respuestas"
            crudas.mkdir(exist_ok=True)
            (crudas / f"{papel}-{pid}.{vuelta}.txt").write_text(r.texto or "", encoding="utf-8")
            resumen = getattr(r, "resumen_razonamiento", "") or ""
            if resumen:      # solo el resumen que el proveedor da sin costo extra; el razonamiento no se guarda
                (crudas / f"{papel}-{pid}.{vuelta}.razonamiento.txt").write_text(resumen, encoding="utf-8")
            salida, maximo = getattr(getattr(r, "uso", None), "salida", None), self.cfg["papeles"][papel]["max_salida"]
            cortada = getattr(r, "cortada", None)
            if cortada is None:
                cortada = salida is not None and salida >= int(maximo)
            if cortada:
                # Cortada por el límite: repetir con el mismo límite solo vuelve a cortarse.
                raise esquemas.FueraDeEsquema(f"la respuesta de {papel} se cortó al llegar a max_salida "
                                              f"({maximo} tokens); no se repite con el mismo límite")
            try:
                return validar(r.texto)
            except esquemas.FueraDeEsquema as e:
                if vuelta == vueltas:
                    raise
                texto_prompt = prompt + ("\n\nTu respuesta anterior no cumplía el formato obligatorio: "
                                         f"{e}. Vuelve a responder completa y con el formato exacto.")

    def _sumar_gasto(self, idea: dict, costo: float) -> None:
        antes = float(estado.idea(self.con, idea["id"])["gasto_usd"])
        despues = antes + costo
        estado.actualizar(self.con, idea["id"], gasto_usd=despues)
        tope = self._tope_idea(idea)
        f = float(self.cfg["topes"]["aviso_fraccion"])
        if antes < f * tope <= despues:
            self.avisar(f"HQ: la idea {idea['id']} lleva ${despues:.2f} de ${tope:.2f} ({int(100 * f)} % de su tope).")

    # ------------------------------------------------------------------ bucle
    def arrancar(self) -> None:
        """Al arrancar HQ: los pasos que quedaron a medias se repiten."""
        n = estado.cerrar_pasos_colgados(self.con)
        if n:
            log.warning("%s pasos quedaron a medias por una caída; se retoman", n)

    def tick(self) -> int:
        """Avanza un paso cada idea que pueda avanzar. Devuelve cuántas avanzaron."""
        hechas = 0
        for idea in estado.pendientes(self.con, self._iso(self.reloj())):
            try:
                if self.avanzar(idea["id"]):
                    hechas += 1
            except Exception as e:  # noqa: BLE001 — una idea rota no detiene a las demás
                log.exception("idea %s: error inesperado en el paso %s", idea["id"], idea["paso"])
                self._fallo(idea, f"error inesperado en el paso {idea['paso']}: {type(e).__name__}: {e}")
        return hechas

    def avanzar(self, iid: str) -> bool:
        idea = estado.idea(self.con, iid)
        if idea["estado"] in estado.FINALES:
            return False
        paso = idea["paso"]
        if idea["estado"] == "esperando_reintento":
            estado.actualizar(self.con, iid, estado="en_curso", espera_hasta_utc=None)
            idea = estado.idea(self.con, iid)
        pid = estado.empezar_paso(self.con, iid, paso)
        llamadas, trabajos = [], []
        try:
            salida = getattr(self, f"paso_{paso}")(idea, pid, llamadas, trabajos)
        except Espera as e:
            estado.cerrar_paso(self.con, pid, "ok", llamadas=llamadas, trabajos=trabajos, error=f"espera: {e}")
            return False
        except router.TopeTarea as e:
            estado.cerrar_paso(self.con, pid, "error", llamadas=llamadas, error=str(e))
            estado.actualizar(self.con, iid, estado="detenida_por_gasto", motivo=str(e))
            self.avisar(f"HQ: la idea {iid} se detuvo por gasto ({e}). /seguir {iid[1:].lstrip('0')} sube "
                        f"su tope ${self.cfg['topes']['seguir_extra_usd']:.2f} una vez; /no la cancela.")
            return False
        except router.TopeAlcanzado as e:
            estado.cerrar_paso(self.con, pid, "error", llamadas=llamadas, error=str(e))
            estado.actualizar(self.con, iid, estado="detenida_por_gasto", motivo=f"tope del mes: {e}")
            self.avisar(f"HQ: la idea {iid} se detuvo: se acabó el tope del mes ({e}). Sigue sola el mes "
                        "que viene, o con /seguir después de un /reserva.")
            return False
        except router.ErrorProveedor as e:
            estado.cerrar_paso(self.con, pid, "error", llamadas=llamadas, error=f"IA: {e}")
            self._reintento(idea, f"una IA no respondió en el paso {paso}: {e}")
            return False
        except esquemas.FueraDeEsquema as e:
            estado.cerrar_paso(self.con, pid, "error", llamadas=llamadas, error=f"esquema: {e}")
            self._fuera_de_esquema(idea, paso, str(e))
            return False
        except contexto.FaltanPrompts as e:
            estado.cerrar_paso(self.con, pid, "error", error=str(e))
            self._fallo(idea, f"{e} (los escribe Claude)")
            return False
        estado.cerrar_paso(self.con, pid, "ok", salida_sha256=salida, llamadas=llamadas, trabajos=trabajos)
        if estado.idea(self.con, iid)["fallos_ia"]:
            estado.actualizar(self.con, iid, fallos_ia=0)
        return True

    def correr_idea(self, iid: str, maximo: int = 60) -> dict:
        """Avanza una idea mientras pueda (tests y ensayo)."""
        for _ in range(maximo):
            idea = estado.idea(self.con, iid)
            if idea["estado"] != "en_curso" and not (
                    idea["estado"] in ("esperando_confirmacion", "esperando_reintento", "esperando_cupo")
                    and (idea["espera_hasta_utc"] or "") <= self._iso(self.reloj())):
                break
            if not self.avanzar(iid) and estado.idea(self.con, iid)["estado"] != "en_curso":
                break
        return estado.idea(self.con, iid)

    # ------------------------------------------------------------------ fallos
    def _fallo(self, idea: dict, motivo: str, aviso: str | None = None) -> None:
        estado.actualizar(self.con, idea["id"], estado="fallo_tecnico", motivo=motivo[:2000])
        self.avisar(aviso or f"HQ: la idea {idea['id']} quedó en fallo técnico en el paso {idea['paso']}: {motivo[:600]}")

    def _necesita(self, idea: dict, motivo: str) -> None:
        estado.actualizar(self.con, idea["id"], estado="necesita_lestard", motivo=motivo[:4000])
        self.avisar(f"HQ: la idea {idea['id']} necesita a Lestard (paso {idea['paso']}):\n{motivo[:3000]}")

    def _reintento(self, idea: dict, motivo: str) -> None:
        esperas = [int(x) for x in self.cfg["reintentos"]["ia_esperas_s"]]
        n = int(estado.idea(self.con, idea["id"])["fallos_ia"])
        if n >= len(esperas):
            estado.actualizar(self.con, idea["id"], fallos_ia=0)
            self._fallo(idea, motivo + f" ({n + 1} veces seguidas)")
            return
        hasta = self._iso(self.reloj() + timedelta(seconds=esperas[n]))
        estado.actualizar(self.con, idea["id"], estado="esperando_reintento", espera_hasta_utc=hasta,
                          fallos_ia=n + 1, motivo=motivo)

    def _fuera_de_esquema(self, idea: dict, paso: str, err: str) -> None:
        if paso == "codigo":                       # cuenta como uno de los arreglos
            self._arreglo(idea, [{"comprobacion": "formato", "error": err}])
        elif paso == "critica":                    # no debería llegar aquí: la crítica lo maneja sola
            self._fallo(idea, err)
        else:
            self._necesita(idea, f"la respuesta de la IA no cumple el formato tras la vuelta: {err}")

    # ------------------------------------------------------------------ paso 1: fichas
    def paso_fichas(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        bloques = [("idea", idea["texto"]),
                   ("simbolos_y_marcos_con_datos", {m: sorted(s) for m, s in self._disp().items()}),
                   ("fichas_del_curso", contexto.fichas_del_curso(
                       idea["texto"], int(self.cfg["largos"]["fichas_curso_max"]),
                       int(self.cfg["largos"]["fichas_curso_resultados"]), self.buscar_fichas) or "(ninguna)"),
                   ("ejemplo_de_formato", contexto.ejemplo_m001())]
        if idea["vueltas_fichas"] and self.existe(iid, "ambiguedades.json"):
            bloques.append(("ambiguedades_a_corregir", self.leer(iid, "ambiguedades.json", True)))
            bloques.append(("hipotesis_anterior", self.leer(iid, "hipotesis.md")))
        prompt = contexto.armar("fichas", bloques, self.prompts)
        v = int(self.cfg["intentos"]["variantes_max"])
        r = self.llamar(idea, "fichas", prompt, lambda t: esquemas.fichas(t, self._disp(), v), pid, llamadas)
        self.guardar(iid, "fuente.md", r["fuente"])
        self.guardar(iid, "hipotesis.md", r["hipotesis"])
        h = self.guardar(iid, "spec.json", r["spec"])
        if r["spec"]["no_se_puede"]:
            self._necesita(idea, "la IA dice que la idea no se puede escribir dentro de los límites: "
                           + r["spec"]["no_se_puede"])
            return h
        estado.actualizar(self.con, iid, paso="ambiguedades")
        return h

    # ------------------------------------------------------------------ paso 2: ambigüedades
    def paso_ambiguedades(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        prompt = contexto.armar("ambiguedades", [("idea", idea["texto"]), ("hipotesis", self.leer(iid, "hipotesis.md")),
                                                 ("spec", self.leer(iid, "spec.json", True))], self.prompts)
        r = self.llamar(idea, "ambiguedades", prompt, esquemas.ambiguedades, pid, llamadas)
        h = self.guardar(iid, "ambiguedades.json", r)
        if r["ambiguedades"] or r["mira_el_futuro"]:
            if idea["vueltas_fichas"] < int(self.cfg["reintentos"]["vueltas_fichas"]):
                estado.actualizar(self.con, iid, paso="fichas", vueltas_fichas=idea["vueltas_fichas"] + 1)
            else:
                lista = "\n".join(f"- {a['regla']}: {a['pregunta']} ({' / '.join(a['lecturas'])})"
                                  for a in r["ambiguedades"])
                lista += "".join(f"\n- mira el futuro: {a['regla']}: {a['por_que']}" for a in r["mira_el_futuro"])
                estado.actualizar(self.con, iid, paso="ambiguedades")
                self._necesita(idea, "siguen reglas ambiguas después de una vuelta:\n" + lista)
            return h
        estado.actualizar(self.con, iid, paso="aprobacion")
        return h

    # ------------------------------------------------------------------ paso 3: aprobación
    def paso_aprobacion(self, idea, pid, llamadas, trabajos) -> str | None:
        iid = idea["id"]
        if idea["origen"] == "lestard" or idea["ensayo"]:
            estado.actualizar(self.con, iid, paso="casos")
            return None
        if idea["estado"] == "esperando_aprobacion":
            raise Espera("esperando /si o /no")
        s = self.leer(iid, "spec.json", True)
        estado.actualizar(self.con, iid, estado="esperando_aprobacion")
        self.avisar(f"HQ: una IA propone la idea {iid}: {s['titulo']}\n" + self._entendida(s)
                    + f"\n\n/si {self._n(iid)} para probarla, /no {self._n(iid)} para descartarla.")
        raise Espera("pedida la aprobación")

    # ------------------------------------------------------------------ paso 4a: casos
    def paso_casos(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        s = self.leer(iid, "spec.json", True)
        prompt = contexto.armar("casos", [("hipotesis", self.leer(iid, "hipotesis.md")), ("spec", s)], self.prompts,
                                marco=s["marco"])
        c = self.cfg["casos"]
        r = self.llamar(idea, "casos", prompt, lambda t: esquemas.casos(
            t, s, c["minimo"], c["maximo"], c["barras_min"], c["barras_max"], c["barras_total"],
            diario=c.get("diario")), pid, llamadas)
        h = self.guardar(iid, "casos.json", {"casos": r})
        estado.actualizar(self.con, iid, paso="codigo")
        return h

    # ------------------------------------------------------------------ paso 4b: código
    def paso_codigo(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        bloques = [("hipotesis", self.leer(iid, "hipotesis.md")), ("spec", self.leer(iid, "spec.json", True)),
                   ("casos", self.leer(iid, "casos.json", True))]
        extra = ""
        if idea["arreglos"] and self.existe(iid, "estrategia.py"):
            bloques += [("codigo_anterior", self.leer(iid, "estrategia.py")),
                        ("fallos", self.leer(iid, "fallos.json", True))]
            extra = ("Tu código falló así (salida de la caja o del comparador de HQ). Arréglalo. No cambies "
                     "la hipótesis para que un caso pase; si el caso estaba mal, dilo en NOTAS.")
        prompt = contexto.armar("codigo", bloques, self.prompts, extra)
        src = self.llamar(idea, "codigo", prompt, esquemas.codigo, pid, llamadas)
        h = self.guardar(iid, "estrategia.py", src)
        estado.actualizar(self.con, iid, paso="comprobaciones")
        return h

    # ------------------------------------------------------------------ paso 4c: comprobaciones
    def paso_comprobaciones(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        src = self.leer(iid, "estrategia.py")
        s = self.leer(iid, "spec.json", True)
        casos = self.leer(iid, "casos.json", True)["casos"]
        fallos = comprobaciones.correr_casos(src, s, casos, self.ejecutor, trabajos.append)
        sim = comprobaciones.comprobar_simulado(src, s, self.ejecutor, self.cfg)
        fallos += sim["fallos"]
        self.guardar(iid, "reglas_operacion.json", comprobaciones.reglas_operacion(s, sim["decisiones"], sim["barras"]))
        h = self.guardar(iid, "comprobaciones.json", {"fallos": fallos, "casos": len(casos),
                                                      "codigo_sha256": sha(src)})
        if fallos:
            self._arreglo(idea, fallos)
            return h
        estado.actualizar(self.con, iid, paso="confirmacion")
        return h

    def _arreglo(self, idea: dict, fallos: list[dict]) -> None:
        iid = idea["id"]
        self.guardar(iid, "fallos.json", fallos[:30])
        if idea["arreglos"] < int(self.cfg["reintentos"]["arreglos_codigo"]):
            estado.actualizar(self.con, iid, paso="codigo", arreglos=idea["arreglos"] + 1)
            return
        estado.actualizar(self.con, iid, paso="comprobaciones")
        casos = self.leer(iid, "casos.json", True)["casos"] if self.existe(iid, "casos.json") else []
        s = self.leer(iid, "spec.json", True)
        lineas = []
        for f in fallos[:5]:
            if "esperado" in f:
                tipo, k = f["regla"].split(":")
                regla = s["reglas"]["precisiones" if tipo == "precision" else tipo][int(k) - 1]
                lineas.append(f"- caso «{f['nombre']}», regla {f['regla']} («{regla[:200]}»), barra {f['inicio']}: "
                              f"el caso (lectura de quien escribió los casos) espera {f['esperado']:g}; el código "
                              f"(lectura de quien programó) da {f['obtenido']:g}.")
            else:
                lineas.append(f"- {f.get('comprobacion', 'caso')}: {str(f.get('error'))[:300]}")
        self._fallo(idea, "el código no pasa las comprobaciones tras "
                    f"{self.cfg['reintentos']['arreglos_codigo']} arreglos",
                    aviso=f"HQ: la idea {iid} quedó en fallo técnico: el código no pasa las comprobaciones tras "
                          f"{self.cfg['reintentos']['arreglos_codigo']} arreglos. No se selló ni gastó intentos. "
                          "Quién tenía razón no lo decide HQ:\n" + "\n".join(lineas))

    # ------------------------------------------------------------------ paso 5a: confirmación
    def _n(self, iid: str) -> str:
        return iid[1:].lstrip("0") or "0"

    def _entendida(self, s: dict) -> str:
        p = s.get("en_palabras") or {}
        # Si hay cambios, van primero: es lo que Lestard tiene que leer antes (Claude, 2026-12-03 21:15).
        cambios = "".join(f"\n  · {c}" for c in s.get("cambios") or [])
        ojo = f"Ojo, cambié esto frente a tu texto:{cambios}\n" if cambios else ""
        return (f"{ojo}Instrumento: {', '.join(s['instrumentos'])} · {MARCO_LLANO.get(s['marco'], s['marco'])} · "
                f"solo largos (0 a {s['posicion']['maximo']:g})\n"
                f"Qué hace: {p.get('que_hace', '(sin descripción)')}\nEntra: {p.get('entra', '(sin descripción)')}\n"
                f"Sale: {p.get('sale', '(sin descripción)')}"
                + ("" if cambios else "\nCambios frente a tu texto: ninguno"))

    def _conjunto(self, s: dict, ensayo: bool) -> str:
        if ensayo:
            return f"simulado:SIM/{s['marco']}"
        return f"lab_velas@{datos.leer_config()['sha256'][:8]}:{s['instrumentos'][0]}/{s['marco']}"

    def _cupo(self, conjunto: str, k: int) -> tuple[bool, str]:
        ini, fin = self._dia_ny()
        usados = registro.intentos_desde(self.reg, ini, fin)
        pc, tot = int(self.cfg["intentos"]["por_conjunto"]), int(self.cfg["intentos"]["total"])
        u_c, u_t = usados.get(conjunto, 0), sum(usados.values())
        ok = u_c + k <= pc and u_t + k <= tot
        return ok, f"hoy van {u_c} de {pc} en {conjunto.split(':')[-1]} y {u_t} de {tot} en total"

    def paso_confirmacion(self, idea, pid, llamadas, trabajos) -> None:
        iid = idea["id"]
        if idea["estado"] == "esperando_confirmacion":          # pasó el plazo o llegó /si
            estado.actualizar(self.con, iid, estado="en_curso", paso="sello", espera_hasta_utc=None)
            return None
        s = self.leer(iid, "spec.json", True)
        conjunto = self._conjunto(s, idea["ensayo"])
        estado.actualizar(self.con, iid, conjunto=conjunto)
        if idea["ensayo"]:
            estado.actualizar(self.con, iid, paso="sello")
            return None
        k = len(s["variantes"])
        cupo, texto_cupo = self._cupo(conjunto, k)
        confirmar = estado.modo(self.con, self.cfg["aprobacion"]["modo_inicial"]) == "confirmar_todas"
        minutos = int(self.cfg["aprobacion"]["espera_confirmacion_min"])
        sale = self.reloj() + timedelta(minutes=minutos)
        if confirmar:
            cuando, hasta = "cuando digas /si", LEJOS
        else:
            cuando, hasta = (f"a las {sale.astimezone(NY):%H:%M} (hora de Nueva York)" if cupo
                             else "cuando haya cupo (mañana)"), self._iso(sale)
        estado.actualizar(self.con, iid, estado="esperando_confirmacion", espera_hasta_utc=hasta)
        n = self._n(iid)
        self.avisar(f"HQ: así entendí la idea {iid} — {s['titulo']}\n{self._entendida(s)}\n"
                    f"Gasta {k} intento(s) del conjunto {conjunto.split(':')[-1]} ({texto_cupo}).\n"
                    f"Sale {cuando}. /si {n} la lanza ya; /no {n} la cancela sin gastar nada.")
        raise Espera("aviso de confirmación enviado")

    # ------------------------------------------------------------------ paso 5: sello
    def paso_sello(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        s = self.leer(iid, "spec.json", True)
        src = self.leer(iid, "estrategia.py")
        reg = self._registro(idea)
        k = len(s["variantes"])
        if idea["hipotesis_id"]:
            estado.actualizar(self.con, iid, paso="corrida")
            return idea["hipotesis_id"]
        if not idea["ensayo"]:
            cupo, texto = self._cupo(idea["conjunto"], k)
            if not cupo:
                _, manana = self._dia_ny()
                if idea["estado"] != "esperando_cupo":
                    self.avisar(f"HQ: la idea {iid} espera cupo de intentos ({texto}). Sale sola mañana.")
                estado.actualizar(self.con, iid, estado="esperando_cupo", motivo=texto, espera_hasta_utc=manana)
                raise Espera("sin cupo")
        texto = (self.leer(iid, "hipotesis.md") + "\n\n## Spec sellada\n```json\n"
                 + json.dumps(s, sort_keys=True, ensure_ascii=False, indent=1) + "\n```\n\n"
                 + f"sha256 de estrategia.py: {sha(src)}\n")
        autor = ("Lestard (idea)" if idea["origen"] == "lestard" else "IA (idea)") + \
            "; hipótesis de Gemini y código de Claude, vía Coordinador"
        hid = registro.sellar(reg, f"coord-{iid}", texto, autor)
        estado.guardar_spec(self.con, hid, iid, s)
        self.guardar(iid, "sello.json", {"hipotesis_id": hid, "texto_sha256": sha(texto), "codigo_sha256": sha(src),
                                         "conjunto": idea["conjunto"], "ensayo": bool(idea["ensayo"])})
        estado.actualizar(self.con, iid, hipotesis_id=hid, estado="en_curso", paso="corrida", motivo=None,
                          espera_hasta_utc=None)
        return sha(texto)

    # ------------------------------------------------------------------ paso 6: corrida
    def paso_corrida(self, idea, pid, llamadas, trabajos) -> str:
        iid, hid = idea["id"], idea["hipotesis_id"]
        reg = self._registro(idea)
        s = self.leer(iid, "spec.json", True)
        tramo = "simulado" if idea["ensayo"] else "trabajo"
        registro.cerrar_colgadas(reg, hid)
        hechas = [c for c in registro.corridas_de(reg, hid, tramo) if c["estado"] in ("ok", "rechazada")]
        if hechas and len(hechas) < len(s["variantes"]):
            self._necesita(idea, f"{hid} tiene {len(hechas)} de {len(s['variantes'])} variantes corridas "
                                 "(una caída en mitad del cierre). No se vuelve a correr solo.")
            raise Espera("corrida parcial")
        if hechas:
            out = {"estado": "ok", "corridas": [dict(c["resultado"], corrida_id=c["id"], estado=c["estado"])
                                                for c in hechas], "retomada": True}
        else:
            if idea["ensayo"]:
                barras = simulacion.barras_simuladas(s["marco"], SESIONES_ENSAYO, int(self.cfg["simulado"]["semilla"]) + 1)
            else:
                barras = self.cargar_barras(s["instrumentos"][0], s["marco"])
            ruta = self.carpeta(iid) / "estrategia.py"
            out = corrida.ejecutar(hid, ruta, barras, s["variantes"], tramo=tramo, con=reg, ejecutor=self.ejecutor)
            out["datos"] = {"simbolo": barras.simbolo, "marco": barras.marco, "desde": str(barras.inicio[0]),
                            "hasta": str(barras.inicio[-1]), "barras": len(barras), "fuente": barras.fuente}
            if out.get("estado") != "ok":
                self._fallo(idea, f"la corrida falló en la caja: {json.dumps(out.get('salida'), default=str)[:500]}")
                raise Espera("corrida con error")
        h = self.guardar(iid, "informe.json", out)
        estado.actualizar(self.con, iid, paso="critica")
        return h

    # ------------------------------------------------------------------ paso 7: crítica
    def paso_critica(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        src = self.leer(iid, "estrategia.py")
        s = self.leer(iid, "spec.json", True)
        nombres = {c["nombre"] for c in self.leer(iid, "casos.json", True)["casos"]}
        bloques = [("idea", idea["texto"]), ("hipotesis.md", self.leer(iid, "hipotesis.md")), ("spec", s),
                   ("estrategia.py (con números de línea)", contexto.con_lineas(src)),
                   ("casos.json", self.leer(iid, "casos.json", True)),
                   ("informe.json (reducido)", reducir(self.leer(iid, "informe.json", True)))]
        en_revision = False
        for papel, archivo in (("critica_openai", "critica-openai.json"), ("critica_gemini", "critica-gemini.json")):
            if self.existe(iid, archivo):
                c = self.leer(iid, archivo, True)
            else:
                prompt = contexto.armar(papel, bloques, self.prompts)
                try:
                    c = self.llamar(idea, papel, prompt, lambda t: esquemas.critica(t, s, nombres), pid, llamadas)
                except esquemas.FueraDeEsquema as e:
                    c = {"ilegible": True, "error": str(e), "hallazgos": [], "texto": ""}
                self.guardar(iid, archivo, c)
            en_revision |= bool(c.get("ilegible")) or any(h["afecta"] == "afecta al resultado" for h in c["hallazgos"])
        estado.actualizar(self.con, iid, paso="resumen", en_revision=int(en_revision))
        return sha(self.leer(iid, "critica-openai.json") + self.leer(iid, "critica-gemini.json"))

    # ------------------------------------------------------------------ paso 8: resumen
    def paso_resumen(self, idea, pid, llamadas, trabajos) -> str:
        iid = idea["id"]
        inf = self.leer(iid, "informe.json", True)
        s = self.leer(iid, "spec.json", True)
        valores = valores_resumen(inf, s)
        # "En revisión" y los hallazgos los pone paso_salida debajo, tal cual (Claude, 2026-12-03 21:15).
        bloques = [("que_se_probo", {"titulo": s["titulo"], **(s.get("en_palabras") or {})}),
                   ("informe (reducido)", reducir(inf))]
        prompt = contexto.armar("resumen", bloques, self.prompts)

        def validar(t: str) -> str:
            t = esquemas.resumen(t)
            n = len(rellenar(t, valores))
            if n > esquemas.RESUMEN_MAX_RELLENO:
                raise esquemas.FueraDeEsquema(f"ya rellenado, el mensaje tiene {n} caracteres y el máximo es "
                                              f"{esquemas.RESUMEN_MAX_RELLENO}: acórtalo")
            return t
        try:
            plantilla = self.llamar(idea, "resumen", prompt, validar, pid, llamadas)
        except esquemas.FueraDeEsquema:
            plantilla = PLANTILLA_RESUMEN
        h = self.guardar(iid, "resumen.md", rellenar(plantilla, valores))
        estado.actualizar(self.con, iid, paso="salida")
        return h

    # ------------------------------------------------------------------ paso 9: salida
    def paso_salida(self, idea, pid, llamadas, trabajos) -> str:
        iid, hid = idea["id"], idea["hipotesis_id"]
        rev = bool(idea["en_revision"])
        reglas = [r for r in self.leer(iid, "reglas_operacion.json", True) if r["estado"] == "no cumple"]
        criticas = {n: self.leer(iid, f"critica-{n}.json", True) for n in ("openai", "gemini")}
        afectan = [f"- ({n}) {h['archivo']}:{h['linea'] or '-'} {h['que'][:300]}" for n, c in criticas.items()
                   for h in c["hallazgos"] if h["afecta"] == "afecta al resultado"]
        ilegibles = [n for n, c in criticas.items() if c.get("ilegible")]
        partes = [f"HQ · {iid} · {hid}" + (" · EN REVISIÓN" if rev else "") + (" · ENSAYO (datos simulados)" if idea["ensayo"] else "")]
        if rev:
            partes.append("EN REVISIÓN: una crítica marcó algo que afectaría al resultado. Nada se relanza solo.")
        partes.append(self.leer(iid, "resumen.md"))
        if reglas:
            partes.append("Reglas del negocio que no cumple tal como se probó (no es operable así):\n"
                          + "\n".join(f"- regla {r['regla']}: {r['que']} ({r['por_que']})" for r in reglas))
        if afectan:
            partes.append("Lo que las críticas marcan como «afecta al resultado», tal cual:\n" + "\n".join(afectan[:10]))
        if ilegibles:
            partes.append(f"Crítica ilegible (no cumplió el formato): {', '.join(ilegibles)}.")
        partes.append("Nota: la hipótesis y una de las críticas son del mismo modelo (Gemini).")
        destino = self.carpeta_hipotesis / (hid if not idea["ensayo"] else f"ensayo-{hid}")
        partes.append(f"Informe completo: datos/hipotesis/{destino.name}/")
        mensaje = "\n\n".join(partes)
        self.guardar(iid, "mensaje.txt", mensaje)
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(self.carpeta(iid), destino)
        self.avisar(mensaje)
        estado.actualizar(self.con, iid, estado="terminada", motivo=None)
        return sha(mensaje)

    # ------------------------------------------------------------------ comandos de Telegram
    def _buscar(self, args) -> dict | None:
        if not args:
            return None
        a = args[0].upper().lstrip("I")
        if not a.isdigit():
            return None
        return estado.idea(self.con, f"I{int(a):04d}")

    def cmd_idea(self, texto: str) -> str:
        texto = texto.strip()
        if not texto:
            return "Uso: /idea <texto de la idea>"
        maximo = int(self.cfg["largos"]["idea_max"])
        if len(texto) > maximo:
            return f"La idea pasa de {maximo} caracteres ({len(texto)}). Acórtala o resume la fuente."
        iid = estado.nueva_idea(self.con, texto, "lestard")
        return f"Recibida como {iid}. Te aviso antes de gastar intentos. /ideas para ver la cola."

    def cmd_ideas(self, args=()) -> str:
        filas = [i for i in estado.cola(self.con) if i["estado"] not in ("terminada", "cancelada", "rechazada_por_lestard")
                 or i["actualizada_utc"] >= self._iso(self.reloj() - timedelta(days=3))]
        if not filas:
            return "No hay ideas."
        return "Ideas:\n" + "\n".join(
            f"{i['id']} · {i['paso']} · {i['estado']}" + (f" · {i['hipotesis_id']}" if i["hipotesis_id"] else "")
            + f" · ${i['gasto_usd']:.2f}" + (" · en revisión" if i["en_revision"] else "") for i in filas[-20:])

    def cmd_si(self, args) -> str:
        i = self._buscar(args)
        if not i:
            return "Uso: /si N"
        if i["estado"] == "esperando_aprobacion":
            estado.actualizar(self.con, i["id"], estado="en_curso", paso="casos")
            return f"{i['id']} aprobada: sigue con el código."
        if i["estado"] == "esperando_confirmacion":
            estado.actualizar(self.con, i["id"], espera_hasta_utc=self._iso(self.reloj()))
            return f"{i['id']}: sale ya."
        return f"{i['id']} no espera un sí (está en {i['estado']})."

    def cmd_no(self, args) -> str:
        i = self._buscar(args)
        if not i:
            return "Uso: /no N"
        if i["hipotesis_id"] or i["estado"] in estado.FINALES:
            return f"{i['id']} ya no se puede cancelar (está en {i['estado']}, paso {i['paso']})."
        nuevo = "rechazada_por_lestard" if i["estado"] == "esperando_aprobacion" else "cancelada"
        estado.actualizar(self.con, i["id"], estado=nuevo, motivo="Lestard dijo /no")
        return f"{i['id']} cancelada. No gastó intentos."

    def cmd_seguir(self, args) -> str:
        i = self._buscar(args)
        if not i or i["estado"] != "detenida_por_gasto":
            return "Uso: /seguir N (solo para una idea detenida por gasto)"
        extra = float(i["tope_extra_usd"])
        if (i["motivo"] or "").startswith("tope del mes"):
            estado.actualizar(self.con, i["id"], estado="en_curso", motivo=None)
            return f"{i['id']} sigue (si el tope del mes ya lo permite)."
        if extra > 0:
            return f"{i['id']} ya usó su /seguir. Decide Lestard en la terminal."
        estado.actualizar(self.con, i["id"], estado="en_curso", tope_extra_usd=float(self.cfg["topes"]["seguir_extra_usd"]),
                          motivo=None)
        return f"{i['id']} sigue, con ${self.cfg['topes']['seguir_extra_usd']:.2f} más de tope."

    def cmd_modo(self, args) -> str:
        actual = estado.modo(self.con, self.cfg["aprobacion"]["modo_inicial"])
        if not args:
            return (f"Modo: {actual}.\n normal: tu idea sigue sola (con aviso antes de gastar intentos); "
                    "la de una IA espera /si.\n confirmar_todas: toda idea espera /si antes de sellar.\n"
                    "Cambiar: /modo normal | /modo confirmar_todas")
        try:
            estado.cambiar_modo(self.con, args[0])
        except ValueError as e:
            return str(e)
        return f"Modo cambiado a {args[0]}."

    def reanudar_mes(self) -> None:
        """Ideas detenidas por el tope del mes vuelven a intentarlo cuando cambia el mes."""
        from llm import gasto
        mes = gasto.mes_ny(self.reloj())
        for i in estado.cola(self.con):
            if i["estado"] == "detenida_por_gasto" and (i["motivo"] or "").startswith("tope del mes") \
                    and gasto.mes_ny(datetime.fromisoformat(i["actualizada_utc"])) != mes:
                estado.actualizar(self.con, i["id"], estado="en_curso", motivo=None)


# ------------------------------------------------------------------ informe para IAs y resumen

def _mejor(corridas: list[dict]) -> dict:
    orden = {"pasa": 0, "más datos": 1, "no pasa": 2}
    return min(corridas, key=lambda c: (orden.get((c.get("veredicto") or {}).get("estado_que_daria"), 3),
                                        -c["resumen"]["sharpe"]["valor"]))


def _clave_motivo(m: str) -> str | None:
    """Motivo de motor.veredicto -> clave de frases.yaml (no_pasa)."""
    for prefijo, clave in (("mira el futuro", "mira_el_futuro"), ("DSR", "dsr"), ("Sharpe neto", "sharpe_neto"),
                           ("pierde con los costos", "costos"), ("P(mejor", "p_mejor")):
        if m.startswith(prefijo):
            return clave
    return None


def leer_frases(ruta: Path = RAIZ / "coordinador" / "frases.yaml") -> dict:
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def motivos_llanos(v: dict, frases: dict | None = None) -> str:
    """Por qué ese veredicto, en frases llanas (frases.yaml). Una por motivo, unidas con "; "."""
    fr = frases or leer_frases()
    estado_ = v.get("estado_que_daria") or v.get("estado")
    if estado_ == "no pasa":
        out = []
        for m in v.get("motivos_no_pasa") or []:
            k = _clave_motivo(m)
            out.append(fr["no_pasa"][k] if k else m)
        return "; ".join(out) or "—"
    if estado_ == "más datos":
        return "; ".join(fr["falta_para_pasar"].get(c["criterio"], c["criterio"])
                         for c in v.get("criterios", []) if not c["cumple"]) or "—"
    if estado_ == "pasa":
        return fr["pasa"]
    return "—"


def _no_pasa(v: dict) -> list[dict]:
    """Condiciones de "no pasa" de config/veredicto.yaml y si se dan en esta variante."""
    from motor import veredicto as mv
    c = mv.leer()["no_pasa"]
    dadas = {_clave_motivo(m) for m in v.get("motivos_no_pasa") or []}
    out = [{"condicion": "mira el futuro (prueba de truncamiento)", "se_da": "mira_el_futuro" in dadas},
           {"condicion": f"DSR < {c['dsr_menor_que']}", "se_da": "dsr" in dadas}]
    if c.get("sharpe_neto_no_positivo"):
        out.append({"condicion": "Sharpe neto <= 0", "se_da": "sharpe_neto" in dadas})
    if c.get("costo_equilibrio_menor_que_costo"):
        out.append({"condicion": "costo de equilibrio < costo estimado por unidad", "se_da": "costos" in dadas})
    out.append({"condicion": f"P(mejor que comprar y mantener) < {c['p_mejor_que_referencia_menor_que']}",
                "se_da": "p_mejor" in dadas})
    return out


def reducir(inf: dict) -> dict:
    """Lo que ven las críticas y el resumen: cifras y veredicto, sin series.

    Cada umbral dice de qué estado es: "para_pasa" son los criterios que hay que cumplir TODOS para
    "pasa"; "condiciones_de_no_pasa" basta con que se dé una. Los descriptivos de operaciones los
    calcula HQ para toda hipótesis."""
    out = {"variantes": []}
    simulado = (inf.get("datos") or {}).get("fuente") == "simulado"
    if simulado:
        out["nota"] = "datos simulados; no comparar con cifras del mercado real"
    for c in inf.get("corridas", []):
        r, v = c.get("resumen", {}), c.get("veredicto") or {}
        out["variantes"].append({
            "parametros": c.get("parametros"), "estado": c.get("estado"),
            "veredicto": v.get("estado_que_daria"),
            "umbrales": {"para_pasa (hay que cumplirlos todos)": v.get("criterios"),
                         "condiciones_de_no_pasa (basta una)": _no_pasa(v) if v.get("criterios") else None},
            "informativo": v.get("informativo"),
            "sharpe_neto": r.get("sharpe"), "anual_compuesto": r.get("anual_compuesto"),
            "caida_maxima": r.get("caida_maxima"), "anios": r.get("anios"), "total_neto": c.get("total"),
            "total_bruto": c.get("total_bruto"), "costos": c.get("costos"),
            "operaciones": c.get("operaciones"),
            "comprar_y_mantener_mismo_periodo": c.get("referencia"),
            "frente_a_comprar_y_mantener": c.get("frente_a_comprar_y_mantener"),
            "truncamiento": c.get("truncamiento"), "intentos_en_conjunto": c.get("intentos_en_conjunto"),
            "notas": c.get("notas")})
    if inf.get("corridas"):
        lote = inf["corridas"][0].get("lote") or {}
        out["walk_forward"] = {k: v for k, v in (lote.get("walk_forward") or {}).items() if k != "elecciones"} or None
        out["pbo"] = lote.get("pbo")
    return out


def _f(x, fmt="{:.2f}") -> str:
    return "—" if x is None else fmt.format(x)


def _params(p: dict | None) -> str:
    return ", ".join(f"{k} = {v}" for k, v in (p or {}).items()) or "sin parámetros"


MARCO_LLANO = {"1Day": "velas diarias", "5Min": "velas de 5 minutos"}


def _frase(t: str) -> str:
    """Primera letra en mayúscula y punto final: el marcador va como frase propia."""
    return t if t in ("", "—") else t[0].upper() + t[1:] + ("" if t.endswith(".") else ".")


def variantes_llanas(cs: list[dict], frases: dict) -> str:
    fv = frases["variantes"]
    if len(cs) == 1:
        return fv["una"].format(params=_params(cs[0].get("parametros")))
    lista = "; ".join(f"{chr(65 + i)}, con {_params(c.get('parametros'))} "
                      f"({(c.get('veredicto') or {}).get('estado_que_daria', '—')})" for i, c in enumerate(cs))
    return fv["varias"].format(n=len(cs), lista=lista)


def valores_resumen(inf: dict, s: dict, frases: dict | None = None) -> dict:
    cs = inf.get("corridas") or []
    if not cs:
        return {k: "—" for k in esquemas.RESUMEN_CAMPOS}
    fr = frases or leer_frases()
    m = _mejor(cs)
    v, r = m.get("veredicto") or {}, m["resumen"]
    crit = {c["criterio"]: c["valor"] for c in v.get("criterios", [])}
    lote = m.get("lote") or {}
    wf = lote.get("walk_forward") or {}
    ref = m.get("frente_a_comprar_y_mantener") or {}
    cym = m.get("referencia") or {}
    n_int = m.get("intentos_en_conjunto")
    return {
        "veredicto": (v.get("estado_que_daria") or v.get("estado") or "—").capitalize(),
        "motivos": _frase(motivos_llanos(v, fr)),
        "variantes": variantes_llanas(cs, fr),
        "intentos_frase": "—" if n_int is None else (fr["intentos"]["uno"] if n_int == 1
                                                     else fr["intentos"]["varios"].format(n=n_int)),
        **{k: (s.get("en_palabras") or {}).get(k, s["titulo"] if k == "que_hace" else "—") for k in esquemas.EN_PALABRAS},
        "instrumento": ", ".join(s["instrumentos"]), "marco": MARCO_LLANO.get(s["marco"], s["marco"]),
        "desde": str((inf.get("datos") or {}).get("desde", "—"))[:10],
        "hasta": str((inf.get("datos") or {}).get("hasta", "—"))[:10],
        "anual_compuesto": _f((r.get("anual_compuesto") or {}).get("valor"), "{:+.1%}"),
        "caida_maxima": _f((r.get("caida_maxima") or {}).get("valor"), "{:.1%}"),
        "total_neto": _f(m.get("total"), "{:+.1%}"),
        "anual_referencia": _f(cym.get("anual_compuesto"), "{:+.1%}"),
        "caida_referencia": _f(cym.get("caida_maxima"), "{:.1%}"),
        "sharpe_neto": _f(r["sharpe"]["valor"]), "sharpe_walk_forward": _f(wf.get("sharpe")),
        "dsr": _f(crit.get("dsr"), "{:.3f}"), "p_mejor": _f(ref.get("p_mejor"), "{:.0%}"),
        "costo_equilibrio_pb": _f(1e4 * m["costos"]["costo_equilibrio"] if m.get("costos") else None, "{:.1f}"),
        "pbo": _f((lote.get("pbo") or {}).get("pbo")),
    }


PLANTILLA_RESUMEN = ("{{veredicto}}\n\nSe probó en {{instrumento}} ({{marco}}), de {{desde}} a {{hasta}}: {{que_hace}}\n\n"
                     "Rindió {{anual_compuesto}} al año después de costos, con una peor caída de {{caida_maxima}}. "
                     "Tener el fondo en el mismo periodo rindió {{anual_referencia}} al año, con una peor caída de "
                     "{{caida_referencia}}.\n\nPor qué: {{motivos}}.\n\n{{intentos_frase}}\n\n"
                     "(Resumen de plantilla: la IA del resumen no cumplió el formato.)")


def rellenar(plantilla: str, valores: dict) -> str:
    """Pone los valores en los marcadores. La frase de un marcador sin dato ("—") se quita entera, y un
    valor que ya trae su punto no se duplica. La plantilla no lleva cifras, así que un punto en ella es
    fin de frase."""
    out = plantilla
    vacios = [k for k, v in valores.items() if v is None or str(v).strip() == "—"]
    for k in vacios:                       # primero, mientras la plantilla no tiene cifras
        out = re.sub(r"[ \t]*[^.\n]*?" + re.escape("{{" + k + "}}") + r"[^.\n]*\.?", "", out)
    for k, v in valores.items():
        m = "{{" + k + "}}"
        if k in vacios or m not in out:
            continue
        if str(v).endswith("."):
            out = out.replace(m + ".", m)
        out = out.replace(m, str(v))
    out = re.sub(r"[ \t]+\n", "\n", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()
