"""Tests del motor (F3-01 pasos 2 a 5 y 7): núcleo, registro, datos y mercados simulados."""

import json
import math
import sqlite3
from pathlib import Path

import numpy as np
import pytest

from motor import backtest, caja, corrida, datos, metricas, registro, retornos, simulacion
from motor.costos import ModeloCostos

RAIZ = Path(__file__).resolve().parent.parent
BASE = RAIZ / "datos" / "mercado" / "lab_velas.db"
ESTR = RAIZ / "motor" / "estrategias"
hay_base = pytest.mark.skipif(not BASE.exists(), reason="lab_velas.db no está en esta máquina")


class B:
    """Barras simuladas con el contrato de motor.datos.Barras."""

    def __init__(self, c, simbolo="SIM", marco="1Day"):
        self.c = np.asarray(c, dtype=float)
        self.o = self.h = self.l = self.c
        self.v = np.full(len(self.c), 1e6)
        self.inicio = np.array([f"{2000 + i // 252:04d}-01-01T00:{i % 60:02d}" for i in range(len(self.c))])
        self.simbolo, self.marco, self.ajustado, self.notas = simbolo, marco, False, ()

    def __len__(self):
        return len(self.c)

    @property
    def fecha(self):
        return np.array([s[:10] for s in self.inicio])

    def hasta(self, n):
        b = B(self.c[:n], self.simbolo, self.marco)
        b.inicio = self.inicio[:n]
        return b

    def a_npz(self):
        return {"inicio": self.inicio.astype("U25"), "o": self.o, "h": self.h, "l": self.l, "c": self.c, "v": self.v}


# ------------------------------------------------------------------------ núcleo

def test_backtest_basico_del_modulo_24():
    # Días con +1 %, +2 %, +3 %; posiciones mantenidas 1, 1, 0; costo 0.1 % por cambio.
    p = np.array([100, 101, 103.02, 106.1106])
    d = np.array([1, 1, 0, 0])                       # decidida al cierre: se mantiene la barra siguiente
    r = backtest.correr(p, d, ModeloCostos(medio_spread=0.001))
    assert np.allclose(r.neto, [0.01 - 0.001, 0.02, -0.001])
    assert retornos.encadenar(r.neto) == pytest.approx(1.009 * 1.02 * 0.999 - 1)


def test_posiciones_se_recortan_a_0_1():
    p = np.array([100, 110, 121.0])
    r = backtest.correr(p, [2.0, -1.0, 0.5], ModeloCostos(medio_spread=0.0))
    assert np.allclose(r.posicion, [1.0, 0.0]) and r.notas


def test_volatilidad_1pct_diario():
    r = np.array([0.01, -0.01] * 500)
    assert retornos.volatilidad(r, es_log=True) == pytest.approx(0.01 * math.sqrt(252) * math.sqrt(1000 / 999), rel=1e-6)
    assert round(0.01 * math.sqrt(252), 4) == 0.1587


def test_prueba_de_truncamiento():
    precios = simulacion.mercado_sin_ventaja(1500, semilla=3)
    b = B(precios)
    ns_ok = {}
    exec((ESTR / "plantilla.py").read_text(), ns_ok)
    ns_mal = {}
    exec((ESTR / "mira_el_futuro.py").read_text(), ns_mal)
    assert backtest.prueba_truncamiento(ns_ok["posiciones"], b, {"dias": 20}) == []
    assert backtest.prueba_truncamiento(ns_mal["posiciones"], b, {"dias": 20}) != []


def test_ventanas_walk_forward():
    v = backtest.ventanas(1000, 504, 126)
    assert v[0] == (0, 504, 630) and v[-1][2] == 1000
    assert all(b2 == c1 for (_, _, c1), (_, b2, _) in zip(v, v[1:]))


# ------------------------------------------------------------------------ mercados sin ventaja

def _reglas(precios, mirar=range(2, 251, 4)):
    out = {}
    for k in mirar:
        d = np.zeros(len(precios))
        d[k:] = precios[k:] > precios[:-k]
        out[k] = d
    return out


