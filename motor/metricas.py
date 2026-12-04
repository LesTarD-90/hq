"""Métricas y pruebas estadísticas (fichas 15 a 20, 24, 58 y 60). Solo calculan; no deciden.

Convenciones: retornos simples por periodo; Sharpe sin tasa libre de riesgo; desviaciones con
ddof=1 salvo en los momentos (asimetría y curtosis, que usan la de la población como el curso).
"""

from __future__ import annotations

import math
from itertools import combinations
from statistics import NormalDist

import numpy as np

from .retornos import DIAS_ANIO, caida_maxima

N01 = NormalDist()
EULER = 0.5772156649


# ---------------------------------------------------------------------------- básicas

def sharpe(r, periodos_por_anio: float | None = None) -> float:
    r = np.asarray(r, dtype=float)
    s = np.std(r, ddof=1)
    d = float(np.mean(r) / s) if s > 0 else 0.0
    return d if periodos_por_anio is None else d * math.sqrt(periodos_por_anio)


def anual_compuesto(r, periodos_por_anio: float = DIAS_ANIO) -> float:
    r = np.asarray(r, dtype=float)
    return float(np.exp(np.sum(np.log1p(r)) * periodos_por_anio / len(r)) - 1) if len(r) else float("nan")


def tasa_acierto(r, posicion=None) -> float:
    """Proporción de periodos con ganancia, entre los periodos con posición (o todos)."""
    r = np.asarray(r, dtype=float)
    m = np.ones(len(r), bool) if posicion is None else np.asarray(posicion) != 0
    return float(np.mean(r[m] > 0)) if m.any() else float("nan")


def autocorrelacion(r, lag: int = 1) -> float:
    r = np.asarray(r, dtype=float)
    if len(r) <= lag + 1:
        return float("nan")
    a, b = r[:-lag] - r.mean(), r[lag:] - r.mean()
    return float(np.sum(a * b) / np.sum((r - r.mean()) ** 2))


def momentos(r) -> tuple[float, float]:
    """(asimetría, curtosis) con la desviación de la población; curtosis 3 en la normal."""
    r = np.asarray(r, dtype=float)
    z = (r - r.mean()) / r.std()
    return float(np.mean(z ** 3)), float(np.mean(z ** 4))


# ---------------------------------------------------------------------------- bootstrap

def indices_bloques(n: int, B: int = 2000, semilla: int = 0, bloque: int | None = None, grupos=None):
    """Índices de B remuestras por bloques, una por vez (ficha 19).

    Sin `grupos`: bloques de `bloque` periodos seguidos (por defecto round(n^(1/3))).
    Con `grupos` (la sesión de cada periodo, F3-07): bloques de sesiones ENTERAS seguidas, de
    round(sesiones^(1/3)) sesiones, hasta juntar n periodos. Así un bloque nunca corta una sesión.
    """
    rng = np.random.default_rng(semilla)
    if grupos is None:
        b = bloque or max(1, round(n ** (1 / 3)))
        k = math.ceil(n / b)
        for fila in rng.integers(0, n - b + 1, size=(B, k)):
            yield (fila[:, None] + np.arange(b)).reshape(-1)[:n]
        return
    g = np.asarray(grupos)
    if len(g) != n:
        raise ValueError("grupos debe tener un valor por periodo")
    ini = np.flatnonzero(np.r_[True, g[1:] != g[:-1]])
    fin = np.r_[ini[1:], n]
    s = len(ini)
    b = bloque or max(1, round(s ** (1 / 3)))
    b = min(b, s)
    largo = fin[b - 1:] - ini[: s - b + 1]          # periodos de cada bloque posible
    k = math.ceil(n / int(largo.min()))              # bloques que aseguran llegar a n
    for fila in rng.integers(0, s - b + 1, size=(B, k)):
        yield np.concatenate([np.arange(ini[j], fin[j + b - 1]) for j in fila])[:n]


def bootstrap_bloques(r, estadistico, B: int = 2000, bloque: int | None = None, semilla: int = 0,
                      grupos=None) -> np.ndarray:
    """Valores del estadístico en B remuestras por bloques (ver `indices_bloques`)."""
    r = np.asarray(r, dtype=float)
    return np.array([estadistico(r[i]) for i in indices_bloques(len(r), B, semilla, bloque, grupos)])


