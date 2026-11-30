"""Calibración del veredicto con datos SIMULADOS (F3-06). Ningún intento sobre datos reales.

Mercado de referencia parecido a SPY 2016-2024 y estrategias con colas gruesas y rachas de
volatilidad: GARCH(1,1) con innovaciones t(5). Una búsqueda de N intentos tiene a lo sumo una
estrategia con ventaja real (Sharpe verdadero s) y N−1 sin ventaja; se elige la de mejor Sharpe en
el tramo de trabajo y se le pasa el veredicto con la N del registro. Después, el tramo reservado.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

from . import metricas

N01 = NormalDist()
DIAS = 2242            # 8.9 años de diarias (tramo de trabajo)
RESERVADO = 500        # 2 años
VOL_M, SR_M = 0.16, 0.88   # mercado: volatilidad y Sharpe anuales parecidos a SPY 2016-2024
VOL_S, RHO = 0.10, 0.5     # estrategia: volatilidad anual y correlación con el mercado


def garch_t(rng, dias: int, n: int, nu: float = 5.0, a: float = 0.08, b: float = 0.90) -> np.ndarray:
    """(dias, n) shocks de varianza 1 en promedio, con rachas de volatilidad y colas t(ν)."""
    omega = 1 - a - b
    z = rng.standard_t(nu, (dias, n)) * math.sqrt((nu - 2) / nu)
    h = np.ones(n)
    out = np.empty((dias, n))
    for t in range(dias):
        e = z[t] * np.sqrt(h)
        out[t] = e
        h = omega + a * e * e + b * h
    return out / out.std()


def mercado_y_estrategias(rng, n: int, sr_real: float, dias: int):
    """Retornos diarios del mercado (dias,) y de n estrategias (dias, n). La 0 tiene la ventaja."""
    zm = garch_t(rng, dias, 1)[:, 0]
    m = SR_M * VOL_M / 252 + VOL_M / math.sqrt(252) * zm
    zi = garch_t(rng, dias, n)
    z = RHO * zm[:, None] + math.sqrt(1 - RHO ** 2) * zi
    sr = np.zeros(n)
    sr[0] = sr_real
    s = sr * VOL_S / 252 + VOL_S / math.sqrt(252) * z
    return m, s


def _idx_bloques(rng, n: int, B: int, b: int | None = None) -> np.ndarray:
    b = b or max(1, round(n ** (1 / 3)))
    k = math.ceil(n / b)
    ini = rng.integers(0, n - b + 1, size=(B, k))
    return (ini[:, :, None] + np.arange(b)).reshape(B, -1)[:, :n]


def _sharpe_filas(x) -> np.ndarray:
    return x.mean(axis=-1) / x.std(axis=-1, ddof=1) * math.sqrt(252)


def criterios(s, m, n_intentos: int, sd_sharpes: float, rng, B: int = 300, umbrales: dict | None = None) -> dict:
    """Los números del veredicto para una serie elegida `s` frente al mercado `m` (mismas fechas)."""
    u = umbrales or {}
    t = len(s)
    sr = metricas.sharpe(s, 252)
    idx = _idx_bloques(rng, t, B)
    boot_s, boot_m = _sharpe_filas(s[idx]), _sharpe_filas(m[idx])
    asim, curt = metricas.momentos(s)
    d = metricas.dsr(sr / math.sqrt(252), sd_sharpes if n_intentos > 1 else 0.0, n_intentos, t, asim, curt)
    return {
        "sharpe": sr, "ic_bajo": float(np.quantile(boot_s, 0.025)), "dsr": d["dsr"],
        "anios_ok": t / 252 >= metricas.anios_minimos(n_intentos, u.get("sharpe_meta_anual", 1.0)),
        "p_mejor": float(np.mean(boot_s > boot_m)),     # pareada: mismas fechas en las dos series
        "sharpe_m": metricas.sharpe(m, 252),
    }


def estado(c: dict, u: dict) -> str:
    """Tres estados (F3-06). Ver config/veredicto.yaml para la definición escrita."""
    if c["sharpe"] <= 0 or c["dsr"] < u["dsr_no_pasa"] or c["p_mejor"] < u["p_mejor_no_pasa"]:
        return "no pasa"
    if (c["dsr"] >= u["dsr_minimo"] and c["sharpe"] >= u["sharpe_neto_minimo"] and c["ic_bajo"] > 0
            and c["anios_ok"] and c["p_mejor"] >= u["p_mejor_minimo"]):
        return "pasa"
    return "más datos"


def confirma_reservado(s_res, sr_trabajo: float, u: dict) -> bool:
    """Regla del tramo reservado (propuesta): Sharpe > 0 y sin derrumbe frente al de trabajo."""
    sr_r = metricas.sharpe(s_res, 252)
    se = math.sqrt(1 / (len(s_res) / 252) + 1 / (DIAS / 252))
    return sr_r > u.get("reservado_sharpe_minimo", 0.0) and sr_r >= sr_trabajo - 1.96 * se


def celda(sr_real: float, n: int, sims: int, semilla: int, juegos: dict, B: int = 300) -> dict:
    """Para cada juego de umbrales: proporción de "pasa" reales y falsos, "más datos", "no pasa" y
    lo que confirma el tramo reservado. Todos los juegos se evalúan sobre las mismas simulaciones."""
    rng = np.random.default_rng(semilla)
    claves = ("pasa_real", "pasa_falso", "mas_datos", "no_pasa", "confirma_real", "confirma_falso")
    cuenta = {nombre: dict.fromkeys(claves, 0) for nombre in juegos}
    elegida_real = 0
    for _ in range(sims):
        m, s = mercado_y_estrategias(rng, n, sr_real, DIAS + RESERVADO)
        mt, st = m[:DIAS], s[:DIAS]
        srs = _sharpe_filas(st.T)
        j = int(np.argmax(srs))
        sd = float(np.std(srs / math.sqrt(252), ddof=1)) if n > 1 else 0.0
        c = criterios(st[:, j], mt, n, sd, rng, B=B)
        real = sr_real > 0 and j == 0
        elegida_real += real
        for nombre, u in juegos.items():
            c["anios_ok"] = DIAS / 252 >= metricas.anios_minimos(n, u.get("sharpe_meta_anual", 1.0))
            e = estado(c, u)
            k = cuenta[nombre]
            if e == "pasa":
                k["pasa_real" if real else "pasa_falso"] += 1
                if confirma_reservado(s[DIAS:, j], c["sharpe"], u):
                    k["confirma_real" if real else "confirma_falso"] += 1
            elif e == "más datos":
                k["mas_datos"] += 1
            else:
                k["no_pasa"] += 1
    return {"sims": sims, "elegida_real": elegida_real / sims,
            "juegos": {nombre: {k: v / sims for k, v in c_.items()} for nombre, c_ in cuenta.items()}}


def error(p: float, sims: int) -> float:
    """Error de una proporción al 95 % (ficha 16)."""
    return 1.96 * math.sqrt(max(p * (1 - p), 1 / sims) / sims)
