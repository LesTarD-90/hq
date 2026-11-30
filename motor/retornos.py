"""Retornos, encadenado, anualización y volatilidad (fichas 01 y 08).

Regla: los retornos log se suman en el tiempo; los simples se ponderan entre activos.
"""

from __future__ import annotations

import math

import numpy as np

DIAS_ANIO = 252


def simples(precios) -> np.ndarray:
    p = np.asarray(precios, dtype=float)
    return p[1:] / p[:-1] - 1


def log(precios) -> np.ndarray:
    p = np.asarray(precios, dtype=float)
    return np.diff(np.log(p))


def encadenar(simples_) -> float:
    """Retorno total de una serie de retornos simples: prod(1 + R) - 1."""
    return float(np.prod(1 + np.asarray(simples_, dtype=float)) - 1)


def subida_para_recuperar(caida: float) -> float:
    return 1 / (1 + caida) - 1


def anual_compuesto(total: float, periodos: int, periodos_por_anio: float = DIAS_ANIO) -> float:
    """Retorno anual compuesto (geométrico) a partir del total de `periodos` periodos."""
    if periodos <= 0:
        return float("nan")
    return (1 + total) ** (periodos_por_anio / periodos) - 1


def media_geometrica(simples_) -> float:
    r = np.asarray(simples_, dtype=float)
    return float(np.exp(np.mean(np.log1p(r))) - 1)


def volatilidad(simples_o_log, periodos_por_anio: float | None = DIAS_ANIO, ddof: int = 1,
                es_log: bool = False) -> float:
    """Volatilidad con retornos log y ddof=1. `periodos_por_anio=None` devuelve la del periodo."""
    r = np.asarray(simples_o_log, dtype=float)
    r = r if es_log else np.log1p(r)
    s = float(np.std(r, ddof=ddof))
    return s if periodos_por_anio is None else s * math.sqrt(periodos_por_anio)


def ewma_vol(r_log, lam: float = 0.94) -> np.ndarray:
    """Volatilidad EWMA por periodo (sin anualizar). La posición t usa solo hasta t."""
    r = np.asarray(r_log, dtype=float)
    out = np.empty_like(r)
    v = r[: min(len(r), 20)].var() if len(r) else 0.0
    for i, x in enumerate(r):
        v = lam * v + (1 - lam) * x * x
        out[i] = math.sqrt(v)
    return out


def barras_por_anio(fechas) -> float:
    """Barras por año reales de una serie (para anualizar en 5 minutos)."""
    f = np.asarray(fechas)
    dias = len(np.unique(f))
    return len(f) / dias * DIAS_ANIO if dias else float("nan")


def caida_maxima(simples_) -> float:
    """Caída máxima (negativa) de la curva de capital prod(1 + R)."""
    curva = np.cumprod(1 + np.asarray(simples_, dtype=float))
    pico = np.maximum.accumulate(np.r_[1.0, curva])[1:]
    return float(np.min(curva / pico - 1)) if len(curva) else 0.0
