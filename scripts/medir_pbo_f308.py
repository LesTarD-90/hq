"""F3-08 punto 3: cómo se comporta el PBO con pocas variantes. SOLO MIDE; no cambia ninguna regla.

Datos SIMULADOS con el simulador de la calibración (motor/calibracion.py: diarias GARCH(1,1) con t(5),
8.9 años, mercado parecido a SPY). Sin costos, sin registro, nada sobre datos reales.

Dos casos, con K = 2, 3, 5 y 10 variantes:
  "iguales": K variantes casi idénticas (correlación 0.95 entre ellas), todas con el mismo Sharpe real.
  "una":     una variante con ventaja real y K−1 sin ninguna (como la calibración).
En cada simulación se calcula el PBO del lote (CSCV, 10 bloques, metricas.pbo), el walk-forward del
lote (2 años para elegir, 6 meses para operar, ventanas del motor) y el veredicto de la variante con
mejor Sharpe en el tramo completo, con los umbrales de config/veredicto.yaml (juego C), N = K:
  - sin PBO: DSR, Sharpe de walk-forward, IC del Sharpe, años (Y_min) y P(mejor que el mercado);
  - con PBO: además, PBO > 0.5 → "no pasa" y "pasa" exige PBO <= 0.2.

Uso (como hq, en /home/hq/HQ): venv/bin/python scripts/medir_pbo_f308.py [sims]
"""
import json
import math
import sys
import time

import numpy as np

sys.path.insert(0, "/home/hq/HQ")
from motor import backtest, calibracion as cal, metricas, veredicto  # noqa: E402

DIAS = cal.DIAS
CORR_VARIANTES = 0.95
KS = (2, 3, 5, 10)
SR_IGUALES = (0.0, 0.5, 1.0, 1.5)
SR_UNA = (0.5, 1.0, 1.5)


def umbrales() -> dict:
    v = veredicto.leer()
    c, np_ = v["criterios"], v["no_pasa"]
    return {"dsr_minimo": c["dsr_minimo"], "sharpe_neto_minimo": c["sharpe_neto_minimo"],
            "sharpe_meta_anual": c["sharpe_meta_anual"], "dsr_no_pasa": np_["dsr_menor_que"],
            "p_mejor_minimo": c["p_mejor_que_referencia_minimo"],
            "p_mejor_no_pasa": np_["p_mejor_que_referencia_menor_que"],
            # Umbrales del PBO que regían en la F3-08; desde la F3-09 el PBO es informativo.
            "pbo_maximo": 0.2, "pbo_no_pasa": 0.5}


def iguales(rng, k: int, sr: float):
    zm = cal.garch_t(rng, DIAS, 1)[:, 0]
    m = cal.SR_M * cal.VOL_M / 252 + cal.VOL_M / math.sqrt(252) * zm
    z0 = cal.RHO * zm + math.sqrt(1 - cal.RHO ** 2) * cal.garch_t(rng, DIAS, 1)[:, 0]
    z = math.sqrt(CORR_VARIANTES) * z0[:, None] + math.sqrt(1 - CORR_VARIANTES) * cal.garch_t(rng, DIAS, k)
    return m, sr * cal.VOL_S / 252 + cal.VOL_S / math.sqrt(252) * z


def walk_forward(s) -> float:
    oos = []
    for a, b, c in backtest.ventanas(len(s), 504, 126):
        j = int(np.argmax(cal._sharpe_filas(s[a:b].T)))
        oos.append(s[b:c, j])
    return metricas.sharpe(np.concatenate(oos), 252)


def una_sim(rng, caso: str, k: int, sr: float, u: dict, B: int) -> dict:
    m, s = iguales(rng, k, sr) if caso == "iguales" else cal.mercado_y_estrategias(rng, k, sr, DIAS)
    srs = cal._sharpe_filas(s.T)
    j = int(np.argmax(srs))
    sd = float(np.std(srs / math.sqrt(252), ddof=1))
    c = cal.criterios(s[:, j], m, k, sd, rng, B=B, umbrales=u)
    c["sharpe"] = walk_forward(s)                  # con varias variantes el motor usa el walk-forward
    sin = cal.estado(c, u)
    pbo = metricas.pbo(s, 10)["pbo"]
    con = "no pasa" if pbo > u["pbo_no_pasa"] else ("más datos" if sin == "pasa" and pbo > u["pbo_maximo"] else sin)
    return {"pbo": pbo, "sin": sin, "con": con, "real": caso == "una" and j == 0}


def celda(caso: str, k: int, sr: float, sims: int, semilla: int, u: dict, B: int) -> dict:
    rng = np.random.default_rng(semilla)
    xs = [una_sim(rng, caso, k, sr, u, B) for _ in range(sims)]
    pbo = np.array([x["pbo"] for x in xs])
    reparto = lambda clave: {e: sum(x[clave] == e for x in xs) / sims for e in ("pasa", "más datos", "no pasa")}
    return {"caso": caso, "K": k, "sharpe_real": sr, "sims": sims,
            "pbo_mediana": float(np.median(pbo)), "pbo_mayor_0_2": float(np.mean(pbo > 0.2)),
            "pbo_mayor_0_5": float(np.mean(pbo > 0.5)), "sin_pbo": reparto("sin"), "con_pbo": reparto("con"),
            "elegida_es_la_real": (sum(x["real"] for x in xs) / sims) if caso == "una" else None}


def main() -> int:
    sims = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    u, B = umbrales(), 300
    t0 = time.monotonic()
    out = []
    semilla = 20261201
    for caso, srs in (("iguales", SR_IGUALES), ("una", SR_UNA)):
        for sr in srs:
            for k in KS:
                semilla += 1
                out.append(celda(caso, k, sr, sims, semilla, u, B))
                print(json.dumps(out[-1], ensure_ascii=False), file=sys.stderr, flush=True)
    print(json.dumps({"umbrales": u, "corr_variantes": CORR_VARIANTES, "dias": DIAS, "bootstrap": B,
                      "segundos": round(time.monotonic() - t0), "celdas": out}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