def test_sin_ventaja_walk_forward_cerca_de_cero():
    srs = []
    m = ModeloCostos(medio_spread=0.0)
    for semilla in range(20):
        p = simulacion.mercado_sin_ventaja(2520, semilla=100 + semilla)
        w = backtest.walk_forward(p, _reglas(p), m, 504, 126, criterio=lambda r: metricas.sharpe(r))
        srs.append(metricas.sharpe(w["neto"], 252))
    # 20 mercados de 8 años fuera de muestra: el promedio debe estar cerca de 0 (error ~ 0.35/sqrt(20)).
    assert abs(np.mean(srs)) < 0.25


def test_mejor_de_m_como_dice_la_ficha_24():
    m_reglas, anios = 63, 5
    mejores_in, mismos_out = [], []
    sin_costo = ModeloCostos(medio_spread=0.0)
    for semilla in range(30):
        p = simulacion.mercado_sin_ventaja(2 * 252 * anios + 1, semilla=500 + semilla)
        mitad = 252 * anios
        res = {k: backtest.correr(p, d, sin_costo).neto for k, d in _reglas(p).items()}
        sr_in = {k: metricas.sharpe(r[:mitad], 252) for k, r in res.items()}
        mejor = max(sr_in, key=sr_in.get)
        mejores_in.append(sr_in[mejor])
        mismos_out.append(metricas.sharpe(res[mejor][mitad:], 252))
    teoria = metricas.N01.inv_cdf(0.5 ** (1 / m_reglas)) / math.sqrt(anios)
    # Las reglas están correlacionadas: la mejor queda por debajo de la teoría para reglas
    # independientes, pero bien arriba de 0. Fuera de muestra se desinfla hasta cerca de 0.
    assert 0.25 < np.median(mejores_in) <= teoria + 0.1
    assert abs(np.mean(mismos_out)) < 0.25


# ------------------------------------------------------------------------ corrida y registro

@pytest.fixture
def con(tmp_path):
    return registro.abrir(tmp_path / "registro.db")


def test_hipotesis_sellada_no_cambia(con):
    h = registro.sellar(con, "prueba", "texto", "test")
    assert registro.sellar(con, "prueba", "texto", "test") == h
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE hipotesis SET texto='otro' WHERE id=?", (h,))
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("DELETE FROM hipotesis WHERE id=?", (h,))


def _comunes():
    return dict(parametros={}, datos={}, conjunto="c", tramo="simulado", commit_git="x", python="3", requisitos_sha256="y")


def test_corrida_requiere_hipotesis_y_se_cierra_una_vez(con):
    with pytest.raises(sqlite3.IntegrityError):
        registro.empezar(con, "H9999", **_comunes())
    h = registro.sellar(con, "prueba", "t", "test")
    cid = registro.empezar(con, h, **_comunes())
    assert registro.intentos(con, "c") == 0
    registro.cerrar(con, cid, "ok", {"a": 1}, 0.1)
    assert registro.intentos(con, "c") == 1
    with pytest.raises(sqlite3.IntegrityError):
        registro.cerrar(con, cid, "error", {}, 0.1)
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("DELETE FROM corridas")


def test_apertura_un_solo_uso(con):
    h = registro.sellar(con, "prueba", "t", "test")
    with pytest.raises(PermissionError):
        registro.empezar(con, h, **dict(_comunes(), tramo="reservado"))
    a = registro.abrir_reservado(con, h, "lestard", "hipótesis elegida")
    assert registro.apertura_valida(con, a)
    registro.empezar(con, h, apertura_id=a, **dict(_comunes(), tramo="reservado"))
    assert not registro.apertura_valida(con, a)
    with pytest.raises(PermissionError):
        registro.empezar(con, h, apertura_id=a, **dict(_comunes(), tramo="reservado"))
    with pytest.raises(sqlite3.IntegrityError):
        registro.abrir_reservado(con, h, "lestard", "otra vez")


def test_corrida_rechaza_la_que_mira_el_futuro(con):
    b = B(simulacion.mercado_sin_ventaja(1500, semilla=9))
    h = registro.sellar(con, "prueba", "regla 20 días con error", "test")
    r = corrida.ejecutar(h, ESTR / "mira_el_futuro.py", b, [{"dias": 20}], tramo="simulado", con=con,
                         ejecutor=corrida.ejecutor_local)
    assert r["corridas"][0]["estado"] == "rechazada"
    assert "mira el futuro" in r["corridas"][0]["motivo"]
    r = corrida.ejecutar(h, ESTR / "plantilla.py", b, [{"dias": 20}, {"dias": 50}], tramo="simulado",
                         con=con, ejecutor=corrida.ejecutor_local)
    assert [c["estado"] for c in r["corridas"]] == ["ok", "ok"]
    assert all(c["veredicto"]["estado_que_daria"] in ("pasa", "más datos", "no pasa") for c in r["corridas"])
    assert r["corridas"][0]["veredicto"]["aplicado"] is True
    assert "walk_forward" in r
    assert registro.intentos(con, "simulado:SIM/1Day") == 3


