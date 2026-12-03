"""Veredicto (F3-01 paso 6, F3-06): calcula cada criterio de config/veredicto.yaml y el estado que
daría ("pasa", "más datos" o "no pasa"). Con `activo: false` no aplica nada: lo decide Lestard.

F3-09: el PBO va en "informativo" y no entra en el estado (decisión de Lestard del 2026-12-02)."""

from __future__ import annotations

import math

import yaml

from . import CONFIG, metricas


def leer(ruta=CONFIG / "veredicto.yaml") -> dict:
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def evaluar(inf: dict, *, n_intentos: int, sd_sharpes: float | None, costo_unidad: float,
            walk_forward: dict | None = None, pbo: float | None = None, cfg: dict | None = None) -> dict:
    """`inf`: informe de una corrida (motor.corrida.informe). Sharpe anual; el DSR va por periodo."""
    cfg = cfg or leer()
    c, np_ = cfg["criterios"], cfg["no_pasa"]
    res = inf["resumen"]
    t = res["periodos"]
    ppa = t / res["anios"]
    sr = walk_forward["sharpe"] if walk_forward else res["sharpe"]["valor"]
    asim = (inf.get("colas") or {}).get("asimetria", 0.0)
    curt = (inf.get("colas") or {}).get("curtosis", 3.0)
    sd = sd_sharpes if sd_sharpes is not None and n_intentos > 1 else 0.0
    d = metricas.dsr(res["sharpe"]["valor"] / math.sqrt(ppa), sd, max(1, n_intentos), t, asim, curt)
    ymin = metricas.anios_minimos(max(1, n_intentos), c["sharpe_meta_anual"])
    ceq = inf["costos"]["costo_equilibrio"]
    ref = inf.get("frente_a_comprar_y_mantener")
    p_mejor = ref["p_mejor"] if ref else None
    pasa = [
        ("truncamiento", inf["truncamiento"]["pasa"], "pasa", inf["truncamiento"]["pasa"]),
        ("dsr", round(d["dsr"], 4), f">= {c['dsr_minimo']} (N={n_intentos})", d["dsr"] >= c["dsr_minimo"]),
        ("sharpe_neto", round(sr, 3), f">= {c['sharpe_neto_minimo']} ({'walk-forward' if walk_forward else 'tramo completo'})",
         sr >= c["sharpe_neto_minimo"]),
        ("ic95_sharpe_bajo", round(res["sharpe"]["ic95"][0], 3), f"> {c['ic95_sharpe_bajo_minimo']}",
         res["sharpe"]["ic95"][0] > c["ic95_sharpe_bajo_minimo"]),
        ("costo_equilibrio", round(ceq, 6), f">= {c['costo_equilibrio_multiplo']} × {costo_unidad:.6f}",
         ceq >= c["costo_equilibrio_multiplo"] * costo_unidad),
        ("anios", round(res["anios"], 2), f">= Y_min {ymin:.2f}", res["anios"] >= ymin),
    ]
    if p_mejor is not None:
        pasa.append(("p_mejor_que_comprar_y_mantener", round(p_mejor, 3), f">= {c['p_mejor_que_referencia_minimo']}",
                     p_mejor >= c["p_mejor_que_referencia_minimo"]))
    motivos_no = []
    if not inf["truncamiento"]["pasa"]:
        motivos_no.append("mira el futuro")
    if d["dsr"] < np_["dsr_menor_que"]:
        motivos_no.append(f"DSR {d['dsr']:.3f} < {np_['dsr_menor_que']}")
    if np_.get("sharpe_neto_no_positivo") and sr <= 0:
        motivos_no.append("Sharpe neto <= 0")
    if np_.get("costo_equilibrio_menor_que_costo") and ceq < costo_unidad:
        motivos_no.append("pierde con los costos estimados")
    if p_mejor is not None and p_mejor < np_["p_mejor_que_referencia_menor_que"]:
        motivos_no.append(f"P(mejor que comprar y mantener) {p_mejor:.2f} < {np_['p_mejor_que_referencia_menor_que']}")
    criterios = [{"criterio": n, "valor": v, "umbral": u, "cumple": bool(ok)} for n, v, u, ok in pasa]
    estado = "no pasa" if motivos_no else ("pasa" if all(x["cumple"] for x in criterios) else "más datos")
    return {"estado_que_daria": estado, "aplicado": bool(cfg.get("activo")),
            "veredicto": estado if cfg.get("activo") else "sin activar (los umbrales los decide Lestard)",
            "criterios": criterios, "motivos_no_pasa": motivos_no, "vara_dsr": d["vara"],
            "caida": inf.get("caida"), "frente_a_comprar_y_mantener": ref,
            # F3-09: el PBO se muestra y no decide (decisión de Lestard del 2026-12-02).
            "informativo": {"pbo": round(pbo, 3) if pbo is not None else None}}
