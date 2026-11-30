"""Pruebas de "hecho" (F3-01 paso 7): el motor reproduce los números del curso.

Los valores esperados se leen de las salidas guardadas por `python -m biblioteca verificar`
(datos/biblioteca/verificar/, fuera de git). Si no están, estos tests se saltan. Los datos
simulados se generan con la misma semilla y la misma distribución que el ejemplo del curso; el
cálculo es del motor.
"""

import json
import math
import re
from pathlib import Path

import numpy as np
import pytest

from motor import backtest, costos, metricas, retornos, simulacion
from motor.costos import ModeloCostos

RAIZ = Path(__file__).resolve().parent.parent
VERIF = RAIZ / "datos" / "biblioteca" / "verificar" / "ultima.json"


def _salida(archivo: str) -> str:
    if not VERIF.exists():
        pytest.skip("no hay salidas de verificar en esta máquina")
    corrida = json.loads(VERIF.read_text())["corrida"]
    p = VERIF.parent / corrida / archivo.replace(".py", ".py.out")
    if not p.exists():
        pytest.skip(f"falta {p}")
    return p.read_text()


def _num(patron: str, texto: str) -> float:
    m = re.search(patron, texto)
    assert m, f"no encontré {patron!r}"
    return float(m.group(1).replace(",", ""))


def test_modulo_01_retornos():
    s = _salida("modulo-01/example.py")
    p = np.array([100.0, 50.0, 100.0])
    assert retornos.log(p).sum() == pytest.approx(_num(r"log returns:.*sum ([+-][\d.]+)", s), abs=1e-4)
    assert retornos.encadenar(retornos.simples(p)) == pytest.approx(0.0)
    assert retornos.subida_para_recuperar(-0.10) == pytest.approx(_num(r"-10% needs a rise of \+([\d.]+)%", s) / 100, abs=1e-4)
    assert retornos.subida_para_recuperar(-0.25) == pytest.approx(_num(r"-25% needs a rise of \+([\d.]+)%", s) / 100, abs=1e-4)
    assert retornos.anual_compuesto((1.01) ** 12 - 1, 12, 12) == pytest.approx(0.01 * 0 + (1.01 ** 12 - 1))
    assert (1.01 ** 12 - 1) == pytest.approx(_num(r"1 % a month, compounded:\s+\+([\d.]+)%", s) / 100, abs=1e-4)
    assert retornos.anual_compuesto(0.5, 3, 1) == pytest.approx(_num(r"\+50 % in 3 years, per year:\s+\+([\d.]+)%", s) / 100, abs=1e-4)


def test_modulo_20_t_y_p():
    s = _salida("modulo-20/example.py")
    rng = np.random.default_rng(22)
    r = rng.normal(0.01 / math.sqrt(252), 0.01, 5 * 252)
    t = metricas.t_stat(r)
    assert t == pytest.approx(_num(r"t ([\d.]+), two-sided", s), abs=5e-4)
    assert round(t, 2) == 1.50
    assert metricas.p_dos_lados(t) == pytest.approx(_num(r"p value ([\d.]+)%", s) / 100, abs=5e-5)
    assert metricas.sharpe(r, 252) * math.sqrt(5) == pytest.approx(t, rel=1e-3)
    assert metricas.potencia(1.0, 5) == pytest.approx(_num(r"Sharpe 1.0: expected t [\d.]+, power ([\d.]+)%", s) / 100, abs=5e-5)
    assert metricas.anios_para_potencia(1.0) == pytest.approx(_num(r"Sharpe 1.0: .*years for 80 % power ([\d.]+)", s), abs=0.05)


def test_modulo_20_holm_y_bh():
    p = np.array([0.001, 0.0052, 0.012, 0.019, 0.031, 0.045, 0.09, 0.2, 0.45, 0.8])
    assert metricas.bonferroni(p, 0.05).sum() == 1
    assert metricas.holm(p, 0.05).sum() == 2           # 0.001 <= 0.005, 0.0052 <= 0.0056, 0.012 > 0.00625
    assert metricas.benjamini_hochberg(p, 0.05).sum() == 4


