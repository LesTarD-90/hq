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
import time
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
    stop_reason: str | None = None
    cortada: bool = False                 # se acabó max_salida (razonamiento incluido)
    resumen_razonamiento: str = ""        # solo si el proveedor lo da sin costo extra
    segundos: float = 0.0
    crudo: dict = field(default_factory=dict, repr=False)


# ---------- razonamiento (F4-01, 2026-12-02) ----------
# Parámetros comprobados en la referencia de cada API y en los SDK instalados (bitácora 2026-12-02):
# - Anthropic: output_config.effort; thinking adaptive con display "summarized" (el razonamiento se cobra
#   igual con cualquier display, así que el resumen no cuesta más). "sin" = thinking disabled, que la
#   referencia admite en Claude Haiku 5.5 con esfuerzo high o menor (en Sonnet 5.5 daría 400).
# - OpenAI (Responses): reasoning.effort. Sin resumen: la referencia no dice si se cobra y pide verificar
#   la organización. gpt-6.2-sol rechaza "none".
# - Gemini: thinking_config.thinking_level (gemini-4-hydrogen: low, medium, high, xhigh) e include_thoughts
#   (se cobra el razonamiento completo igual; el resumen no cambia el costo).
ESFUERZOS = {"bajo": "low", "medio": "medium", "alto": "high"}
SIN_RAZONAMIENTO = {("anthropic", "claude-haiku-5-5")}


def razonamiento(proveedor: str, modelo: str, esfuerzo: str | None) -> dict:
    """Argumentos del SDK para el esfuerzo pedido ("bajo", "medio", "alto" o "sin"). None: nada."""
    if esfuerzo is None:
        return {}
    if esfuerzo == "sin":
        if (proveedor, modelo) not in SIN_RAZONAMIENTO:
            raise ValueError(f"{proveedor}/{modelo}: sin razonamiento no está documentado para este modelo")
        return {"output_config": {"effort": "low"}, "thinking": {"type": "disabled"}}
    if esfuerzo not in ESFUERZOS:
        raise ValueError(f"esfuerzo desconocido: {esfuerzo!r} (bajo, medio, alto o sin)")
    e = ESFUERZOS[esfuerzo]
    if proveedor == "anthropic":
        return {"output_config": {"effort": e}, "thinking": {"type": "adaptive", "display": "summarized"}}
    if proveedor == "openai":
        return {"reasoning": {"effort": e}}
    return {"thinking_config": {"thinking_level": e.upper(), "include_thoughts": True}}


CORTADAS = {"max_tokens", "incomplete:max_output_tokens", "MAX_TOKENS"}


# ---------- llamadas a cada SDK (devuelven texto, Uso e info: stop_reason y resumen) ----------

def _anthropic(llave, modelo, prompt, prefijo, max_salida, extra):
    import anthropic
    c = anthropic.Anthropic(api_key=llave, timeout=600, max_retries=2)
    args = dict(model=modelo, max_tokens=max_salida, messages=[{"role": "user", "content": prompt}])
    if prefijo:
        args["system"] = [{"type": "text", "text": prefijo, "cache_control": {"type": "ephemeral"}}]
    # streaming: con max_tokens altos el SDK lo exige para no cortar por tiempo
    with c.messages.stream(**args, **extra) as st:
        r = st.get_final_message()
    u = r.usage
    texto = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    resumen = "\n".join(getattr(b, "thinking", "") or "" for b in r.content if getattr(b, "type", "") == "thinking")
    det = getattr(u, "output_tokens_details", None)
    return texto, Uso(entrada=u.input_tokens or 0,
                      cache_lectura=getattr(u, "cache_read_input_tokens", 0) or 0,
                      cache_escritura=getattr(u, "cache_creation_input_tokens", 0) or 0,
                      salida=u.output_tokens or 0,
                      razonamiento=getattr(det, "thinking_tokens", None)), \
        {"stop_reason": r.stop_reason, "resumen": resumen.strip()}