def test_datos_reales_solo_en_el_sandbox(con):
    b = B(simulacion.mercado_sin_ventaja(300, semilla=1))
    h = registro.sellar(con, "prueba", "t", "test")
    with pytest.raises(PermissionError):
        corrida.ejecutar(h, ESTR / "plantilla.py", b, [{}], tramo="trabajo", con=con, ejecutor=corrida.ejecutor_local)


def test_ids_de_la_cola_en_orden_de_envio():
    import re
    from motor import cola
    ids = [cola.nuevo_id() for _ in range(200)]
    assert all(re.match(r"^\d{14}-[0-9a-f]{8}$", i) for i in ids)
    assert ids == sorted(ids)


def test_listo_antes_de_aparecer_en_la_cola(tmp_path):
    from motor import cola
    i = cola.enviar({"parametros": [{}]}, "x", {"c": np.zeros(3)}, cola=tmp_path)
    assert (tmp_path / i / "listo").exists() and not list(tmp_path.glob(".*"))


def test_trabajo_de_la_caja_solo_datos():
    ok = {"id": "x", "parametros": [{"dias": 20}], "cortes": [10], "limite_segundos": 5}
    caja.validar_trabajo(ok)
    for malo in (dict(ok, comando="rm -rf /"), dict(ok, parametros=[{"f": [1, 2]}]), dict(ok, limite_segundos=99999),
                 dict(ok, parametros=[]), dict(ok, cortes=["a"])):
        with pytest.raises(ValueError):
            caja.validar_trabajo(malo)


# ------------------------------------------------------------------------ métricas

def test_metricas_basicas():
    rng = np.random.default_rng(1)
    r = rng.normal(0.0005, 0.01, 2520)
    s = metricas.resumen(r, B=200)
    lo, hi = s["sharpe"]["ic95"]
    assert lo < s["sharpe"]["valor"] < hi
    assert s["caida_maxima"]["valor"] < 0
    c = metricas.colas(rng.standard_t(3, 5000) * 0.01)
    assert c["curtosis"] > 4 and c["dias_mas_3sd"] > c["esperados_normal_3sd"]
    v = metricas.var_fuera_de_muestra(rng.normal(0, 0.01, 3000), 500, 0.99)
    assert v["kupiec_p"] > 0.01
    assert metricas.kupiec(25, 1000, 0.99) < 0.001
    assert metricas.esperado_maximo(1000) == pytest.approx(3.2551, abs=1e-4)
    x = rng.normal(0, 0.01, (1000, 20))
    assert 0.2 < metricas.pbo(x, 8)["pbo"] < 0.8      # sin ventaja: cerca de 1/2


# ------------------------------------------------------------------------ datos reales

@hay_base
def test_tramo_reservado_no_se_carga():
    b = datos.cargar("SPY", "1Day")
    assert b.inicio[-1][:10] < "2024-11-28"
    with pytest.raises(datos.TramoReservado):
        datos.cargar("SPY", "1Day", desde="2025-01-02")
    assert datos.cargar("SPY", "5Min", hasta="2026-12-31").inicio[-1][:10] < "2024-11-28"
    with pytest.raises(datos.TramoReservado):
        datos.cargar("SPY", "1Day", apertura=1, verificar_apertura=lambda a: False)


@hay_base
def test_limite_conocido_de_spy_viaja_con_los_datos():
    assert any("2016-03-18" in n for n in datos.cargar("SPY", "1Day").notas)
    assert not any("límite" in n for n in datos.cargar("QQQ", "1Day").notas)


@hay_base
def test_xlf_excluido_antes_del_20_sep_2016():
    b = datos.cargar("XLF", "1Day")
    assert b.inicio[0][:10] == "2016-09-20" and b.notas
    assert not any(x.startswith("2016-09-19") for x in b.inicio)   # el salto falso queda fuera


