"""Una corrida completa: datos → sandbox → prueba de truncamiento → backtest → métricas → registro.

Sobre datos reales la estrategia corre siempre en el sandbox (`hq-caja`). Solo con datos simulados
y estrategias del propio motor (tests) se permite el ejecutor local.
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import runpy
import subprocess
import time
from pathlib import Path

import numpy as np
import yaml

from . import CONFIG, RAIZ, backtest, caja, cola, datos, metricas, registro, veredicto
from .costos import ModeloCostos
from .retornos import DIAS_ANIO, barras_por_anio, encadenar


def leer_config(ruta: Path = CONFIG / "motor.yaml") -> dict:
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def commit_git() -> str:
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    sucio = subprocess.run(["git", "status", "--porcelain", "--", "motor", "config"], cwd=RAIZ,
                           capture_output=True, text=True).stdout.strip()
    return (r.stdout.strip() or "sin-git") + ("+cambios" if sucio else "")


def sha_requisitos() -> str:
    p = RAIZ / "requirements-caja.txt"
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "sin-requirements-caja"


def ejecutor_local(trabajo: dict, estrategia_src: str, barras) -> dict:
    """Solo para tests con datos simulados y estrategias propias: corre en este proceso."""
    ns = runpy.run_path(str(_archivo_temporal(estrategia_src)), run_name="estrategia")
    return {"estado": "ok", "decisiones": caja.calcular(trabajo, barras, ns["posiciones"]), "caja": "local"}


def _archivo_temporal(src: str) -> Path:
    import tempfile
    f = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False)
    f.write(src)
    f.close()
    return Path(f.name)


def ejecutor_caja(trabajo: dict, estrategia_src: str, barras) -> dict:
    id_ = cola.enviar(trabajo, estrategia_src, barras.a_npz())
    return cola.esperar(id_, segundos=trabajo.get("limite_segundos", 1800) + 120)


def cortes_truncamiento(n: int, k: int, semilla: int) -> list[int]:
    rng = np.random.default_rng(semilla)
    return sorted(set(rng.integers(max(2, n // 10), n, size=k).tolist()) | {n - 1})


def ejecutar(hipotesis_id: str, estrategia: Path, barras, parametros: list[dict], *, tramo: str,
             con=None, ejecutor=None, apertura_id: int | None = None, cfg: dict | None = None,
             walk_forward: bool | None = None) -> dict:
    """Corre una hipótesis sellada. Cada juego de parámetros es un intento registrado."""
    cfg = cfg or leer_config()
    if tramo in ("trabajo", "reservado") and ejecutor is not None and ejecutor is not ejecutor_caja:
        raise PermissionError("sobre datos reales la estrategia corre solo en el sandbox")
    ejecutor = ejecutor or ejecutor_caja
    src = Path(estrategia).read_text(encoding="utf-8")
    est = cfg["estadistica"]
    n = len(barras)
    cortes = cortes_truncamiento(n, int(est["cortes_truncamiento"]), int(est["semilla"]))
    trabajo = {"id": cola.nuevo_id(), "parametros": parametros, "cortes": cortes,
               "limite_segundos": int(cfg["sandbox"]["limite_segundos"]),
               "simbolo": barras.simbolo, "marco": barras.marco}

    con = con or registro.abrir()
    info_datos = {"simbolo": barras.simbolo, "marco": barras.marco, "desde": str(barras.inicio[0]),
                  "hasta": str(barras.inicio[-1]), "barras": n, "ajustado": barras.ajustado,
                  "notas": list(barras.notas)}
    if getattr(barras, "fuente", "lab_velas") not in ("lab_velas", "simulado") or \
            (getattr(barras, "fuente", "lab_velas") == "simulado" and tramo != "simulado"):
        # F3-10: otra fuente es otro conjunto de intentos; no se usa en corridas sin instrucción.
        raise ValueError(f"datos de {barras.fuente}: todavía no se usan en corridas")
    conjunto = f"lab_velas@{datos.leer_config()['sha256'][:8]}:{barras.simbolo}/{barras.marco}" \
        if tramo != "simulado" else f"simulado:{barras.simbolo}/{barras.marco}"
    comunes = dict(datos=info_datos, conjunto=conjunto, tramo=tramo, commit_git=commit_git(),
                   python=platform.python_version(), requisitos_sha256=sha_requisitos(),
                   semilla=int(est["semilla"]))
    ids = [registro.empezar(con, hipotesis_id, parametros=p, apertura_id=apertura_id if i == 0 else None,
                            **comunes) for i, p in enumerate(parametros)]
    t0 = time.monotonic()
    try:
        salida = ejecutor(trabajo, src, barras)
    except Exception as e:  # noqa: BLE001
        for cid in ids:
            registro.cerrar(con, cid, "error", {"motivo": str(e)[:500]}, time.monotonic() - t0)
        raise
    if salida.get("estado") != "ok":
        for cid in ids:
            registro.cerrar(con, cid, "error", {"motivo": salida.get("motivo") or salida.get("registro", "")[-500:],
                                               "caja": salida}, time.monotonic() - t0)
        return {"estado": "error", "salida": {k: v for k, v in salida.items() if k != "decisiones"}}

    # F3-07: N y dispersión de Sharpe se leen ANTES de cerrar ninguna variante del lote.
    ev = evaluar_lote(barras, salida["decisiones"], parametros, cortes, cfg,
                      n_antes=registro.intentos(con, conjunto),
                      sharpes_antes=registro.sharpes_por_periodo(con, conjunto), walk_forward=walk_forward,
                      referencia=registro.es_referencia(con, hipotesis_id))
    for cid, inf, cur in zip(ids, ev["corridas"], ev["curvas"]):
        estado = inf.pop("estado")
        registro.cerrar(con, cid, estado, inf, time.monotonic() - t0)
        registro.guardar_curva(con, cid, cur)
        inf["corrida_id"], inf["estado"] = cid, estado
    out = {"estado": "ok", "corridas": ev["corridas"], "caja": salida.get("caja")}
    for k in ("walk_forward", "pbo"):
        if ev["lote"][k] is not None:
            out[k] = ev["lote"][k]
    return out


def evaluar_lote(barras, dec: dict, parametros: list[dict], cortes: list[int], cfg: dict, *, n_antes: int,
                 sharpes_antes: list[float], walk_forward: bool | None = None, referencia: bool = False) -> dict:
    """Informes y veredictos de un lote de K variantes a partir de sus decisiones. No registra nada.

    F3-07: todas las variantes se evalúan con la misma N (`n_antes` + K) y la misma dispersión de
    Sharpe (las de antes más las K), así que el resultado no depende del orden. El walk-forward y el
    PBO del lote (con las variantes que pasan la prueba de truncamiento, si son al menos dos) se
    calculan antes y van al veredicto de cada variante.

    Con `referencia` (familia marcada en el registro, F3-08) no hay veredicto: compararla consigo
    misma no tiene sentido. El informe se calcula igual.
    """
    est = cfg["estadistica"]
    n = len(barras)
    modelo = ModeloCostos.desde_config(cfg["costos"])
    lim = cfg["posiciones"]
    ppa = DIAS_ANIO if barras.marco == "1Day" else barras_por_anio(barras.fecha)
    sigma, valor_dia = _sigma_y_valor(barras, float(cfg["costos"].get("sigma_inicial_diaria", 0.01)))
    grupos = None if barras.marco == "1Day" else datos.sesiones(barras)[1:]   # sesión de cada retorno
    ref = barras.c[1:] / barras.c[:-1] - 1                    # comprar y mantener el mismo símbolo
    k_lote = len(parametros)
    n_lote = n_antes + k_lote
    informes, netos, costos_unidad, brutos = [], [], [], []
    for i, p in enumerate(parametros):
        d = dec[f"p{i}"]
        fallos = [t for t in cortes if t < n and not np.array_equal(dec.get(f"corte_{i}_{t}"), d[:t], equal_nan=True)]
        res = backtest.correr(barras.c, d, modelo, minimo=lim["minimo"], maximo=lim["maximo"],
                              sigma=sigma, valor_dia=valor_dia)
        inf = informe(res, ppa, est, n_intentos=n_lote, ref=ref, grupos=grupos)
        inf["parametros"] = p
        inf["truncamiento"] = {"cortes": len(cortes), "fallos": fallos[:20], "pasa": not fallos}
        inf["estado"] = "ok" if not fallos else "rechazada"
        if fallos:
            inf["motivo"] = "mira el futuro: la prueba de truncamiento cambia decisiones"
        # Costo por unidad operada OBSERVADO (spread, impacto, comisión, cargos de venta y
        # liquidación final): contra él se compara el costo de equilibrio (F3-07).
        rot = float(np.sum(res.cambios))
        costos_unidad.append(float(np.sum(res.costos)) / rot if rot > 0 else modelo.medio_spread + modelo.comision)
        inf["costos"]["costo_por_unidad_observado"] = costos_unidad[-1]
        informes.append(inf)
        netos.append(res.neto)
        brutos.append(res.bruto)

    wf = walk_forward if walk_forward is not None else k_lote > 1
    ok = [i for i, x in enumerate(informes) if x["estado"] == "ok"]
    lote = {"variantes": k_lote, "n_intentos": n_lote, "walk_forward": None, "pbo": None}
    if wf and len(ok) > 1:
        v = cfg["walk_forward"][barras.marco]
        dec_ok = {json.dumps(parametros[i], sort_keys=True): dec[f"p{i}"] for i in ok}
        w = backtest.walk_forward(barras.c, dec_ok, modelo, int(v["eleccion"]), int(v["operacion"]),
                                  criterio=lambda r: metricas.sharpe(r) if len(r) > 2 else -np.inf,
                                  minimo=lim["minimo"], maximo=lim["maximo"], sigma=sigma, valor_dia=valor_dia)
        if len(w["neto"]) > 2:
            lote["walk_forward"] = {
                "sharpe": metricas.sharpe(w["neto"], ppa), "anual_compuesto": metricas.anual_compuesto(w["neto"], ppa),
                "periodos": len(w["neto"]), "bloques": len(w["elecciones"]),
                "elecciones": [e["param"] for e in w["elecciones"]]}
        lote["pbo"] = metricas.pbo(np.column_stack([netos[i] for i in ok]), int(est.get("pbo_bloques", 10)))
    srs = list(sharpes_antes) + [x["resumen"]["sharpe"]["valor"] / ppa ** 0.5 for x in informes]
    sd = float(np.std(srs, ddof=1)) if len(srs) > 1 else None
    for inf, cu in zip(informes, costos_unidad):
        inf["lote"] = lote
        if referencia:
            inf["veredicto"] = {"estado": "no aplica", "motivo": "es la referencia"}
            continue
        inf["veredicto"] = veredicto.evaluar(
            inf, n_intentos=n_lote, sd_sharpes=sd, costo_unidad=cu, walk_forward=lote["walk_forward"],
            pbo=lote["pbo"]["pbo"] if lote["pbo"] else None)
    return {"corridas": informes, "lote": lote,
            "curvas": [curva_diaria(barras, b, nt, ref) for b, nt in zip(brutos, netos)]}


def curva_diaria(barras, bruto, neto, ref) -> dict:
    """Curva de capital de 1 al empezar, un punto por día (el cierre de la última barra de cada
    fecha): bruta, neta y la de comprar y mantener el mismo símbolo (F4-01, para el panel)."""
    f = np.asarray(barras.fecha)
    ultima = np.r_[f[1:] != f[:-1], True] if len(f) else np.zeros(0, bool)
    capital = lambda r: np.r_[1.0, np.cumprod(1 + np.asarray(r, dtype=float))][ultima]  # noqa: E731
    return {"fechas": f[ultima].tolist(), "bruta": capital(bruto), "neta": capital(neto), "referencia": capital(ref)}


def _sigma_y_valor(barras, sigma_inicial: float = 0.01):
    """Volatilidad diaria y valor negociado por día que usa el costo de impacto de cada barra (F3-07).

    Por sesiones (en diario cada barra es una sesión). Las barras de la sesión d usan solo sesiones
    TERMINADAS antes de d:
    - sigma: EWMA 0.94 por día de los retornos log de cierre a cierre de esas sesiones; arranca en
      `sigma_inicial` (de motor.yaml) mientras no hay retornos pasados.
    - valor_dia: media de precio × volumen por sesión de las 20 sesiones anteriores (o las que haya).
      La primera sesión no tiene pasado: valor_dia = inf (sin impacto).
    """
    c, v = np.asarray(barras.c, dtype=float), np.asarray(barras.v, dtype=float)
    ses = datos.sesiones(barras)
    if not len(c):
        return np.zeros(0), np.zeros(0)
    s_n = int(ses[-1]) + 1
    ultima = np.r_[ses[1:] != ses[:-1], True]
    cierre = c[ultima]                                    # cierre de cada sesión
    valor = np.bincount(ses, weights=c * v, minlength=s_n)
    sig = np.empty(s_n)
    var = sigma_inicial ** 2
    for d in range(s_n):
        if d >= 2:                                        # retorno de la sesión d−1 (ya terminada)
            x = math.log(cierre[d - 1] / cierre[d - 2])
            var = 0.94 * var + 0.06 * x * x
        sig[d] = math.sqrt(var)
    acum = np.r_[0.0, np.cumsum(valor)]
    d = np.arange(s_n)
    desde = np.maximum(0, d - 20)
    cuantas = d - desde
    with np.errstate(divide="ignore", invalid="ignore"):
        vd = np.where(cuantas > 0, (acum[d] - acum[desde]) / np.maximum(cuantas, 1), np.inf)
    return sig[ses], vd[ses]


def informe(res, ppa: float, est: dict, n_intentos: int, ref=None, grupos=None) -> dict:
    """`grupos`: sesión de cada periodo (intradía), para el bootstrap de bloques de sesiones enteras."""
    B, semilla = int(est["bootstrap"]), int(est["semilla"])
    neto = res.neto
    asim, curt = metricas.momentos(neto) if np.std(neto) > 0 else (0.0, 3.0)
    sr_p = metricas.sharpe(neto)
    out = {
        "resumen": metricas.resumen(neto, ppa, posicion=res.posicion, B=B, semilla=semilla, grupos=grupos),
        "total": encadenar(neto),
        "total_bruto": encadenar(res.bruto),
        "sharpe_bruto": metricas.sharpe(res.bruto, ppa),
        "t": metricas.t_stat(neto) if np.std(neto) > 0 else 0.0,
        "colas": metricas.colas(neto) if np.std(neto) > 0 else None,
        "var_es_99": metricas.var_es(neto, 0.99),
        "kelly": metricas.kelly(neto, ppa, B=B, semilla=semilla, grupos=grupos) if np.std(neto) > 0 else None,
        "costos": metricas.rotacion_y_equilibrio(res.bruto, res.cambios, ppa),
        "intentos_en_conjunto": n_intentos,
        "psr_0": metricas.psr(sr_p, 0.0, len(neto), asim, curt) if np.std(neto) > 0 else None,
        "notas": res.notas,
        "operaciones": metricas.operaciones(res.posicion, neto, ppa, grupos),
    }
    if ref is not None:
        out["referencia"] = metricas.referencia(ref, ppa)
    out["p"] = metricas.p_dos_lados(out["t"])
    out["nota_t_p"] = "aproximados: t y p analíticos, sin corregir autocorrelación"
    if np.std(neto) > 0:
        out["caida"] = metricas.caida_y_exposicion(neto, B=B, semilla=semilla, grupos=grupos)
        if ref is not None and np.std(ref) > 0:
            out["frente_a_comprar_y_mantener"] = metricas.frente_a_referencia(neto, ref, ppa, B=B, semilla=semilla,
                                                                             grupos=grupos)
    return out