def _openai(llave, modelo, prompt, prefijo, max_salida, extra):
    import openai
    c = openai.OpenAI(api_key=llave, timeout=600, max_retries=2)
    args = dict(model=modelo, input=prompt, max_output_tokens=max_salida)
    if prefijo:
        args["instructions"] = prefijo          # el prefijo va primero: la caché es automática
    r = c.responses.create(**args, **extra)
    u = r.usage
    det = getattr(u, "input_tokens_details", None)
    leidos = getattr(det, "cached_tokens", 0) or 0
    escritos = getattr(det, "cache_write_tokens", 0) or 0
    sal = getattr(u, "output_tokens_details", None)
    stop = r.status or ""
    if getattr(r, "incomplete_details", None) is not None:
        stop = f"{stop}:{r.incomplete_details.reason}"
    return r.output_text or "", Uso(entrada=max((u.input_tokens or 0) - leidos - escritos, 0),
                                    cache_lectura=leidos, cache_escritura=escritos,
                                    salida=u.output_tokens or 0,   # incluye razonamiento
                                    razonamiento=getattr(sal, "reasoning_tokens", None)), \
        {"stop_reason": stop, "resumen": ""}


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
    pensado = m.thoughts_token_count or 0
    salida = (m.candidates_token_count or 0) + pensado
    cand = (r.candidates or [None])[0]
    partes = (cand.content.parts or []) if cand is not None and cand.content is not None else []
    texto = "".join(p.text or "" for p in partes if not getattr(p, "thought", False))
    resumen = "\n".join(p.text or "" for p in partes if getattr(p, "thought", False))
    fin = getattr(cand, "finish_reason", None)
    return texto, Uso(entrada=max(total - leidos, 0), cache_lectura=leidos, salida=salida,
                      razonamiento=m.thoughts_token_count), \
        {"stop_reason": getattr(fin, "name", None) or (str(fin) if fin else None), "resumen": resumen.strip()}


LLAMADORES: dict[str, Callable] = {"anthropic": _anthropic, "openai": _openai, "gemini": _gemini}


# ---------- entrada única ----------

def pedir(tarea: str, proveedor: str, modelo: str, prompt: str, prefijo_fijo: str | None = None,
          max_salida: int = MAX_SALIDA_POR_DEFECTO, usar_reserva: bool = False,
          extra: dict | None = None, db=None, tabla_precios: dict | None = None, presupuesto: dict | None = None,
          sec: dict | None = None, topes_extra: list[dict] | None = None,
          esfuerzo: str | None = None) -> Respuesta:
    """Hace una llamada a una IA respetando los topes.
    usar_reserva=True solo gasta lo que Lestard habilitó con /reserva para ese proveedor.
    extra: argumentos adicionales para el SDK.
    esfuerzo: "bajo", "medio", "alto" o "sin" (ver razonamiento()); max_salida cuenta razonamiento y respuesta.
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
        args_sdk = dict(razonamiento(proveedor, modelo, esfuerzo), **(extra or {}))
        t0 = time.monotonic()
        try:
            salida = LLAMADORES[proveedor](llave, modelo, prompt, prefijo_fijo, max_salida, args_sdk)
        except Exception as e:
            _cerrar_llamada(conn, id_llamada, "error", Uso(), 0.0, type(e).__name__,
                            segundos=time.monotonic() - t0)
            raise ErrorProveedor(f"{proveedor}: {type(e).__name__}") from None
        segundos = time.monotonic() - t0
        texto, uso, info = salida if len(salida) == 3 else (*salida, {})
        stop = info.get("stop_reason")
        real = precios.costo(p, uso)
        _cerrar_llamada(conn, id_llamada, "ok", uso, real, None, stop=stop, segundos=segundos)
        log.info("llamada %s %s/%s: $%.6f (estimado ≤ $%.6f)", id_llamada, proveedor, modelo, real, cota)
        return Respuesta(texto, proveedor, modelo, uso, real, cota, id_llamada, stop_reason=stop,
                         cortada=stop in CORTADAS, resumen_razonamiento=info.get("resumen") or "",
                         segundos=round(segundos, 2))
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


def _cerrar_llamada(conn, id_llamada, estado, uso: Uso, costo, detalle, stop=None, segundos=None):
    conn.execute("UPDATE llamadas SET estado=?, tokens_entrada=?, tokens_cache_lectura=?, "
                 "tokens_cache_escritura=?, tokens_salida=?, costo_usd=?, detalle=?, tokens_razonamiento=?, "
                 "stop_reason=?, segundos=? WHERE id=?",
                 (estado, uso.entrada, uso.cache_lectura, uso.cache_escritura, uso.salida,
                  round(costo, 8), detalle, uso.razonamiento, stop,
                  None if segundos is None else round(segundos, 2), id_llamada))
    conn.commit()