@hay_base
@pytest.mark.parametrize("simbolo", ["SPY", "QQQ", "IWM"])
def test_ajuste_5min_cuadra_con_las_diarias(simbolo):
    cfg = datos.leer_config()
    b5 = datos.cargar(simbolo, "5Min", ajustar=False)
    b1 = datos.cargar(simbolo, "1Day")
    aj = datos.ajuste_dividendos(b5, b1, cfg["ajuste_5min"])
    # Escalones: unos 4 por año (los años completos antes del corte).
    por_anio = datos.escalones_por_anio(aj)
    assert all(3 <= por_anio.get(str(a), 0) <= 5 for a in range(2016, 2024))
    a0 = datos.agregar_por_dia(b5)
    aa = datos.agregar_por_dia(datos.aplicar_ajuste(b5, aj))
    dc = np.array([dict(zip(b1.fecha, b1.c))[f] for f in a0["fecha"]])
    rd = np.diff(np.log(dc))
    e0 = np.abs(np.diff(np.log(a0["c"])) - rd)
    ea = np.abs(np.diff(np.log(aa["c"])) - rd)
    tol = cfg["ajuste_5min"]["tolerancia_test"]
    # Todos los días: el ajuste nunca empeora la coincidencia en más de 0.1 %, y los días que
    # pasan la tolerancia son los mismos sin ajuste (subastas agitadas), no días ex-dividendo.
    assert np.max(ea - e0) < 0.001
    assert set(np.flatnonzero(ea > tol)) <= set(np.flatnonzero(e0 > tol))
    # En cada día ex-dividendo el ajuste quita el salto: queda mucho más cerca de la diaria.
    pos = {f: i for i, f in enumerate(a0["fecha"])}
    k = np.array([pos[f] - 1 for f, _ in aj.escalones])
    assert np.median(ea[k]) < 0.25 * np.median(e0[k])


def _inf(sr=0.9, ic=(0.3, 1.5), p_mejor=0.95, trunc=True, ceq=1.0):
    return {"resumen": {"periodos": 2520, "anios": 10.0, "sharpe": {"valor": sr, "ic95": ic}},
            "colas": {"asimetria": 0.0, "curtosis": 3.0}, "costos": {"costo_equilibrio": ceq},
            "truncamiento": {"pasa": trunc}, "frente_a_comprar_y_mantener": {"p_mejor": p_mejor}}


def test_veredicto_tres_estados_y_sin_activar():
    from motor import veredicto
    apagado = dict(veredicto.leer(), activo=False)
    ev = lambda inf, cfg=apagado: veredicto.evaluar(inf, n_intentos=1, sd_sharpes=None, costo_unidad=0.0001, cfg=cfg)
    v = ev(_inf())
    assert v["veredicto"].startswith("sin activar") and not v["aplicado"]
    assert v["estado_que_daria"] == "pasa"
    assert ev(_inf(p_mejor=0.3))["estado_que_daria"] == "no pasa"          # tener el ETF es mejor
    assert ev(_inf(p_mejor=0.6))["estado_que_daria"] == "más datos"        # entre 0.4 y 0.75
    assert ev(_inf(trunc=False))["estado_que_daria"] == "no pasa"
    assert ev(_inf(ceq=0.00005))["estado_que_daria"] == "no pasa"          # pierde con costos
    assert ev(_inf(sr=0.6, ic=(-0.1, 1.2)))["estado_que_daria"] == "más datos"
    assert ev(_inf(), cfg=dict(apagado, activo=True))["veredicto"] == "pasa"


def test_veredicto_decidido_por_lestard_juego_c():
    from motor import veredicto
    c = veredicto.leer()
    assert c["activo"] is True
    assert c["criterios"]["dsr_minimo"] == 0.90 and c["criterios"]["p_mejor_que_referencia_minimo"] == 0.75
    assert c["no_pasa"]["p_mejor_que_referencia_menor_que"] == 0.4