def test_modulo_58_dsr_y_vara():
    s = _salida("modulo-58/dsr_basic.py")
    rng = np.random.default_rng(58)
    edge = np.zeros(1000)
    edge[:10] = 0.5 / math.sqrt(252) * 0.01
    r = rng.standard_t(5, (2520, 1000)) * math.sqrt(3 / 5) * 0.01 + edge
    sr = np.array([metricas.sharpe(r[:, j]) for j in range(1000)])
    mejor = int(np.argmax(sr))
    asim, curt = metricas.momentos(r[:, mejor])
    d = metricas.dsr(sr[mejor], float(np.std(sr, ddof=1)), 1000, 2520, asim, curt)
    assert d["m_n"] == pytest.approx(_num(r"expected best of N:\s+([\d.]+)", s), abs=1e-4)
    assert d["dsr"] == pytest.approx(_num(r"deflated Sharpe ratio: ([\d.]+)", s), abs=1e-4)
    assert round(d["dsr"], 4) == 0.4495
    vara_anual = d["vara"] * math.sqrt(252)
    e = _salida("modulo-58/example.py")
    assert vara_anual == pytest.approx(_num(r"bar for 1,000 tries: .* = ([\d.]+) a year", e), abs=1e-3)
    assert round(vara_anual, 3) == 1.024


def test_modulo_24_honesta_y_mira_el_futuro():
    s = _salida("modulo-24/example.py")
    rng = np.random.default_rng(20)
    ret = rng.normal(0, 0.01, 2520)
    precio = np.cumprod(1 + ret)
    sube = np.zeros(len(precio))
    sube[20:] = precio[20:] > precio[:-20]          # decidida al cierre k con datos hasta k
    sin_costo = ModeloCostos(medio_spread=0.0)
    honesta = backtest.correr(precio, sube, sin_costo)
    assert retornos.encadenar(honesta.neto) == pytest.approx(_num(r"honest\s+total\s+([+-][\d.]+)%", s) / 100, abs=5e-5)
    trampa = np.r_[sube[1:], 0.0]                   # la decisión del cierre k+1 puesta en k
    trampa[:20] = 0.0                               # el curso opera desde el día 21
    mira = backtest.correr(precio, trampa, sin_costo)
    assert retornos.encadenar(mira.neto) == pytest.approx(_num(r"look-ahead\s+total\s+([+-][\d.]+)%", s) / 100, abs=5e-5)
    # La teoría del módulo: acierto 1/2 + asin(1/sqrt(20))/pi.
    assert 0.5 + math.asin(1 / math.sqrt(20)) / math.pi == pytest.approx(_num(r"right on ([\d.]+)% of its days\n", s.split("theory:")[1] + "\n") / 100, abs=5e-5)


def test_modulo_60_costo_22_pb():
    s = _salida("modulo-60/impact_basic.py")
    c = costos.costo_orden(precio=50.0, medio_tick=0.01, sigma=0.02, acciones=20_000, volumen=2_000_000)
    assert c["total"] * 1e4 == pytest.approx(_num(r"square root rule: ([\d.]+) bp", s), abs=1e-6)
    assert round(c["total"] * 1e4) == 22
    m = ModeloCostos(medio_spread=0.0002, y_impacto=1.0, capital=1_000_000)
    assert float(m.por_unidad(1.0, sigma=0.02, valor_dia=100_000_000)) == pytest.approx(0.0022)


def test_modulo_16_lognormal_exacto():
    s = _salida("modulo-16/example.py")
    e = simulacion.lognormal_exacto(10_000, 0.08, 0.20, 30)
    assert e["percentiles"][50] == pytest.approx(_num(r"Exact answers.*\n\s+median \$([\d,]+)", s), abs=1)
    assert e["percentiles"][10] == pytest.approx(_num(r"Exact answers.*\n.*10th \$([\d,]+)", s), abs=1)
    assert e["percentiles"][90] == pytest.approx(_num(r"Exact answers.*\n.*90th \$([\d,]+)", s), abs=1)
    assert e["media"] == pytest.approx(_num(r"chance of a loss [\d.]+%\s+average \$([\d,]+)\s+below", s), abs=1)
    sim = simulacion.lognormal_simulado(10_000, 0.08, 0.20, 30, 10_000, 17)
    # El simulador del motor cae dentro de 3 errores estándar del valor exacto.
    assert abs(sim["media"] - e["media"]) < 3 * sim["se_media"]
    assert abs(sim["p_perdida"] - e["p_perdida"]) < 3 * math.sqrt(e["p_perdida"] * (1 - e["p_perdida"]) / 10_000)