def intervalo(valores, nivel: float = 0.95) -> tuple[float, float]:
    a = (1 - nivel) / 2
    return float(np.quantile(valores, a)), float(np.quantile(valores, 1 - a))


def resumen(r, periodos_por_anio: float = DIAS_ANIO, posicion=None, B: int = 2000, semilla: int = 0,
            grupos=None) -> dict:
    """Retorno anual compuesto, Sharpe, volatilidad y caída máxima, con intervalo del 95 % por
    bootstrap de bloques con semilla fija (`grupos`: sesión de cada periodo, para bloques de
    sesiones enteras en intradía). Además, `acierto_barras_invertidas` (F3-07): proporción de los
    periodos con posición distinta de 0 cuyo retorno es positivo. Es descriptivo, sin intervalo."""
    r = np.asarray(r, dtype=float)
    f = {
        "anual_compuesto": lambda x: anual_compuesto(x, periodos_por_anio),
        "sharpe": lambda x: sharpe(x, periodos_por_anio),
        "volatilidad": lambda x: float(np.std(np.log1p(x), ddof=1) * math.sqrt(periodos_por_anio)),
        "caida_maxima": caida_maxima,
    }
    out = {}
    for nombre, fn in f.items():
        boot = bootstrap_bloques(r, fn, B=B, semilla=semilla, grupos=grupos)
        out[nombre] = {"valor": fn(r), "ic95": intervalo(boot[~np.isnan(boot)]) if np.any(~np.isnan(boot)) else None}
    out["acierto_barras_invertidas"] = tasa_acierto(r, posicion) if posicion is not None else None
    out["autocorrelacion_1"] = autocorrelacion(r, 1)
    out["periodos"] = len(r)
    out["anios"] = len(r) / periodos_por_anio
    return out


# ---------------------------------------------------------------------------- pruebas (ficha 20)

def t_stat(r) -> float:
    r = np.asarray(r, dtype=float)
    return float(np.mean(r) / (np.std(r, ddof=1) / math.sqrt(len(r))))


def p_dos_lados(t: float) -> float:
    return math.erfc(abs(t) / math.sqrt(2))


def potencia(sr_anual: float, anios: float, z: float = 1.96) -> float:
    e = sr_anual * math.sqrt(anios)
    return N01.cdf(e - z) + N01.cdf(-e - z)


def anios_para_potencia(sr_anual: float, potencia_: float = 0.8, z: float = 1.96) -> float:
    return ((z + N01.inv_cdf(potencia_)) / sr_anual) ** 2


def bonferroni(p, alpha=0.05) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    return p <= alpha / len(p)


def holm(p, alpha=0.05) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    m, orden = len(p), np.argsort(p)
    pasa = np.zeros(m, bool)
    for i, j in enumerate(orden):
        if p[j] <= alpha / (m - i):
            pasa[j] = True
        else:
            break
    return pasa


def benjamini_hochberg(p, q=0.05, dependencia_arbitraria: bool = False) -> np.ndarray:
    """BH; con `dependencia_arbitraria` es BHY (línea dividida por sum 1/j, ficha 58)."""
    p = np.asarray(p, dtype=float)
    m, orden = len(p), np.argsort(p)
    c = sum(1 / j for j in range(1, m + 1)) if dependencia_arbitraria else 1.0
    lineas = np.arange(1, m + 1) * q / (m * c)
    debajo = np.flatnonzero(p[orden] <= lineas)
    pasa = np.zeros(m, bool)
    if len(debajo):
        pasa[orden[: debajo[-1] + 1]] = True
    return pasa


# ---------------------------------------------------------------------------- ficha 58

def esperado_maximo(n: int) -> float:
    """M_N: valor esperado del mayor de N normales estándar (aproximación del curso)."""
    if n <= 1:
        return 0.0
    return (1 - EULER) * N01.inv_cdf(1 - 1 / n) + EULER * N01.inv_cdf(1 - 1 / (n * math.e))


def psr(sr: float, sr_ref: float, t: int, asimetria: float = 0.0, curtosis: float = 3.0) -> float:
    """Sharpe probabilístico: P(Sharpe verdadero > sr_ref). Sharpe por periodo, t periodos."""
    den = 1 - asimetria * sr + (curtosis - 1) / 4 * sr ** 2
    return N01.cdf((sr - sr_ref) * math.sqrt(t - 1) / math.sqrt(den))