def test_pbo_informativo_no_decide():
    """F3-09 (decisión de Lestard, 2026-12-02): el PBO se muestra pero no entra en el veredicto."""
    from motor import veredicto
    c = veredicto.leer()
    assert "pbo_maximo" not in c["criterios"] and "pbo_mayor_que" not in c["no_pasa"]
    assert c["informativo"]["pbo"] is True
    ev = lambda inf, pbo: veredicto.evaluar(inf, n_intentos=1, sd_sharpes=None, costo_unidad=0.0001, pbo=pbo)
    for pbo in (None, 0.0, 0.5, 0.99):
        v = ev(_inf(), pbo)
        assert v["estado_que_daria"] == "pasa" and v["motivos_no_pasa"] == []
        assert all(x["criterio"] != "pbo" for x in v["criterios"])
        assert v["informativo"]["pbo"] == (None if pbo is None else round(pbo, 3))
    assert ev(_inf(p_mejor=0.6), 0.99)["estado_que_daria"] == "más datos"
    assert ev(_inf(p_mejor=0.3), 0.0)["estado_que_daria"] == "no pasa"


def test_presupuesto_de_intentos():
    assert registro.presupuesto(8.89) > registro.presupuesto(5.0) > registro.presupuesto(2.5) >= 1
    assert metricas.anios_minimos(registro.presupuesto(8.89), 1.0) <= 8.89 < metricas.anios_minimos(registro.presupuesto(8.89) + 1, 1.0)


def test_uso_por_conjunto(con):
    h = registro.sellar(con, "p", "t", "test")
    for k, estado in enumerate(("ok", "rechazada", "error")):    # variantes distintas (F4-01: una corrida por variante)
        cid = registro.empezar(con, h, **dict(_comunes(), parametros={"k": k}, conjunto="lab:SPY/1Day", tramo="trabajo"))
        registro.cerrar(con, cid, estado, {"resumen": {"anios": 8.89}}, 0.1)
    u = registro.uso_por_conjunto(con)
    assert u[0]["usados"] == 2 and u[0]["presupuesto"] == registro.presupuesto(8.89)


def test_frente_a_referencia_pareado():
    rng = np.random.default_rng(3)
    m = rng.normal(0.0005, 0.01, 2000)
    igual = metricas.frente_a_referencia(m, m, B=300)
    assert igual["diferencia"] == pytest.approx(0) and igual["p_mejor"] == 0.0 and igual["beta"] == pytest.approx(1)
    mejor = metricas.frente_a_referencia(m + 0.002, m, B=300)
    assert mejor["p_mejor"] > 0.99 and mejor["alfa_anual"] == pytest.approx(0.002 * 252, rel=1e-6)
    lo, hi = mejor["alfa_ic95"]
    assert lo < 0.002 * 252 < hi and lo > 0 and "alfa_t" not in mejor
    c = metricas.caida_y_exposicion(m, B=200)
    assert c["p95_simulada"] >= c["mediana_simulada"] > 0 and 0 < c["exposicion_max_ejemplos"]["20%"] <= 1


def test_calibracion_corre():
    from motor import calibracion
    u = {"dsr_minimo": 0.95, "sharpe_neto_minimo": 0.5, "sharpe_meta_anual": 1.0, "dsr_no_pasa": 0.5,
         "p_mejor_minimo": 0.9, "p_mejor_no_pasa": 0.5}
    r = calibracion.celda(0.0, 5, 3, 1, {"A": u}, B=50)
    j = r["juegos"]["A"]
    assert r["sims"] == 3 and sum(j[k] for k in ("pasa_real", "pasa_falso", "mas_datos", "no_pasa")) == pytest.approx(1)


# ------------------------------------------------------------------------ F3-07: arreglos del motor

def _b5(largos, semilla=0, fechas=None):
    """Barras de 5 min simuladas: una sesión por elemento de `largos` (barras desde las 9:30)."""
    rng = np.random.default_rng(semilla)
    dias = fechas or np.busday_offset(np.datetime64("2019-11-04"), np.arange(len(largos)), roll="forward")
    inicio = [f"{d}T{(570 + 5 * i) // 60:02d}:{(570 + 5 * i) % 60:02d}:00-05:00"
              for d, m in zip(dias, largos) for i in range(m)]
    n = len(inicio)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))
    return datos.Barras("SIM", "5Min", np.array(inicio), c, c, c, c, rng.uniform(1e5, 2e5, n))


