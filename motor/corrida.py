"""Una corrida completa: datos → sandbox → prueba de truncamiento → backtest → métricas → registro.

Sobre datos reales la estrategia corre siempre en el sandbox (`hq-caja`). Solo con datos simulados
y estrategias del propio motor (tests) se permite el ejecutor local.
"""

from __future__ import annotations

import hashlib
import json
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

    dec = salida["decisiones"]
    modelo = ModeloCostos.desde_config(cfg["costos"])
    lim = cfg["posiciones"]
    ppa = DIAS_ANIO if barras.marco == "1Day" else barras_por_anio(barras.fecha)
    sigma, valor_dia = _sigma_y_valor(barras)
    informes = []
    for i, (cid, p) in enumerate(zip(ids, parametros)):
        d = dec[f"p{i}"]
        fallos = [t for t in cortes if t < n and not np.array_equal(dec.get(f"corte_{i}_{t}"), d[:t], equal_nan=True)]
        res = backtest.correr(barras.c, d, modelo, minimo=lim["minimo"], maximo=lim["maximo"],
                              sigma=sigma, valor_dia=valor_dia)
        ref = barras.c[1:] / barras.c[:-1] - 1          # comprar y mantener el mismo símbolo
        inf = informe(res, ppa, est, n_intentos=registro.intentos(con, conjunto) + 1, ref=ref)
        inf["parametros"] = p
        inf["truncamiento"] = {"cortes": len(cortes), "fallos": fallos[:20], "pasa": not fallos}
        estado = "ok" if not fallos else "rechazada"
        if fallos:
            inf["motivo"] = "mira el futuro: la prueba de truncamiento cambia decisiones"
        # Veredicto (activo desde el 2026-11-29, juego C): con la N y la dispersión de Sharpe del
        # registro para este conjunto, contando esta corrida.
        srs = registro.sharpes_por_periodo(con, conjunto) + [inf["resumen"]["sharpe"]["valor"] / ppa ** 0.5]
        inf["veredicto"] = veredicto.evaluar(
            inf, n_intentos=inf["intentos_en_conjunto"], sd_sharpes=float(np.std(srs, ddof=1)) if len(srs) > 1 else None,
            costo_unidad=modelo.medio_spread + modelo.comision)
        registro.cerrar(con, cid, estado, inf, time.monotonic() - t0)
        inf["corrida_id"], inf["estado"] = cid, estado
        informes.append(inf)

    out = {"estado": "ok", "corridas": informes, "caja": salida.get("caja")}
    wf = walk_forward if walk_forward is not None else len(parametros) > 1
    if wf and all(x["estado"] == "ok" for x in informes):
        v = cfg["walk_forward"][barras.marco]
        dec_ok = {json.dumps(p, sort_keys=True): dec[f"p{i}"] for i, p in enumerate(parametros)}
        w = backtest.walk_forward(barras.c, dec_ok, modelo, int(v["eleccion"]), int(v["operacion"]),
                                  criterio=lambda r: metricas.sharpe(r) if len(r) > 2 else -np.inf,
                                  minimo=lim["minimo"], maximo=lim["maximo"])
        out["walk_forward"] = {"sharpe": metricas.sharpe(w["neto"], ppa),
                               "anual_compuesto": metricas.anual_compuesto(w["neto"], ppa),
                               "periodos": len(w["neto"]), "bloques": len(w["elecciones"])}
    return out


def _sigma_y_valor(barras):
    """Volatilidad diaria (EWMA, solo pasado) y valor negociado por día, por barra."""
    c, v = barras.c, barras.v
    r = np.r_[0.0, np.diff(np.log(c))]
    s = np.empty_like(r)
    var = np.var(r[1:21]) if len(r) > 21 else 1e-4
    for i, x in enumerate(r):
        s[i] = np.sqrt(var)
        var = 0.94 * var + 0.06 * x * x
    if barras.marco != "1Day":
        s = s * np.sqrt(78)
        valor = c * v * 78
    else:
        valor = c * v
    vd = np.convolve(valor, np.ones(20) / 20, mode="full")[: len(valor)]
    vd[:20] = np.cumsum(valor[:20]) / np.arange(1, 21)[: len(valor[:20])]
    return s, np.r_[vd[0], vd[:-1]]


def informe(res, ppa: float, est: dict, n_intentos: int, ref=None) -> dict:
    B, semilla = int(est["bootstrap"]), int(est["semilla"])
    neto = res.neto
    asim, curt = metricas.momentos(neto) if np.std(neto) > 0 else (0.0, 3.0)
    sr_p = metricas.sharpe(neto)
    out = {
        "resumen": metricas.resumen(neto, ppa, B=B, semilla=semilla),
        "total": encadenar(neto),
        "total_bruto": encadenar(res.bruto),
        "sharpe_bruto": metricas.sharpe(res.bruto, ppa),
        "t": metricas.t_stat(neto) if np.std(neto) > 0 else 0.0,
        "colas": metricas.colas(neto) if np.std(neto) > 0 else None,
        "var_es_99": metricas.var_es(neto, 0.99),
        "kelly": metricas.kelly(neto, ppa, B=B, semilla=semilla) if np.std(neto) > 0 else None,
        "costos": metricas.rotacion_y_equilibrio(res.bruto, res.cambios, ppa),
        "intentos_en_conjunto": n_intentos,
        "psr_0": metricas.psr(sr_p, 0.0, len(neto), asim, curt) if np.std(neto) > 0 else None,
        "notas": res.notas,
    }
    out["p"] = metricas.p_dos_lados(out["t"])
    if np.std(neto) > 0:
        out["caida"] = metricas.caida_y_exposicion(neto, B=B, semilla=semilla)
        if ref is not None and np.std(ref) > 0:
            out["frente_a_comprar_y_mantener"] = metricas.frente_a_referencia(neto, ref, ppa, B=B, semilla=semilla)
    return out
