"""Simulación (fichas 16, 17 y 24): mercados sin ventaja, remuestreo por bloques de la caída
máxima y el modelo log-normal exacto como caso de validación del simulador."""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

from .metricas import bootstrap_bloques
from .retornos import caida_maxima

N01 = NormalDist()


def mercado_sin_ventaja(dias: int, vol_diaria: float = 0.01, semilla: int = 0, colas_t: float | None = None,
                        precio0: float = 100.0) -> np.ndarray:
    """Precios de un mercado de media cero en log (sin ventaja). Con `colas_t`, días t(ν) reescalados."""
    rng = np.random.default_rng(semilla)
    if colas_t:
        z = rng.standard_t(colas_t, dias) * math.sqrt((colas_t - 2) / colas_t)
    else:
        z = rng.standard_normal(dias)
    return precio0 * np.exp(np.r_[0.0, np.cumsum(z * vol_diaria)])


def distribucion_caida_maxima(r, B: int = 2000, bloque: int | None = None, semilla: int = 0) -> dict:
    caidas = bootstrap_bloques(r, caida_maxima, B=B, bloque=bloque, semilla=semilla)
    return {"mediana": float(np.median(caidas)), "p05": float(np.quantile(caidas, 0.05)),
            "p01": float(np.quantile(caidas, 0.01)), "observada": caida_maxima(r)}


def lognormal_exacto(w0: float, mu: float, sigma: float, anios: float, percentiles=(10, 50, 90)) -> dict:
    """Respuestas exactas del modelo log-normal (ficha 16): percentiles, P(pérdida) y media."""
    g = mu - sigma ** 2 / 2
    sd = sigma * math.sqrt(anios)
    return {
        "percentiles": {u: w0 * math.exp(g * anios + N01.inv_cdf(u / 100) * sd) for u in percentiles},
        "p_perdida": N01.cdf(-g * math.sqrt(anios) / sigma),
        "media": w0 * math.exp(mu * anios),
    }


def lognormal_simulado(w0: float, mu: float, sigma: float, anios: int, caminos: int, semilla: int) -> dict:
    rng = np.random.default_rng(semilla)
    g = mu - sigma ** 2 / 2
    final = w0 * np.exp(rng.normal(g, sigma, (caminos, anios)).sum(axis=1))
    return {"percentiles": dict(zip((10, 50, 90), np.percentile(final, [10, 50, 90]))),
            "p_perdida": float(np.mean(final < w0)), "media": float(final.mean()),
            "se_media": float(final.std(ddof=1) / math.sqrt(caminos))}


def barras_simuladas(marco: str, sesiones: int, semilla: int = 0, desde: str = "2016-01-04",
                     vol_diaria: float = 0.01, precio0: float = 100.0, simbolo: str = "SIM"):
    """Barras simuladas sin ventaja con la forma de las reales (F4-01): días hábiles desde `desde`,
    medias jornadas del calendario, 78 barras de 5 min por sesión normal (42 en media jornada),
    volatilidad GARCH con colas t(5) y `cierre_min` igual que en `datos.cargar`. No son datos reales:
    sirven para las comprobaciones del Coordinador y para el ensayo general."""
    from datetime import date, datetime, timedelta
    from zoneinfo import ZoneInfo

    from . import datos
    from .calibracion import garch_t

    if marco not in datos.MARCOS:
        raise ValueError(f"marco {marco!r}")
    ny = ZoneInfo("America/New_York")
    rng = np.random.default_rng(semilla)
    cal = datos.leer_calendario()
    dias, d = [], date.fromisoformat(desde)
    while len(dias) < sesiones:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    cierres = datos.cierre_programado([str(x) for x in dias], cal)
    inicio = []
    if marco == "1Day":
        for x in dias:
            inicio.append(datetime(x.year, x.month, x.day, tzinfo=ny).isoformat())
        por_barra = vol_diaria
    else:
        for x, cm in zip(dias, cierres):
            for m in range(9 * 60 + 30, int(cm), 5):
                inicio.append(datetime(x.year, x.month, x.day, m // 60, m % 60, tzinfo=ny).isoformat())
        por_barra = vol_diaria / math.sqrt(78)
    n = len(inicio)
    e = garch_t(rng, n, 1)[:, 0] * por_barra
    c = precio0 * np.exp(np.cumsum(e))
    o = np.r_[precio0, c[:-1]] * np.exp(rng.normal(0, por_barra / 4, n))
    ancho = np.abs(rng.normal(0, por_barra / 2, n))
    h = np.maximum(o, c) * np.exp(ancho)
    l = np.minimum(o, c) * np.exp(-ancho)
    v = np.round(rng.lognormal(13 if marco == "5Min" else 17, 0.4, n))
    inicio = np.array(inicio)
    b = datos.Barras(simbolo, marco, inicio, o, h, l, c, v, notas=("datos simulados",))
    from dataclasses import replace
    return replace(b, cierre_min=datos.cierre_programado(b.fecha, cal), fuente="simulado")