def test_ventanas_de_walk_forward_son_504_y_126_sesiones():
    v = corrida.leer_config()["walk_forward"]
    por_sesion = {"1Day": 1, "5Min": 78}
    for marco, x in v.items():
        assert x["eleccion"] / por_sesion[marco] == 504 and x["operacion"] / por_sesion[marco] == 126


def test_liquidacion_final_cobra_el_cierre():
    p = np.array([100, 101, 102.0])
    r = backtest.correr(p, [1, 1, 1], ModeloCostos(medio_spread=0.001, cargos_venta=0.0001))
    assert np.allclose(r.posicion, [1, 1])
    assert r.costos[0] == pytest.approx(0.001)                       # entrada
    assert r.costos[-1] == pytest.approx(0.0011)                      # cierre al final, con cargo de venta
    assert r.cambios.sum() == pytest.approx(2.0) and any("liquidación" in x for x in r.notas)
    plano = backtest.correr(p, [1, 0, 1], ModeloCostos(medio_spread=0.001))    # la última decisión no se mantiene
    assert not any("liquidación" in x for x in plano.notas)
    sin = backtest.correr(p, [1, 1, 1], ModeloCostos(medio_spread=0.001), liquidar_al_final=False)
    assert sin.costos[-1] == 0.0


def test_walk_forward_con_impacto_igual_que_la_corrida():
    rng = np.random.default_rng(4)
    p = simulacion.mercado_sin_ventaja(1300, semilla=11)
    n = len(p)
    d = (rng.random(n) > 0.5).astype(float)
    sigma, vd = rng.uniform(0.005, 0.02, n), rng.uniform(1e6, 1e7, n)
    m = ModeloCostos(medio_spread=0.0001, y_impacto=1.0, capital=1e5, cargos_venta=0.00003)
    kw = dict(sigma=sigma, valor_dia=vd)
    w = backtest.walk_forward(p, {"x": d}, m, 504, 126, criterio=lambda r: metricas.sharpe(r), **kw)
    r = backtest.correr(p, d, m, **kw)
    b0 = 504
    # Desde el segundo bloque, con un solo parámetro, es la corrida misma (incluida la liquidación).
    assert np.allclose(w["neto"][1:], r.neto[b0 + 1:])
    # La primera barra: cambio real desde 0, con el impacto de esa barra.
    real = r.posicion[b0]
    esperado = r.bruto[b0] - float(m.por_unidad(real, sigma[b0], vd[b0]))
    assert w["neto"][0] == pytest.approx(esperado)
    assert np.any(r.costos > m.medio_spread * r.cambios + 1e-12)     # el impacto sí entra


def test_sigma_y_valor_por_sesiones_sin_futuro():
    b = _b5([78, 78, 42, 78, 78], semilla=2)
    s, vd = corrida._sigma_y_valor(b, 0.01)
    ses = datos.sesiones(b)
    cierre = [b.c[ses == k][-1] for k in range(5)]
    valor = [np.sum(b.c[ses == k] * b.v[ses == k]) for k in range(5)]
    assert np.all(s[ses <= 1] == 0.01) and np.all(np.isinf(vd[ses == 0]))
    assert np.allclose(vd[ses == 1], valor[0]) and np.allclose(vd[ses == 3], np.mean(valor[:3]))
    x = math.log(cierre[1] / cierre[0])
    assert np.allclose(s[ses == 2], math.sqrt(0.94 * 1e-4 + 0.06 * x * x))
    for t in range(1, len(b)):                                       # prueba de truncamiento
        st, vt = corrida._sigma_y_valor(b.hasta(t), 0.01)
        assert np.array_equal(st, s[:t]) and np.array_equal(vt, vd[:t])
    # Diario: cada barra es una sesión; la barra 0 no usa su propio volumen.
    bd = B(simulacion.mercado_sin_ventaja(300, semilla=5))
    sd_, vdd = corrida._sigma_y_valor(bd, 0.01)
    assert np.isinf(vdd[0]) and vdd[1] == pytest.approx(bd.c[0] * bd.v[0]) and sd_[1] == 0.01
    for t in (2, 50, 299):
        st, vt = corrida._sigma_y_valor(bd.hasta(t), 0.01)
        assert np.array_equal(st, sd_[:t]) and np.array_equal(vt, vdd[:t])


