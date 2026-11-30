"""Veredicto (F3-01 paso 6): calcula cada criterio de config/veredicto.yaml. No decide nada si el
archivo dice `activo: false` (los umbrales los aprueba Lestard)."""

from __future__ import annotations

import yaml

from . import CONFIG, metricas


def leer(ruta=CONFIG / "veredicto.yaml") -> dict:
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def evaluar(inf: dict, *, n_intentos: int, sd_sharpes: float | None, costo_unidad: float,
            sharpe_referencia: float | None, walk_forward: dict | None = None, pbo: float | None = None,
            cfg: dict | None = None) -> dict:
    """`inf`: el informe de una corrida (motor.corrida.informe). Sharpe anual; DSR por periodo."""
    cfg = cfg or leer()
    c = cfg["criterios"]
    res = inf["resumen"]
    t = res["periodos"]
    ppa = t / res["anios"]
    sr_anual = walk_forward["sharpe"] if walk_forward else res["sharpe"]["valor"]
    sr_p = res["sharpe"]["valor"] / ppa ** 0.5
    asim = (inf.get("colas") or {}).get("asimetria", 0.0)
    curt = (inf.get("colas") or {}).get("curtosis", 3.0)
    sd = sd_sharpes if sd_sharpes is not None and n_intentos > 1 else 0.0
    d = metricas.dsr(sr_p, sd, max(1, n_intentos), t, asim, curt)
    ymin = metricas.anios_minimos(max(1, n_intentos), c["sharpe_meta_anual"])
    ceq = inf["costos"]["costo_equilibrio"]
    filas = [
        ("truncamiento", inf["truncamiento"]["pasa"], "pasa", inf["truncamiento"]["pasa"]),
        ("dsr", round(d["dsr"], 4), f">= {c['dsr_minimo']} (N={n_intentos})", d["dsr"] >= c["dsr_minimo"]),
        ("sharpe_neto", round(sr_anual, 3), f">= {c['sharpe_neto_minimo']} ({'walk-forward' if walk_forward else 'tramo completo'})",
         sr_anual >= c["sharpe_neto_minimo"]),
        ("ic95_sharpe_bajo", round(res["sharpe"]["ic95"][0], 3), f"> {c['ic95_sharpe_bajo_minimo']}",
         res["sharpe"]["ic95"][0] > c["ic95_sharpe_bajo_minimo"]),
        ("costo_equilibrio", round(ceq, 6), f">= {c['costo_equilibrio_multiplo']} × {costo_unidad:.6f}",
         ceq >= c["costo_equilibrio_multiplo"] * costo_unidad),
        ("anios", round(res["anios"], 2), f">= Y_min {ymin:.2f}", res["anios"] >= ymin),
    ]
    if pbo is not None:
        filas.append(("pbo", round(pbo, 3), f"<= {c['pbo_maximo']}", pbo <= c["pbo_maximo"]))
    if c.get("supera_comprar_y_mantener") and sharpe_referencia is not None:
        filas.append(("supera_comprar_y_mantener", round(sr_anual, 3), f"> {sharpe_referencia:.3f}",
                      sr_anual > sharpe_referencia))
    criterios = [{"criterio": n, "valor": v, "umbral": u, "cumple": bool(ok)} for n, v, u, ok in filas]
    todos = all(x["cumple"] for x in criterios)
    if not cfg.get("activo"):
        veredicto = "sin activar (los umbrales los decide Lestard)"
    else:
        veredicto = "pasa" if todos else "no pasa"
    return {"veredicto": veredicto, "cumpliria_todo": todos, "criterios": criterios, "vara_dsr": d["vara"]}
