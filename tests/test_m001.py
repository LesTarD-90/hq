"""Tests de la estrategia M001 (M001-01 paso 4). Solo barras hechas a mano o simuladas: no son intentos.

Cada escenario comprueba primero que sus barras producen la condición que quiere probar (cruce, cierre
bajo la EMA, etc.) con `indicadores`, y después mira la decisión de `posiciones`.
"""
import ast
import re
import runpy
import sys
from pathlib import Path

import numpy as np
import pytest

from motor import backtest
from motor.caja import BarrasCaja

RAIZ = Path(__file__).resolve().parent.parent
M = runpy.run_path(str(RAIZ / "estrategias" / "m001_vwap_ema9.py"), run_name="estrategia")
posiciones, indicadores, MEDIAS = M["posiciones"], M["indicadores"], M["MEDIAS_JORNADAS"]

A, B = {"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}


def hora(i: int) -> str:
    m = 9 * 60 + 30 + 5 * i
    return f"{m // 60:02d}:{m % 60:02d}"


def armar(dias):
    """dias: lista de (fecha, filas); cada fila es (i_reloj, c, v) o (i_reloj, c, v, h, l)."""
    ini, c, v, h, l = [], [], [], [], []
    for fecha, filas in dias:
        for f in filas:
            i, cc, vv = f[:3]
            hh, ll = (f[3], f[4]) if len(f) == 5 else (cc, cc)
            ini.append(f"{fecha}T{hora(i)}:00-05:00")
            c.append(cc), v.append(vv), h.append(hh), l.append(ll)
    a = lambda x: np.asarray(x, dtype=float)
    return BarrasCaja(np.asarray(ini), a(c), a(h), a(l), a(c), a(v), "SIM", "5Min")   # o = c


def plano(fecha, precio=100.0, n=78, v=1.0):
    return (fecha, [(i, precio, v) for i in range(n)])


def idx(b, fecha, i):
    return int(np.flatnonzero(b.inicio == f"{fecha}T{hora(i)}:00-05:00")[0])


def cruce(b, k):
    ema, vwap = indicadores(b)
    return ema[k] > vwap[k] and ema[k - 1] <= vwap[k - 1]


def cruces_en_sesion(b):
    """Barras k con cruce alcista y k−1 de la misma fecha (la definición de la regla 1)."""
    f = b.fecha
    return [k for k in range(1, len(b)) if f[k] == f[k - 1] and cruce(b, k)]


def subida(fecha, desde=10, n=78):
    """Plano en 100 hasta `desde`, y luego sube 0.1 por barra (el cierre queda siempre sobre la EMA)."""
    return (fecha, [(i, 100.0 if i < desde else 100.0 + 0.1 * (i - desde + 1), 1.0) for i in range(n)])


D1, D2, D3 = "2021-03-01", "2021-03-02", "2021-03-03"


def simulado(dias=12, semilla=0, fechas=None):
    """Mercado aleatorio de 5 min con sesiones completas, una media jornada y un día cortado."""
    rng = np.random.default_rng(semilla)
    fechas = fechas or [str(np.datetime64("2023-11-20") + np.timedelta64(i, "D")) for i in range(dias)]
    out, p = [], 100.0
    for f in fechas:
        n = 42 if f in MEDIAS else (73 if f.endswith("-28") else 78)
        filas = []
        for i in range(n):
            p *= np.exp(rng.normal(0, 0.002))
            hi, lo = p * (1 + abs(rng.normal(0, 0.001))), p * (1 - abs(rng.normal(0, 0.001)))
            filas.append((i, p, float(rng.integers(0, 5000)), hi, lo))
        out.append((f, filas))
    return armar(out)


# --- (a)–(c): entrada y salida -------------------------------------------------------------------

def test_a_sin_cruce_no_hay_entrada():
    b = armar([plano(D1), plano(D2, 100.0), plano(D3, 99.0)])
    assert cruces_en_sesion(b) == []                     # precondición: no hay ningún cruce
    assert not posiciones(b, A).any()


def test_b_entra_en_la_barra_del_cruce_y_no_antes():
    b = armar([plano(D1), subida(D2)])
    k = idx(b, D2, 10)
    assert cruce(b, k) and not any(cruce(b, j) for j in range(1, k))
    w = posiciones(b, A)
    assert w[k] == 1 and not w[:k].any()


def test_c_sale_con_cierre_bajo_la_ema_y_no_en_la_barra_de_entrada():
    # Barra 2 de D2: cruce con mucho volumen a 100.5, y el cierre ya está bajo la EMA.
    b = armar([plano(D1), (D2, [(0, 102.0, 1), (1, 102.0, 1), (2, 100.5, 1000)] +
                           [(i, 100.5, 1) for i in range(3, 78)])])
    k = idx(b, D2, 2)
    ema, _ = indicadores(b)
    assert cruce(b, k) and b.c[k] < ema[k]
    w = posiciones(b, A)
    assert w[k] == 1                      # precisión 1: en la barra de entrada no se evalúa la salida
    assert b.c[k + 1] < ema[k + 1] and w[k + 1] == 0     # se evalúa desde el cierre de k+1


def test_c_sigue_mientras_el_cierre_no_baja_de_la_ema():
    filas = [(i, 100.0 if i < 10 else 101.0, 1.0) for i in range(20)] + [(i, 100.0, 1.0) for i in range(20, 78)]
    b = armar([plano(D1), (D2, filas)])
    w = posiciones(b, A)
    k, s = idx(b, D2, 10), idx(b, D2, 20)
    ema, _ = indicadores(b)
    assert (b.c[k + 1:s] >= ema[k + 1:s]).all() and w[k:s].all()
    assert b.c[s] < ema[s] and w[s] == 0 and not w[s:].any()


# --- (d), (e), (j), (k), (o): sesiones -----------------------------------------------------------

def test_d_la_ultima_barra_de_cada_sesion_es_cero():
    abiertas = 0                             # sesiones con posición 1 en la penúltima barra
    for semilla in range(5):
        b = simulado(semilla=semilla)
        w = posiciones(b, A)
        f = b.fecha
        for d in np.unique(f):
            ult = np.flatnonzero(f == d)[-1]
            if d.endswith("-28"):            # cortada a las 15:30 sin estar en la lista: regla 4 no
                continue
            assert b.inicio[ult][11:16] in ("15:55", "12:55") and w[ult] == 0
            abiertas += int(w[ult - 1] == 1)
    # Caso hecho a mano: comprada hasta la barra de las 15:50; la de las 15:55 la cierra la regla 4.
    b = armar([plano(D1), subida(D2)])
    w = posiciones(b, A)
    assert w[-2] == 1 and w[-1] == 0
    assert abiertas > 0                      # la regla 4 se ejerció también en los simulados


def test_e_la_barra_0_de_una_sesion_nunca_da_cruce():
    # D1 cierra con la EMA bajo el VWAP; en D2 la barra 0 tiene EMA > VWAP (sería cruce entre días).
    b = armar([(D1, [(0, 110.0, 1000)] + [(i, 100.0, 1) for i in range(1, 78)]), plano(D2, 99.0)])
    k = idx(b, D2, 0)
    ema, vwap = indicadores(b)
    assert ema[k - 1] <= vwap[k - 1] and ema[k] > vwap[k]
    assert not posiciones(b, A).any()


def test_j_media_jornada_la_barra_de_las_1255_es_cero():
    fecha = "2023-11-24"
    assert fecha in MEDIAS
    b = armar([plano("2023-11-22"), subida(fecha, n=42)])
    w = posiciones(b, A)
    assert w[idx(b, fecha, 40)] == 1 and b.inicio[-1][11:16] == "12:55" and w[-1] == 0


def test_j_una_sesion_normal_no_cierra_a_las_1255():
    b = armar([plano(D1), subida(D2)])
    w = posiciones(b, A)
    assert w[idx(b, D2, 41)] == 1 and w[idx(b, D2, 42)] == 1 and w[-1] == 0


def test_k_y_o_sesion_cortada_sin_estar_en_la_lista_sigue_hasta_el_dia_siguiente():
    # Como el 2019-08-12: los datos terminan a las 15:30 (barra 72) sin ser media jornada.
    corta = (D2, subida(D2)[1][:73])
    assert D2 not in MEDIAS and corta[1][-1][0] == 72
    # (o) al día siguiente sigue subiendo: la cierra la regla 4 a las 15:55.
    sube = (D3, [(i, 100.0 + 0.1 * 63 + 0.1 * (i + 1), 1.0) for i in range(78)])
    b = armar([plano(D1), corta, sube])
    w = posiciones(b, A)
    ult = idx(b, D2, 72)
    assert w[ult] == 1                                   # (k) la regla 4 no se activa
    assert w[ult + 1:-1].all() and w[-1] == 0            # (o) regla 4 en la sesión siguiente
    # (o) al día siguiente abre más abajo: la cierra la regla 3 en la primera barra.
    baja = (D3, [(i, 100.0, 1.0) for i in range(78)])
    b = armar([plano(D1), corta, baja])
    w = posiciones(b, A)
    ema, _ = indicadores(b)
    assert w[ult] == 1 and b.c[ult + 1] < ema[ult + 1] and w[ult + 1] == 0


def test_k_el_hueco_del_2019_08_12_no_es_media_jornada():
    assert "2019-08-12" not in MEDIAS


# --- (f), (n): barras_sin_entrar por reloj -------------------------------------------------------

def test_f_sin_entrar_6_bloquea_las_barras_0_a_5_y_el_cruce_se_pierde():
    filas = [(i, 100.0, 10.0) for i in range(3)] + [(i, 101.0, 1.0) for i in range(3, 78)]
    b = armar([plano(D1), (D2, filas)])
    k = idx(b, D2, 3)
    assert cruce(b, k) and not any(cruce(b, j) for j in range(k + 1, len(b)))
    assert posiciones(b, A)[k] == 1
    assert not posiciones(b, B).any()                    # no se entra tarde


def test_f_con_sin_entrar_6_nunca_entra_antes_de_las_1000():
    for semilla in range(5):
        b = simulado(semilla=semilla)
        w = posiciones(b, B)
        entradas = np.flatnonzero(np.diff(np.r_[0.0, w]) > 0)
        assert len(entradas) and all(b.inicio[k][11:16] >= "10:00" for k in entradas)
        wa = posiciones(b, A)
        assert any(b.inicio[k][11:16] < "10:00" for k in np.flatnonzero(np.diff(np.r_[0.0, wa]) > 0))


def test_n_sesion_sin_las_primeras_barras_bloquea_por_reloj():
    # Faltan 9:35-9:45. La barra de las 10:00 es la 4.ª con datos pero la 6 por reloj.
    filas = [(0, 100.0, 10), (4, 100.0, 10), (5, 100.0, 10), (6, 101.0, 1)] + \
            [(i, 101.0, 1) for i in range(7, 78)]
    b = armar([plano(D1), (D2, filas)])
    k = idx(b, D2, 6)
    assert k - idx(b, D2, 0) == 3 and cruce(b, k)
    assert posiciones(b, B)[k] == 1
    # Y un cruce en la barra 5 por reloj (3.ª con datos) queda bloqueado.
    filas = [(0, 100.0, 10), (4, 100.0, 10), (5, 101.0, 1)] + [(i, 101.0, 1) for i in range(6, 78)]
    b = armar([plano(D1), (D2, filas)])
    assert cruce(b, idx(b, D2, 5)) and posiciones(b, A).any() and not posiciones(b, B).any()


# --- (g), (h): indicadores -----------------------------------------------------------------------

def test_g_vwap_se_reinicia_cada_sesion_y_la_ema_no():
    b = simulado(dias=4, semilla=3)
    ema, vwap = indicadores(b)
    c, tp = b.c, (b.h + b.l + b.c) / 3
    e = np.empty(len(c))
    e[0] = c[0]
    for k in range(1, len(c)):
        e[k] = 0.2 * c[k] + 0.8 * e[k - 1]
    np.testing.assert_allclose(ema, e, rtol=0, atol=1e-12)
    for d in np.unique(b.fecha):
        s = np.flatnonzero(b.fecha == d)
        cv = np.cumsum(b.v[s])
        esperado = np.where(cv > 0, np.cumsum(tp[s] * b.v[s]) / np.where(cv > 0, cv, 1), np.nan)
        np.testing.assert_allclose(vwap[s], esperado, rtol=1e-12, equal_nan=True)
        if b.v[s[0]] > 0:
            assert vwap[s[0]] == pytest.approx(tp[s[0]])     # empieza de cero en cada sesión


def test_h_volumen_acumulado_cero_no_da_senal():
    # Barras 0 y 1 sin volumen; en la 2 el VWAP (99, por el mínimo de 95) queda bajo la EMA.
    filas = [(0, 100.0, 0), (1, 100.0, 0), (2, 101.0, 1, 101.0, 95.0)] + [(i, 101.0, 1) for i in range(3, 78)]
    b = armar([plano(D1), (D2, filas)])
    ema, vwap = indicadores(b)
    k = idx(b, D2, 2)
    assert np.isnan(vwap[k - 1]) and ema[k] > vwap[k]
    assert not posiciones(b, A).any()
    # Una sesión entera sin volumen tampoco da señal.
    b = armar([plano(D1), (D2, [(i, 100.0 + 0.1 * i, 0) for i in range(78)])])
    assert np.isnan(indicadores(b)[1][idx(b, D2, 0):]).all() and not posiciones(b, A).any()


# --- (m): salida y cruce en la misma barra -------------------------------------------------------

def test_m_salida_y_cruce_en_la_misma_barra_dan_cero():
    filas = [(i, 100.0, 1) for i in range(10)] + [(10, 101.0, 1), (11, 101.0, 1), (12, 103.0, 1000),
                                                    (13, 100.5, 100000)] + [(i, 100.5, 1) for i in range(14, 78)]
    b = armar([plano(D1), (D2, filas)])
    ema, vwap = indicadores(b)
    k = idx(b, D2, 13)
    w = posiciones(b, A)
    assert w[k - 1] == 1 and cruce(b, k) and b.c[k] < ema[k]
    assert w[k] == 0 and not w[k:].any()


# --- (i), (l): no mira el futuro ------------------------------------------------------------------

@pytest.mark.parametrize("params", [A, B])
def test_i_pasa_la_prueba_de_truncamiento(params):
    b = simulado(semilla=7)
    assert backtest.prueba_truncamiento(posiciones, b, params) == []


@pytest.mark.parametrize("params", [A, B])
def test_l_cada_decision_solo_usa_barras_hasta_k(params):
    # Exhaustiva: con las barras 0..t−1 (sin t y sin conocer el largo total) TODAS las decisiones
    # 0..t−1 son las mismas que con la serie completa (el prefijo entero, no solo la última).
    b = simulado(dias=6, semilla=11)
    completa = posiciones(b, params)
    assert completa.any()
    for t in range(1, len(b) + 1):
        assert np.array_equal(posiciones(b.hasta(t), params), completa[:t])


# --- lista fija de medias jornadas ---------------------------------------------------------------

def test_medias_jornadas_coinciden_con_la_hipotesis():
    texto = (RAIZ / "hipotesis" / "M001-hipotesis.md").read_text(encoding="utf-8")
    seccion = texto.split("## Medias jornadas programadas")[1].split("\n## ")[0]
    tabla = "\n".join(x for x in seccion.splitlines() if x.startswith("|"))
    fechas = set(re.findall(r"\d{4}-\d{2}-\d{2}", tabla))
    assert len(MEDIAS) == 16 and fechas == set(MEDIAS)


def _modulos(src: str) -> set[str]:
    """Módulos de primer nivel que importa el código, incluidos todos los de `import a, b`."""
    mods = set()
    for nodo in ast.walk(ast.parse(src)):
        if isinstance(nodo, ast.Import):
            mods |= {a.name.split(".")[0] for a in nodo.names}
        elif isinstance(nodo, ast.ImportFrom):
            mods.add("." if nodo.level else nodo.module.split(".")[0])
    return mods


def test_solo_numpy_y_biblioteca_estandar():
    permitidos = {"numpy"} | set(sys.stdlib_module_names)
    assert _modulos("import os, pandas\nfrom math import sqrt") == {"os", "pandas", "math"}
    assert not _modulos("import os, pandas") <= permitidos      # el test sí ve el segundo módulo
    src = (RAIZ / "estrategias" / "m001_vwap_ema9.py").read_text(encoding="utf-8")
    assert _modulos(src) <= permitidos


# --- reglas 2, 5 y 6, y precisión 4 (F3-07) -------------------------------------------------------

def test_regla_2_cruce_en_la_ultima_barra_estando_fuera_no_entra():
    b = armar([plano(D1), (D2, [(i, 100.0, 1.0) for i in range(77)] + [(77, 101.0, 1.0)])])
    k = len(b) - 1
    assert b.inicio[k][11:16] == "15:55" and cruces_en_sesion(b) == [k]
    assert not posiciones(b, A).any()


def test_regla_5_reentrada_solo_con_un_cruce_nuevo_tras_salir_por_la_regla_3():
    filas = ([(i, 100.0, 1.0) for i in range(10)] + [(10, 101.0, 1.0), (11, 99.0, 1.0)] +
             [(i, 99.0, 1.0) for i in range(12, 40)] + [(40, 102.0, 1.0)] + [(i, 102.0, 1.0) for i in range(41, 78)])
    b = armar([plano(D1), (D2, filas)])
    e1, s, e2 = idx(b, D2, 10), idx(b, D2, 11), idx(b, D2, 40)
    ema, _ = indicadores(b)
    assert cruces_en_sesion(b) == [e1, e2] and b.c[s] < ema[s]
    w = posiciones(b, A)
    assert w[e1] == 1 and w[s] == 0                       # entra y sale por la regla 3
    assert not w[s:e2].any() and w[e2] == 1               # fuera hasta el cruce nuevo, y vuelve a entrar


def test_regla_6_cruce_bajista_estando_fuera_no_abre_nada():
    b = armar([plano(D1), (D2, [(i, 100.0, 1.0) for i in range(10)] + [(i, 99.0, 1.0) for i in range(10, 78)])])
    ema, vwap = indicadores(b)
    k = idx(b, D2, 10)
    assert ema[k] < vwap[k] and ema[k - 1] >= vwap[k - 1]   # precondición: cruce bajista en k
    w = posiciones(b, A)
    assert not w.any() and (w >= 0).all()                   # ni cortos ni nada


def test_precision_4_sin_la_barra_de_las_930_la_primera_disponible_no_da_cruce():
    # D1 cierra con la EMA bajo el VWAP; D2 empieza a las 9:40 con la EMA sobre el VWAP.
    b = armar([(D1, [(0, 110.0, 1000)] + [(i, 100.0, 1) for i in range(1, 78)]),
               (D2, [(i, 99.0, 1) for i in range(2, 78)])])
    k = idx(b, D2, 2)
    ema, vwap = indicadores(b)
    assert k == 78 and ema[k - 1] <= vwap[k - 1] and ema[k] > vwap[k]
    assert cruces_en_sesion(b) == []
    assert not posiciones(b, A).any()