def test_lote_misma_n_y_no_depende_del_orden(tmp_path):
    b = B(simulacion.mercado_sin_ventaja(1500, semilla=9))
    juegos = [{"dias": 20}, {"dias": 50}, {"dias": 120}]
    salida = []
    for nombre, orden in (("a", juegos), ("b", juegos[::-1])):
        con = registro.abrir(tmp_path / f"{nombre}.db")
        h = registro.sellar(con, "prueba", "regla de días", "test")
        r = corrida.ejecutar(h, ESTR / "plantilla.py", b, orden, tramo="simulado", con=con,
                             ejecutor=corrida.ejecutor_local)
        salida.append({json.dumps(c["parametros"], sort_keys=True): c for c in r["corridas"]})
    for k, c in salida[0].items():
        o = salida[1][k]
        assert c["veredicto"]["criterios"] == o["veredicto"]["criterios"]
        assert c["veredicto"]["estado_que_daria"] == o["veredicto"]["estado_que_daria"]
        assert c["lote"]["n_intentos"] == 3 and c["intentos_en_conjunto"] == 3
    c = next(iter(salida[0].values()))
    nombres = [x["criterio"] for x in c["veredicto"]["criterios"]]
    assert "pbo" not in nombres and c["lote"]["pbo"]["particiones"] == 252      # F3-09: informativo
    assert c["veredicto"]["informativo"]["pbo"] == round(c["lote"]["pbo"]["pbo"], 3)
    sh = next(x for x in c["veredicto"]["criterios"] if x["criterio"] == "sharpe_neto")
    assert "walk-forward" in sh["umbral"] and sh["valor"] == round(c["lote"]["walk_forward"]["sharpe"], 3)


def test_costo_de_equilibrio_contra_el_costo_observado(con):
    b = B(simulacion.mercado_sin_ventaja(1500, semilla=9))
    h = registro.sellar(con, "prueba", "t", "test")
    r = corrida.ejecutar(h, ESTR / "plantilla.py", b, [{"dias": 20}], tramo="simulado", con=con,
                         ejecutor=corrida.ejecutor_local)
    cfg = corrida.leer_config()
    m = ModeloCostos.desde_config(cfg["costos"])
    ns = {}
    exec((ESTR / "plantilla.py").read_text(), ns)
    s, vd = corrida._sigma_y_valor(b, cfg["costos"]["sigma_inicial_diaria"])
    res = backtest.correr(b.c, ns["posiciones"](b, {"dias": 20}), m, sigma=s, valor_dia=vd)
    cu = res.costos.sum() / res.cambios.sum()
    c = r["corridas"][0]
    assert c["costos"]["costo_por_unidad_observado"] == pytest.approx(cu)
    assert cu > m.medio_spread                                         # impacto y cargos incluidos
    ceq = next(x for x in c["veredicto"]["criterios"] if x["criterio"] == "costo_equilibrio")
    assert f"{cu:.6f}" in ceq["umbral"]


def test_bootstrap_por_sesiones_enteras():
    largos = [78, 78, 42, 78, 13, 78, 78, 78, 30, 78] * 5
    g = np.repeat(np.arange(len(largos)), largos)
    n = len(g)
    inicios = set(np.flatnonzero(np.r_[True, g[1:] != g[:-1]]).tolist())
    for idx in metricas.indices_bloques(n, B=50, semilla=1, grupos=g):
        assert len(idx) == n and idx[0] in inicios
        saltos = np.flatnonzero(np.diff(idx) != 1) + 1
        assert all(idx[j] in inicios for j in saltos)                  # cada bloque empieza en una sesión
    # Sin grupos: lo mismo que antes de la F3-07 (diario no cambia).
    r = np.random.default_rng(0).normal(0, 1, 500)
    rng = np.random.default_rng(7)
    b = round(500 ** (1 / 3))
    viejo = (rng.integers(0, 500 - b + 1, size=(30, math.ceil(500 / b)))[:, :, None] + np.arange(b)).reshape(30, -1)[:, :500]
    assert np.allclose(metricas.bootstrap_bloques(r, np.mean, B=30, semilla=7), r[viejo].mean(axis=1))