def dsr(sr: float, sd_sharpes: float, n_intentos: int, t: int, asimetria: float = 0.0,
        curtosis: float = 3.0) -> dict:
    """Sharpe deflactado: PSR contra la vara SR0 = sd_sharpes · M_N (todo por periodo)."""
    vara = sd_sharpes * esperado_maximo(n_intentos)
    return {"dsr": psr(sr, vara, t, asimetria, curtosis), "vara": vara, "m_n": esperado_maximo(n_intentos)}


def sharpe_recortado(sr: float, t: int, n_intentos: int) -> float:
    p = 1 - N01.cdf(sr * math.sqrt(t))
    p_aj = min(1.0, n_intentos * p)
    if p_aj >= 0.5:
        return 0.0
    return N01.inv_cdf(1 - p_aj) / math.sqrt(t)


def anios_minimos(n_intentos: int, sr_meta_anual: float) -> float:
    return (esperado_maximo(n_intentos) / sr_meta_anual) ** 2


def t_minimo(sr: float, sr_ref: float, asimetria: float = 0.0, curtosis: float = 3.0, z: float = 1.645) -> float:
    return 1 + (1 - asimetria * sr + (curtosis - 1) / 4 * sr ** 2) * (z / (sr - sr_ref)) ** 2


def pbo(matriz, bloques: int = 10) -> dict:
    """Probabilidad de sobreajuste por CSCV. `matriz`: (periodos, versiones) de retornos."""
    x = np.asarray(matriz, dtype=float)
    t, n = x.shape
    partes = np.array_split(np.arange(t), bloques)
    lambdas = []
    for elegidos in combinations(range(bloques), bloques // 2):
        dentro = np.concatenate([partes[i] for i in elegidos])
        fuera = np.concatenate([partes[i] for i in range(bloques) if i not in elegidos])
        sr_in = x[dentro].mean(0) / x[dentro].std(0, ddof=1)
        sr_out = x[fuera].mean(0) / x[fuera].std(0, ddof=1)
        mejor = int(np.argmax(sr_in))
        rango = 1 + np.sum(sr_out < sr_out[mejor])          # 1 = peor, n = mejor
        w = rango / (n + 1)
        lambdas.append(math.log(w / (1 - w)))
    lam = np.array(lambdas)
    return {"pbo": float(np.mean(lam < 0)), "particiones": len(lam)}


# ---------------------------------------------------------------------------- colas (ficha 17)

def colas(r, k_hill: int | None = None) -> dict:
    r = np.asarray(r, dtype=float)
    z = (r - r.mean()) / r.std(ddof=1)
    a = np.sort(np.abs(r - r.mean()))[::-1]
    k = k_hill or max(10, len(r) // 20)
    k = min(k, len(a) - 1)
    hill = k / np.sum(np.log(a[:k] / a[k])) if a[k] > 0 else float("nan")
    sin5 = np.sort(r)[:-5] if len(r) > 5 else r
    asim, curt = momentos(r)
    return {
        "curtosis": curt, "asimetria": asim,
        "dias_mas_3sd": int(np.sum(np.abs(z) > 3)), "esperados_normal_3sd": len(r) * math.erfc(3 / math.sqrt(2)),
        "dias_mas_5sd": int(np.sum(np.abs(z) > 5)), "esperados_normal_5sd": len(r) * math.erfc(5 / math.sqrt(2)),
        "hill_alpha": float(hill), "hill_se": float(hill / math.sqrt(k)), "hill_k": int(k),
        "total_sin_5_mejores": float(np.prod(1 + sin5) - 1), "total": float(np.prod(1 + r) - 1),
    }


# ---------------------------------------------------------------------------- VaR (ficha 18)

def var_es(r, nivel: float = 0.99) -> dict:
    perdidas = -np.asarray(r, dtype=float)
    var = float(np.quantile(perdidas, nivel))
    cola = perdidas[perdidas > var]
    return {"var": var, "es": float(cola.mean()) if len(cola) else var, "nivel": nivel}


def kupiec(cruces: int, n: int, nivel: float) -> float:
    """Valor p de la prueba de Kupiec para `cruces` de VaR en `n` periodos."""
    p = 1 - nivel
    s = cruces / n
    def ll(q):
        a = (n - cruces) * math.log(1 - q) if cruces < n else 0.0
        b = cruces * math.log(q) if cruces > 0 else 0.0
        return a + b
    lr = -2 * (ll(p) - ll(s)) if 0 < s < 1 else -2 * (ll(p) - 0.0)
    return math.erfc(math.sqrt(max(lr, 0.0) / 2))


def var_fuera_de_muestra(r, ventana: int = 500, nivel: float = 0.99) -> dict:
    """VaR histórico móvil (solo con el pasado) y su prueba de Kupiec."""
    r = np.asarray(r, dtype=float)
    cruces, n = 0, 0
    for t in range(ventana, len(r)):
        v = np.quantile(-r[t - ventana:t], nivel)
        cruces += int(-r[t] > v)
        n += 1
    return {"cruces": cruces, "dias": n, "esperados": n * (1 - nivel),
            "kupiec_p": kupiec(cruces, n, nivel) if n else float("nan")}


# ---------------------------------------------------------------------------- Kelly (ficha 15)

def kelly(r, periodos_por_anio: float = DIAS_ANIO, B: int = 2000, semilla: int = 0, grupos=None) -> dict:
    """Fracción de Kelly continua μ/σ² con intervalo por bootstrap. Solo como métrica."""
    r = np.asarray(r, dtype=float)
    f = lambda x: float(np.mean(x) / np.var(x, ddof=1)) if np.var(x) > 0 else 0.0
    boot = bootstrap_bloques(r, f, B=B, semilla=semilla, grupos=grupos)
    return {"f": f(r), "ic95": intervalo(boot)}


# ---------------------------------------------------------------------------- costos (ficha 60)

def rotacion_y_equilibrio(bruto, cambios, periodos_por_anio: float = DIAS_ANIO) -> dict:
    bruto, cambios = np.asarray(bruto, dtype=float), np.asarray(cambios, dtype=float)
    total_cambios = float(np.sum(cambios))
    return {
        "rotacion_por_periodo": float(np.mean(cambios)) if len(cambios) else 0.0,
        "rotacion_anual": float(np.mean(cambios) * periodos_por_anio) if len(cambios) else 0.0,
        "costo_equilibrio": float(np.sum(bruto) / total_cambios) if total_cambios > 0 else float("inf"),
    }


def curva_capacidad(bruto, cambios, sigma, valor_dia, modelo, capitales=(1e3, 1e4, 1e5, 1e6),
                    periodos_por_anio: float = DIAS_ANIO) -> list[dict]:
    from dataclasses import replace
    out = []
    bruto, cambios = np.asarray(bruto, float), np.asarray(cambios, float)
    for a in capitales:
        m = replace(modelo, capital=float(a))
        neto = bruto - m.por_unidad(cambios, sigma, valor_dia)
        out.append({"capital": a, "anual_compuesto": anual_compuesto(neto, periodos_por_anio),
                    "sharpe": sharpe(neto, periodos_por_anio)})
    return out


# ---------------------------------------------------------------------------- referencia y caída (F3-06)

def _alfa_beta(r, ref) -> tuple[float, float]:
    v = np.var(ref, ddof=1)
    beta = float(np.cov(r, ref, ddof=1)[0, 1] / v) if v > 0 else 0.0
    return float(np.mean(r) - beta * np.mean(ref)), beta


def operaciones(posicion, neto, periodos_por_anio: float = DIAS_ANIO, grupos=None) -> dict:
    """Descriptivos de operaciones (F4-01, pedido de Claude del 2026-12-03). Sin intervalos: describen.

    `posicion`: la mantenida en cada periodo (Resultado.posicion); `neto`: retorno neto de cada
    periodo; `grupos`: sesión de cada periodo (intradía) o None (diario: cada periodo es una sesión).
    Una operación es una racha de periodos con posición > 0. Su retorno neto encadena esos periodos y
    el siguiente, donde se cobra el costo de salida (o la liquidación final)."""
    w = np.asarray(posicion, dtype=float)
    r = np.asarray(neto, dtype=float)
    n = len(w)
    dentro = w > 0
    ini = np.flatnonzero(dentro & ~np.r_[False, dentro[:-1]]) if n else np.zeros(0, int)
    fin = np.flatnonzero(dentro & ~np.r_[dentro[1:], False]) if n else np.zeros(0, int)
    rets = np.array([float(np.prod(1 + r[a:min(b + 2, n)]) - 1) for a, b in zip(ini, fin)])
    anios = n / periodos_por_anio if n else float("nan")
    g = np.arange(n) if grupos is None else np.asarray(grupos)
    sesiones = len(np.unique(g)) if n else 0
    por_sesion = np.bincount(np.unique(g, return_inverse=True)[1][ini], minlength=sesiones) if len(ini) else np.zeros(sesiones, int)
    gan, per = rets[rets > 0], rets[rets <= 0]
    return {
        "operaciones": int(len(ini)),
        "entradas_por_anio": float(len(ini) / anios) if n else None,
        "sesiones_con_mas_de_3_entradas": float(np.mean(por_sesion > 3)) if grupos is not None and sesiones else None,
        "duracion_media_periodos": float(np.mean(fin - ini + 1)) if len(ini) else None,
        "tiempo_invertido": float(np.mean(dentro)) if n else None,
        "acierto_por_operacion": float(np.mean(rets > 0)) if len(rets) else None,
        "factor_beneficio": float(np.sum(gan) / -np.sum(per)) if len(per) and np.sum(per) < 0 else None,
        "ganancia_media": float(np.mean(gan)) if len(gan) else None,
        "perdida_media": float(np.mean(per)) if len(per) else None,
        "nota": "netos de costos; una operación es una racha con posición > 0",
    }


def referencia(ref, periodos_por_anio: float = DIAS_ANIO) -> dict:
    """Lo que rindió comprar y mantener el mismo símbolo en los mismos periodos."""
    ref = np.asarray(ref, dtype=float)
    return {"anual_compuesto": anual_compuesto(ref, periodos_por_anio), "caida_maxima": caida_maxima(ref),
            "total": float(np.prod(1 + ref) - 1)}


def frente_a_referencia(r, ref, periodos_por_anio: float = DIAS_ANIO, B: int = 2000, semilla: int = 0,
                        grupos=None) -> dict:
    """Comparación PAREADA con comprar-y-mantener: el bootstrap de bloques toma las mismas fechas en
    las dos series. Devuelve la diferencia de Sharpe con su IC 95 % y P(la estrategia es mejor).
    Además alfa y beta frente al símbolo (regresión), solo como métrica; el IC del alfa sale del
    mismo bootstrap pareado (F3-07: ya no hay t analítico, que no corregía la autocorrelación)."""
    r, ref = np.asarray(r, float), np.asarray(ref, float)
    dif, alfas = [], []
    for i in indices_bloques(len(r), B, semilla, grupos=grupos):
        x, y = r[i], ref[i]
        dif.append(sharpe(x, periodos_por_anio) - sharpe(y, periodos_por_anio))
        alfas.append(_alfa_beta(x, y)[0] * periodos_por_anio)
    dif = np.array(dif)
    alfa, beta = _alfa_beta(r, ref)
    return {"sharpe": sharpe(r, periodos_por_anio), "sharpe_referencia": sharpe(ref, periodos_por_anio),
            "diferencia": sharpe(r, periodos_por_anio) - sharpe(ref, periodos_por_anio),
            "diferencia_ic95": intervalo(dif), "p_mejor": float(np.mean(dif > 0)),
            "alfa_anual": alfa * periodos_por_anio, "alfa_ic95": intervalo(alfas), "beta": beta}


def caida_y_exposicion(r, B: int = 2000, semilla: int = 0, limites=(0.10, 0.20, 0.30), grupos=None) -> dict:
    """Caída máxima histórica, percentil 95 de la caída por remuestreo de bloques y la exposición
    máxima compatible con cada límite de caída (límite ÷ caída p95). Los límites son EJEMPLOS: el
    límite real lo pone Lestard; el motor no lo fija ni lo aplica."""
    from .retornos import caida_maxima
    caidas = -bootstrap_bloques(r, caida_maxima, B=B, semilla=semilla, grupos=grupos)
    p95 = float(np.quantile(caidas, 0.95))
    return {"historica": -caida_maxima(r), "p95_simulada": p95, "mediana_simulada": float(np.median(caidas)),
            "exposicion_max_ejemplos": {f"{x:.0%}": (min(1.0, x / p95) if p95 > 0 else 1.0) for x in limites}}
