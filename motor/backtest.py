"""Núcleo del backtest (fichas 24 y 60): desfase propio, límites de posición, costos,
prueba de truncamiento y walk-forward.

Contrato de una estrategia: `posiciones(barras, params) -> array` de largo len(barras), donde el
valor k es la posición objetivo **decidida al cierre de la barra k** (puede usar datos hasta k).
El motor la aplica en la barra k+1: R_{k+1} = w_k · r_{k+1} − costo(w_k − w_{k−1}). La estrategia
no puede saltarse ese desfase, y la prueba de truncamiento rechaza la que mira el futuro.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .costos import ModeloCostos


class MiraElFuturo(ValueError):
    pass


@dataclass
class Resultado:
    bruto: np.ndarray          # w_{k-1}·r_k por barra (barras 1..n-1)
    costos: np.ndarray         # costo por barra
    neto: np.ndarray           # bruto − costos
    posicion: np.ndarray       # posición mantenida en cada barra 1..n-1 (ya desfasada)
    cambios: np.ndarray        # |Δw| en cada barra
    notas: list = field(default_factory=list)

    @property
    def rotacion(self) -> float:
        """Unidades de capital operadas por barra."""
        return float(np.mean(self.cambios)) if len(self.cambios) else 0.0


def recortar(w, minimo: float, maximo: float) -> np.ndarray:
    w = np.nan_to_num(np.asarray(w, dtype=float), nan=0.0, posinf=maximo, neginf=minimo)
    return np.clip(w, minimo, maximo)


def correr(precios, decisiones, modelo: ModeloCostos, *, minimo: float = 0.0, maximo: float = 1.0,
           sigma=None, valor_dia=None, posicion_inicial: float = 0.0) -> Resultado:
    """Backtest de una serie de cierres con las decisiones de la estrategia (ver contrato)."""
    p = np.asarray(precios, dtype=float)
    d = np.asarray(decisiones, dtype=float)
    if len(d) != len(p):
        raise ValueError(f"la estrategia devolvió {len(d)} posiciones para {len(p)} barras")
    notas = []
    fuera = np.sum((d < minimo) | (d > maximo))
    if fuera:
        notas.append(f"{int(fuera)} posiciones fuera de [{minimo}, {maximo}] recortadas")
    w = recortar(d, minimo, maximo)
    r = p[1:] / p[:-1] - 1
    mantenida = w[:-1]                                  # desfase de un periodo
    previa = np.r_[posicion_inicial, mantenida[:-1]]
    cambio = mantenida - previa
    s = 0.0 if sigma is None else np.asarray(sigma, dtype=float)[:-1]
    vd = np.inf if valor_dia is None else np.asarray(valor_dia, dtype=float)[:-1]
    costo = modelo.por_unidad(cambio, s, vd)
    bruto = mantenida * r
    return Resultado(bruto, costo, bruto - costo, mantenida, np.abs(cambio), notas)


def prueba_truncamiento(estrategia, barras, params: dict, cortes=None, n_cortes: int = 25,
                        semilla: int = 0) -> list[int]:
    """Cortes en los que la decisión cambia al borrar el futuro (vacío = pasa). Ficha 24.

    Para cada corte t, las decisiones calculadas con las primeras t barras deben ser idénticas a
    las primeras t decisiones calculadas con toda la serie.
    """
    n = len(barras)
    completa = np.asarray(estrategia(barras, params), dtype=float)
    if cortes is None:
        rng = np.random.default_rng(semilla)
        minimo = max(2, n // 10)
        cortes = sorted(set(rng.integers(minimo, n, size=n_cortes).tolist()) | {n - 1})
    fallos = []
    for t in cortes:
        parcial = np.asarray(estrategia(barras.hasta(t), params), dtype=float)
        if len(parcial) != t or not np.array_equal(parcial, completa[:t], equal_nan=True):
            fallos.append(int(t))
    return fallos


def ventanas(n: int, eleccion: int, operacion: int) -> list[tuple[int, int, int]]:
    """Walk-forward: (inicio de elección, inicio de operación, fin de operación) en índices."""
    out, b = [], eleccion
    while b < n:
        out.append((b - eleccion, b, min(n, b + operacion)))
        b += operacion
    return out


def walk_forward(precios, decisiones_por_param: dict, modelo: ModeloCostos, eleccion: int,
                 operacion: int, criterio, **kw) -> dict:
    """Elige en cada bloque el parámetro con mejor `criterio(neto)` en la ventana de elección y lo
    opera en la siguiente. `decisiones_por_param`: {clave: decisiones con toda la serie}; como las
    decisiones ya pasaron la prueba de truncamiento, usar la serie completa no mira el futuro.

    Devuelve los retornos netos fuera de muestra encadenados y las elecciones de cada bloque.
    """
    p = np.asarray(precios, dtype=float)
    res = {k: correr(p, d, modelo, **kw) for k, d in decisiones_por_param.items()}
    n = len(p) - 1                                      # retornos 1..n
    neto = np.full(n, np.nan)
    elecciones = []
    pos_previa = 0.0
    for a, b, c in ventanas(n, eleccion, operacion):
        mejor = max(res, key=lambda k: criterio(res[k].bruto[a:b] - res[k].costos[a:b]))
        r = res[mejor]
        neto[b:c] = r.neto[b:c]
        # Cambiar de parámetro al empezar el bloque también es un cambio de posición: el costo de
        # la primera barra se recalcula con el cambio real desde la posición anterior.
        if b > 0:
            real = r.posicion[b] - pos_previa
            neto[b] = r.bruto[b] - float(modelo.por_unidad(real))
        pos_previa = r.posicion[c - 1]
        elecciones.append({"desde": int(b), "hasta": int(c), "param": mejor})
    validos = ~np.isnan(neto)
    return {"neto": neto[validos], "elecciones": elecciones, "primera_barra": int(np.argmax(validos)) + 1,
            "en_muestra": {k: v.neto for k, v in res.items()}}