def test_acierto_de_barras_invertidas():
    r = np.array([0.01, -0.01, 0.0, 0.02, -0.03])
    pos = np.array([1, 1, 0, 1, 0])
    s = metricas.resumen(r, 252, posicion=pos, B=20)
    assert s["acierto_barras_invertidas"] == pytest.approx(2 / 3) and "acierto" not in s


def test_calendario_y_cierre_por_barra():
    cal = datos.leer_calendario()
    assert cal["desde"] == "2016-01-01" and cal["hasta"] == "2027-12-31"
    cp = datos.cierre_programado(["2019-11-29", "2019-12-02", "2018-12-24", "2027-11-26"], cal)
    assert cp.tolist() == [780, 960, 780, 780]
    with pytest.raises(ValueError):
        datos.cierre_programado(["2028-07-03"], cal)
    # Las 16 medias jornadas de la H0002 están en el calendario.
    m001 = {}
    exec((RAIZ / "estrategias" / "m001_vwap_ema9.py").read_text(), m001)
    assert m001["MEDIAS_JORNADAS"] <= set(cal["cierres_anticipados"])
    # Comprobación contra lo cargado: 2019-11-29 es media jornada, 2019-11-26 es corta sin estar.
    b = _b5([78, 42, 78, 42, 42], fechas=["2019-11-25", "2019-11-26", "2019-11-27", "2019-11-29", "2019-12-02"])
    dif = datos.comprobar_calendario(b, cal)
    assert dif["sin_calendario"] == ["2019-11-26", "2019-12-02"] and dif["sin_media_jornada"] == []


def test_cierre_min_viaja_a_la_caja():
    from dataclasses import replace
    bb = datos.Barras("SIM", "5Min", np.array(["2019-11-29T09:30", "2019-11-29T09:35", "2019-12-02T09:30"]),
                      *(np.ones(3) for _ in range(5)))
    bb = replace(bb, cierre_min=datos.cierre_programado(bb.fecha))
    assert bb.hasta(2).cierre_min.tolist() == [780, 780]
    z = bb.a_npz()
    assert z["cierre_min"].tolist() == [780, 780, 960]
    bc = caja.BarrasCaja(z["inicio"], z["o"], z["h"], z["l"], z["c"], z["v"], "SIM", "5Min", z["cierre_min"])
    assert bc.hasta(1).cierre_min.tolist() == [780]
    assert caja.BarrasCaja(z["inicio"], z["o"], z["h"], z["l"], z["c"], z["v"]).hasta(1).cierre_min is None


@hay_base
def test_calendario_cuadra_con_spy_5min():
    b = datos.cargar("SPY", "5Min")
    assert not any(n.startswith("calendario") for n in b.notas)
    f = b.fecha
    ult = np.r_[f[1:] != f[:-1], True]
    assert int(np.sum(b.cierre_min[ult] == 780)) == 16


# ------------------------------------------------------------------------ F3-08: la referencia

def test_la_referencia_no_recibe_veredicto_pero_cuenta(con):
    b = B(simulacion.mercado_sin_ventaja(1500, semilla=9))
    h = registro.sellar(con, "referencia", "comprar y mantener", "motor")
    assert not registro.es_referencia(con, h)
    registro.marcar_referencia(con, "referencia", "la vara de comparación")
    registro.marcar_referencia(con, "referencia", "otra vez: no cambia nada")
    assert registro.es_referencia(con, h)
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("DELETE FROM familias_referencia")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE familias_referencia SET motivo='x'")
    r = corrida.ejecutar(h, ESTR / "comprar_y_mantener.py", b, [{}], tramo="simulado", con=con,
                         ejecutor=corrida.ejecutor_local, walk_forward=False)
    assert r["corridas"][0]["veredicto"] == {"estado": "no aplica", "motivo": "es la referencia"}
    assert registro.intentos(con, "simulado:SIM/1Day") == 1                # sigue contando como intento
    # Otra familia con la misma estrategia sí recibe veredicto: decide la marca, no el archivo.
    h2 = registro.sellar(con, "otra", "comprar y mantener con otro nombre", "test")
    r = corrida.ejecutar(h2, ESTR / "comprar_y_mantener.py", b, [{}], tramo="simulado", con=con,
                         ejecutor=corrida.ejecutor_local, walk_forward=False)
    assert "estado_que_daria" in r["corridas"][0]["veredicto"]
    assert registro.intentos(con, "simulado:SIM/1Day") == 2
