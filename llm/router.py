"""Router de las 3 IAs: una sola entrada, llm.pedir().

Flujo de cada llamada:
1. Calcula una cota superior del costo (toda la entrada al peor precio + max_salida).
2. En una transacción exclusiva de registro.db: si gasto del mes + cota pasaría el tope,
   registra la llamada como 'bloqueada' y lanza TopeAlcanzado. Si no, inserta la llamada
   como 'en_curso' con costo_usd = cota (así dos llamadas en paralelo no pasan el tope).
3. Llama al SDK oficial con el prefijo fijo marcado para caché.
4. Actualiza la fila con los tokens reales y el costo real (incluida la caché).
   Si el proveedor falla, la fila queda 'error' con costo 0.

Reglas: las llaves se leen de secrets/.env y se pasan explícitas a cada cliente (nunca
os.environ). Este módulo no tiene código de órdenes ni de brókers.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

from servicio import secretos
from . import gasto, precios
from .precios import Uso

log = logging.getLogger("hq.llm")

PROVEEDORES = ("anthropic", "openai", "gemini")
LLAVE = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}
# Estimación conservadora de tokens. En la prueba real del 2026-11-29 Claude usó ~2.45 caracteres
# por token con texto en español (16 359 caracteres -> 6 678 tokens): con 3 la "cota" quedaba
# por debajo del costo real. Con 2 sobreestima en todos los proveedores probados.
CARACTERES_POR_TOKEN = 2
MAX_SALIDA_POR_DEFECTO = 4000


class TopeAlcanzado(Exception):
    pass


class TopeTarea(TopeAlcanzado):
    """Un tope propio de un grupo de llamadas (por idea o por día del Coordinador, F4-01)."""

    def __init__(self, msg: str, nombre: str):
        super().__init__(msg)
        self.nombre = nombre


class ErrorProveedor(Exception):
    pass


# ---------- modelos disponibles (models.list) ----------

def listar_modelos(sec: dict) -> dict[str, set[str] | None]:
    """IDs que ofrece hoy cada API (listar no cuesta). None si no se pudo consultar."""
    res: dict[str, set[str] | None] = {}
    for prov in PROVEEDORES:
        llave = sec.get(LLAVE[prov])
        try:
            if not llave:
                raise ErrorProveedor("sin llave")
            # el cliente se guarda en una variable: si no, se cierra a mitad de la paginación
            if prov == "anthropic":
                import anthropic
                cliente = anthropic.Anthropic(api_key=llave, timeout=60)
                ids = {m.id for m in cliente.models.list(limit=1000)}
            elif prov == "openai":
                import openai
                cliente = openai.OpenAI(api_key=llave, timeout=60)
                ids = {m.id for m in cliente.models.list()}
            else:
                from google import genai
                cliente = genai.Client(api_key=llave)
                ids = {m.name.removeprefix("models/") for m in cliente.models.list()}
            res[prov] = ids
        except Exception as e:
            log.warning("no se pudo listar modelos de %s: %s", prov, type(e).__name__)
            res[prov] = None
    return res


def revisar_modelos(conn, tabla_precios: dict, disponibles: dict[str, set[str] | None]) -> list[str]:
    """Bloquea los modelos aprobados que ya no aparecen en models.list y desbloquea los que
    volvieron. Devuelve los recién bloqueados ('proveedor/modelo')."""
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    nuevos = []
    for prov, modelos in tabla_precios["modelos"].items():
        ids = disponibles.get(prov)
        if ids is None:
            continue                        # no se pudo consultar: no se cambia nada
        for modelo, p in modelos.items():
            if p.get("estado") != "aprobado":
                continue
            if modelo in ids:
                conn.execute("DELETE FROM modelos_bloqueados WHERE proveedor=? AND modelo=?", (prov, modelo))
            else:
                cur = conn.execute("INSERT OR IGNORE INTO modelos_bloqueados VALUES (?, ?, ?, ?)",
                                   (prov, modelo, "no aparece en models.list", ahora))
                if cur.rowcount == 1:
                    nuevos.append(f"{prov}/{modelo}")
    conn.commit()
    return nuevos


@dataclass
class Respuesta:
    texto: str
    proveedor: str
    modelo: str
    uso: Uso
    costo_usd: float
    costo_estimado_usd: float
    id_llamada: int
    crudo: dict = field(default_factory=dict, repr=False)


# ---------- llamadas a cada SDK (devuelven texto y Uso separado) ----------

def _anthropic(llave, modelo, prompt, prefijo, max_salida, extra):
    import anthropic
    c = anthropic.Anthropic(api_key=llave, timeout=300, max_retries=2)
    args = dict(model=modelo, max_tokens=max_salida, messages=[{"role": "user", "content": prompt}])
    if prefijo:
        args["system"] = [{"type": "text", "text": prefijo, "cache_control": {"type": "ephemeral"}}]
    r = c.messages.create(**args, **extra)
    u = r.usage
    texto = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return texto, Uso(entrada=u.input_tokens or 0,
                      cache_lectura=getattr(u, "cache_read_input_tokens", 0) or 0,
                      cache_escritura=getattr(u, "cache_creation_input_tokens", 0) or 0,
                      salida=u.output_tokens or 0)


def _openai(llave, modelo, prompt, prefijo, max_salida, extra):
    import openai
    c = openai.OpenAI(api_key=llave, timeout=300, max_retries=2)
    args = dict(model=modelo, input=prompt, max_output_tokens=max_salida)
    if prefijo:
        args["instructions"] = prefijo          # el prefijo va primero: la caché es automática
    r = c.responses.create(**args, **extra)
    u = r.usage
    det = getattr(u, "input_tokens_details", None)
    leidos = getattr(det, "cached_tokens", 0) or 0
    escritos = getattr(det, "cache_write_tokens", 0) or 0
    return r.output_text or "", Uso(entrada=max((u.input_tokens or 0) - leidos - escritos, 0),
                                    cache_lectura=leidos, cache_escritura=escritos,
                                    salida=u.output_tokens or 0)   # incluye razonamiento


def _gemini(llave, modelo, prompt, prefijo, max_salida, extra):
    from google import genai
    from google.genai import types
    c = genai.Client(api_key=llave)
    cfg = types.GenerateContentConfig(max_output_tokens=max_salida, system_instruction=prefijo or None,
                                      **extra)
    r = c.models.generate_content(model=modelo, contents=prompt, config=cfg)
    m = r.usage_metadata
    total = m.prompt_token_count or 0
    leidos = m.cached_content_token_count or 0
    salida = (m.candidates_token_count or 0) + (m.thoughts_token_count or 0)
    return r.text or "", Uso(entrada=max(total - leidos, 0), cache_lectura=leidos, salida=salida)


LLAMADORES: dict[str, Callable] = {"anthropic": _anthropic, "openai": _openai, "gemini": _gemini}


# ---------- entrada única ----------

def pedir(tarea: str, proveedor: str, modelo: str, prompt: str, prefijo_fijo: str | None = None,
          max_salida: int = MAX_SALIDA_POR_DEFECTO, usar_reserva: bool = False,
          extra: dict | None = None, db=None, tabla_precios: dict | None = None, presupuesto: dict | None = None,
          sec: dict | None = None, topes_extra: list[dict] | None = None) -> Respuesta:
    """Hace una llamada a una IA respetando los topes.
    usar_reserva=True solo gasta lo que Lestard habilitó con /reserva para ese proveedor.
    extra: argumentos adicionales para el SDK (p. ej. el esfuerzo de razonamiento).
    topes_extra (F4-01): [{"nombre", "prefijo", "tope", "desde_utc"?}]. Suma lo gastado y reservado por
    las llamadas cuya `tarea` empieza por `prefijo` (desde `desde_utc`, si viene) y bloquea, en la misma
    transacción que el tope del mes, si con el máximo de esta llamada pasaría `tope`."""
    if proveedor not in PROVEEDORES:
        raise ValueError(f"proveedor desconocido: {proveedor}")
    tabla_precios = tabla_precios or precios.leer()
    presupuesto = presupuesto or gasto.leer_presupuesto()
    p = precios.precio(tabla_precios, proveedor, modelo)
    if p.get("estado") not in ("aprobado", "prueba"):
        raise ValueError(f"{proveedor}/{modelo} no está aprobado en precios.yaml (estado={p.get('estado')})")

    tokens_entrada = (len(prompt) + len(prefijo_fijo or "")) // CARACTERES_POR_TOKEN + 50
    if p.get("limite_entrada") and tokens_entrada > p["limite_entrada"]:
        raise ValueError(f"prompt demasiado largo para la tarifa normal de {modelo}")
    cota = precios.costo_maximo(p, tokens_entrada, max_salida)

    conn = db if db is not None else gasto.abrir()
    cerrar = db is None
    try:
        bloqueo = gasto.modelos_bloqueados(conn).get((proveedor, modelo))
        if bloqueo:
            raise ValueError(f"{proveedor}/{modelo} está bloqueado: {bloqueo}")
        id_llamada = _reservar(conn, tarea, proveedor, modelo, cota, usar_reserva, presupuesto, topes_extra)
        llave = (sec if sec is not None else secretos.leer(obligatorias=())).get(LLAVE[proveedor])
        if not llave:
            _cerrar_llamada(conn, id_llamada, "error", Uso(), 0.0, "falta la llave en secrets/.env")
            raise ErrorProveedor(f"falta {LLAVE[proveedor]} en secrets/.env")
        try:
            texto, uso = LLAMADORES[proveedor](llave, modelo, prompt, prefijo_fijo, max_salida, extra or {})
        except Exception as e:
            _cerrar_llamada(conn, id_llamada, "error", Uso(), 0.0, type(e).__name__)
            raise ErrorProveedor(f"{proveedor}: {type(e).__name__}") from None
        real = precios.costo(p, uso)
        _cerrar_llamada(conn, id_llamada, "ok", uso, real, None)
        log.info("llamada %s %s/%s: $%.6f (estimado ≤ $%.6f)", id_llamada, proveedor, modelo, real, cota)
        return Respuesta(texto, proveedor, modelo, uso, real, cota, id_llamada)
    finally:
        if cerrar:
            conn.close()


def pedir_lote(*args, **kwargs):
    """APIs de lotes (Batch): fase 4. Usará los precios lote_* de precios.yaml y el mismo
    registro en `llamadas` (estado 'lote_enviado' -> 'ok' al recoger resultados)."""
    raise NotImplementedError("los lotes llegan en la fase 4")


def _reservar(conn, tarea, proveedor, modelo, cota, usar_reserva, presupuesto, topes_extra=None) -> int:
    ahora = datetime.now(timezone.utc)
    mes = gasto.mes_ny(ahora)
    conn.execute("BEGIN IMMEDIATE")
    try:
        if usar_reserva:   # solo lo habilitado con /reserva para este proveedor
            usado = gasto.reserva_usada(conn, mes, proveedor)
            tope = gasto.reserva_habilitada(conn, mes).get(proveedor, 0.0)
            nombre = f"reserva de {proveedor}"
        else:
            usado = gasto.gasto_mes(conn, mes).get(proveedor, 0.0)
            tope, nombre = presupuesto["topes"][proveedor], proveedor
        bloqueada = usado + cota > tope
        tope_extra = None
        if not bloqueada:
            for t in topes_extra or []:
                q = "SELECT COALESCE(SUM(costo_usd), 0) FROM llamadas WHERE substr(tarea, 1, ?) = ?"
                args = [len(t["prefijo"]), t["prefijo"]]
                if t.get("desde_utc"):
                    q += " AND ts_utc >= ?"
                    args.append(t["desde_utc"])
                usado_t = conn.execute(q, args).fetchone()[0]
                if usado_t + cota > float(t["tope"]):
                    bloqueada, tope_extra = True, t
                    usado, tope, nombre = usado_t, float(t["tope"]), t["nombre"]
                    break
        cur = conn.execute(
            "INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado, "
            "costo_estimado_usd, costo_usd, usa_reserva, detalle) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (ahora.isoformat(timespec="seconds"), mes, proveedor, modelo, tarea,
             "bloqueada" if bloqueada else "en_curso", cota, 0.0 if bloqueada else cota,
             int(usar_reserva),
             json.dumps({"usado": round(usado, 6), "tope": tope}) if bloqueada else None))
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    if bloqueada:
        msg = f"{nombre}: ${usado:.4f} + estimado ${cota:.4f} pasaría el tope de ${tope:.2f}"
        if tope_extra:
            raise TopeTarea(msg, tope_extra["nombre"])
        raise TopeAlcanzado(msg)
    return cur.lastrowid


def _cerrar_llamada(conn, id_llamada, estado, uso: Uso, costo, detalle):
    conn.execute("UPDATE llamadas SET estado=?, tokens_entrada=?, tokens_cache_lectura=?, "
                 "tokens_cache_escritura=?, tokens_salida=?, costo_usd=?, detalle=? WHERE id=?",
                 (estado, uso.entrada, uso.cache_lectura, uso.cache_escritura, uso.salida,
                  round(costo, 8), detalle, id_llamada))
    conn.commit()
