"""Coordinador (F4-01) con IAs falsas: sin red, sin gasto y sin datos reales.

El código "de IA" de estos tests es texto fijo escrito aquí, y corre con el ejecutor local solo
porque los datos son simulados; en producción todo código de IA va a hq-caja.
"""
import json
import re
import sqlite3
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import numpy as np
import pytest

from coordinador import comprobaciones, contexto, esquemas, estado
from coordinador.pasos import Coordinador, leer_config
from llm import router
from motor import corrida, registro, simulacion

NY = ZoneInfo("America/New_York")
DISP = {"1Day": {"SPY", "QQQ"}, "5Min": {"SPY"}}

ESTRATEGIA = '''import numpy as np


def posiciones(barras, params):
    n = int(params.get("dias", 3))
    c = np.asarray(barras.c, dtype=float)
    w = np.zeros(len(c))
    if len(c) >= n:
        media = np.convolve(c, np.ones(n) / n, mode="valid")
        w[n - 1:] = (c[n - 1:] > media).astype(float)
    return w
'''
MALA = ESTRATEGIA.replace("> media", "< media")
FUTURO = ESTRATEGIA.replace("return w", "return np.r_[w[1:], 0.0] if len(w) else w")

SPEC = {"titulo": "Cierre sobre su media", "tipo": "ventaja", "instrumentos": ["SPY"], "marco": "1Day",
        "indicadores": [{"nombre": "media simple", "parametros": {"dias": 3}}],
        "reglas": {"entrada": ["Invertido si el cierre está sobre la media de 'dias' cierres."],
                   "salida": ["Fuera si el cierre está en o bajo esa media."], "precisiones": []},
        "variantes": [{"dias": 3}, {"dias": 5}], "posicion": {"minimo": 0, "maximo": 1},
        "invariantes": [{"tipo": "binaria"}], "stop": False,
        "cambios": ["Pasé de MES a SPY porque no hay datos de futuros."],
        "horizonte": "días", "expectativa": "Sin ventaja después de costos.", "no_se_puede": None,
        "en_palabras": {"que_hace": "Compra SPY cuando el cierre del día queda por encima de su promedio reciente.",
                        "entra": "Cuando el cierre supera el promedio de los últimos días.",
                        "sale": "Cuando el cierre vuelve a quedar en el promedio o por debajo."}}


def _fichas(spec=SPEC):
    return ("=== FUENTE ===\n# Fuente\n1. Qué afirma: algo.\n=== HIPOTESIS ===\n# Hipótesis\n## Patrón\nx\n"
            "=== SPEC ===\n" + json.dumps(spec))


def _dias(n, desde="2021-03-01"):
    out, d = [], datetime.fromisoformat(desde)
    while len(out) < n:
        if d.weekday() < 5:
            out.append(datetime(d.year, d.month, d.day, tzinfo=NY).isoformat())
        d += timedelta(days=1)
    return out


def _caso(nombre, regla, variante, cierres, desde="2021-03-01"):
    """Caso diario por tramos: un tramo por día (como mucho 12)."""
    n = len(cierres)
    fechas = [x[:10] for x in _dias(n, desde)]
    k = SPEC["variantes"][variante]["dias"]
    c = np.asarray(cierres, float)
    media = np.convolve(c, np.ones(k) / k, mode="valid")
    w = np.zeros(n)
    w[k - 1:] = (c[k - 1:] > media).astype(float)
    return {"nombre": nombre, "regla": regla, "variante": variante, "desde": fechas[0], "hasta": fechas[-1],
            "c": [[f, float(x)] for f, x in zip(fechas, c)], "v": 1000,
            "esperado": [{"fecha": fechas[i], "posicion": float(w[i])} for i in range(k - 1, n)]}


def _casos():
    sube = list(np.linspace(100, 111, 12))
    baja = list(np.linspace(111, 100, 12))
    zz = [100, 103, 101, 104, 102, 106, 103, 108, 104, 109, 105, 110]
    return {"casos": [_caso("sube", "entrada:1", 0, sube), _caso("baja", "salida:1", 0, baja),
                      _caso("zigzag v0", "entrada:1", 0, zz), _caso("zigzag v1", "salida:1", 1, zz)]}


REVISADO = [{"regla": "entrada:1", "linea": 9, "coincide": True, "caso_que_la_prueba": "sube"},
            {"regla": "salida:1", "linea": 9, "coincide": True, "caso_que_la_prueba": "baja"}]
CRITICA = json.dumps({"revisado": REVISADO, "hallazgos": [{"archivo": "estrategia.py", "linea": 7, "que": "nada grave",
                                     "por_que": "estilo", "afecta": "no afecta"}], "texto": "bien"})
RESUMEN = "{{veredicto}}: la estrategia se probó en {{instrumento}}. Motivos: {{motivos}}. {{intentos_frase}}"


class IAFalsa:
    def __init__(self, **resp):
        self.resp = {"fichas": [_fichas()], "ambiguedades": [json.dumps({"ambiguedades": [], "mira_el_futuro": [],
                                                                          "avisos": []})],
                     "casos": [json.dumps(_casos())], "codigo": ["```python\n" + ESTRATEGIA + "```"],
                     "critica_openai": [CRITICA], "critica_gemini": [CRITICA], "resumen": [RESUMEN]}
        self.resp.update(resp)
        self.llamadas = []

    def __call__(self, papel, prompt, prefijo, tarea, topes):
        self.llamadas.append({"papel": papel, "prompt": prompt, "prefijo": prefijo, "tarea": tarea, "topes": topes})
        lista = self.resp[papel]
        r = lista.pop(0) if len(lista) > 1 else lista[0]
        if isinstance(r, BaseException):
            raise r
        return SimpleNamespace(texto=r, costo_usd=0.01, id_llamada=len(self.llamadas))


class Reloj:
    def __init__(self):
        self.t = datetime.now(timezone.utc)          # el registro anota sus horas con el reloj real

    def __call__(self):
        return self.t

    def mas(self, **kw):
        self.t += timedelta(**kw)


def _cargar(simbolo, marco):
    b = simulacion.barras_simuladas(marco, 400, 5, simbolo=simbolo)
    return replace(b, fuente="lab_velas")


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    # Datos simulados y código fijo de este archivo: el ejecutor local hace de caja.
    monkeypatch.setattr(corrida, "ejecutor_caja", corrida.ejecutor_local)
    pr = tmp_path / "prompts"
    pr.mkdir()
    for n in ("comun", "fichas", "ambiguedades", "casos", "codigo", "critica", "resumen"):
        (pr / f"{n}.md").write_text(f"Prompt de prueba: {n}.")
    avisos = []
    reloj = Reloj()

    def hacer(ia, ejecutor=None, cfg=None):
        ejecutor = ejecutor or corrida.ejecutor_local
        return Coordinador(con=estado.abrir(tmp_path / "coord.db"), reg=registro.abrir(tmp_path / "reg.db"),
                           ia=ia, ejecutor=ejecutor, avisar=avisos.append, cfg=cfg or leer_config(), prompts=pr,
                           carpeta_ideas=tmp_path / "ideas", carpeta_hipotesis=tmp_path / "hipotesis",
                           reg_ensayo=registro.abrir(tmp_path / "ensayo.db"), disponibles=DISP,
                           cargar_barras=_cargar, buscar_fichas=lambda w, limite=8: [], reloj=reloj)
    return SimpleNamespace(hacer=hacer, avisos=avisos, reloj=reloj, tmp=tmp_path)


def _hasta_confirmar(e, c, iid):
    i = c.correr_idea(iid)
    assert i["estado"] == "esperando_confirmacion", i
    assert any("así entendí" in a and "Pasé de MES a SPY" in a and "Gasta 2 intento(s)" in a for a in e.avisos)
    return i


def test_recorrido_completo_con_aviso_antes_de_gastar(entorno):
    ia = IAFalsa()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "Comprar SPY cuando cierra sobre su media de 3 días.")
    _hasta_confirmar(entorno, c, iid)
    assert registro.corridas_de(c.reg, "H0001") == []                 # nada sellado ni corrido todavía
    c.correr_idea(iid)
    assert estado.idea(c.con, iid)["estado"] == "esperando_confirmacion"   # no pasaron los 15 min
    entorno.reloj.mas(minutes=16)
    i = c.correr_idea(iid)
    assert i["estado"] == "terminada" and i["hipotesis_id"] == "H0001" and not i["en_revision"]
    cs = registro.corridas_de(c.reg, "H0001")
    assert [x["estado"] for x in cs] == ["ok", "ok"] and {x["conjunto"].split(":")[-1] for x in cs} == {"SPY/1Day"}
    sellado = c.reg.execute("SELECT texto, autor FROM hipotesis WHERE id='H0001'").fetchone()
    assert '"variantes"' in sellado[0] and "sha256 de estrategia.py" in sellado[0]      # la spec va sellada
    assert json.loads(c.con.execute("SELECT spec FROM hipotesis_spec").fetchone()[0])["variantes"] == SPEC["variantes"]
    final = entorno.avisos[-1]
    assert final.startswith("HQ · I0001 · H0001") and "Reglas del negocio que no cumple" in final
    assert "mismo modelo" in final
    assert (entorno.tmp / "hipotesis" / "H0001" / "resumen.md").exists()
    # Los números del resumen los pone HQ, no la IA.
    assert "{{" not in (entorno.tmp / "ideas" / iid / "resumen.md").read_text()
    # Qué vio cada IA: la que programa no ve resultados; las críticas no se ven entre sí.
    pr = {l["papel"]: l["prompt"] for l in ia.llamadas}
    assert "informe" not in pr["codigo"] and "Sharpe" not in pr["codigo"]
    assert "critica-gemini" not in pr["critica_openai"] and "nada grave" not in pr["critica_gemini"]
    assert all(l["tarea"].startswith(f"coord:{iid}:") for l in ia.llamadas)
    assert {t["nombre"] for t in ia.llamadas[0]["topes"]} == {f"idea {iid}", "día del Coordinador"}
    assert len({l["prefijo"] for l in ia.llamadas}) == 1                  # prefijo fijo para la caché
    pasos = c.con.execute("SELECT paso FROM pasos WHERE idea_id=? AND estado='ok'", (iid,)).fetchall()
    assert {p[0] for p in pasos} >= {"fichas", "casos", "codigo", "comprobaciones", "sello", "corrida", "salida"}


def test_no_cancela_sin_gastar_y_si_lanza_ya(entorno):
    c = entorno.hacer(IAFalsa())
    a = estado.nueva_idea(c.con, "idea a")
    _hasta_confirmar(entorno, c, a)
    assert "cancelada" in c.cmd_no(["1"])
    assert estado.idea(c.con, a)["estado"] == "cancelada" and registro.corridas_de(c.reg, "H0001") == []
    b = estado.nueva_idea(c.con, "idea b")
    c.correr_idea(b)
    assert "sale ya" in c.cmd_si(["2"])
    assert c.correr_idea(b)["estado"] == "terminada"


def test_modo_confirmar_todas_espera_el_si(entorno):
    c = entorno.hacer(IAFalsa())
    assert "cambiado" in c.cmd_modo(["confirmar_todas"])
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    entorno.reloj.mas(hours=5)
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"
    c.cmd_si([iid])
    assert c.correr_idea(iid)["estado"] == "terminada"


def test_idea_de_ia_espera_aprobacion(entorno):
    c = entorno.hacer(IAFalsa())
    iid = estado.nueva_idea(c.con, "propuesta", origen="ia")
    i = c.correr_idea(iid)
    assert i["estado"] == "esperando_aprobacion" and i["paso"] == "aprobacion"
    assert any("una IA propone" in a for a in entorno.avisos)
    assert "aprobada" in c.cmd_si(["1"])
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"


def test_codigo_que_no_pasa_los_casos_no_se_sella(entorno):
    ia = IAFalsa(codigo=["```python\n" + MALA + "```"])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "fallo_tecnico" and i["arreglos"] == 3 and i["hipotesis_id"] is None
    assert sum(l["papel"] == "codigo" for l in ia.llamadas) == 4          # 1 + 3 arreglos
    assert "Tu código falló así" in [l for l in ia.llamadas if l["papel"] == "codigo"][-1]["prompt"]
    assert "lectura de quien escribió los casos" in entorno.avisos[-1]
    assert c.reg.execute("SELECT COUNT(*) FROM hipotesis").fetchone()[0] == 0


def test_codigo_que_mira_el_futuro_vuelve_a_arreglo(entorno):
    ia = IAFalsa(codigo=["```python\n" + FUTURO + "```", "```python\n" + ESTRATEGIA + "```"])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"
    fallos = json.loads((entorno.tmp / "ideas" / iid / "fallos.json").read_text())
    assert any(f.get("comprobacion") == "truncamiento" for f in fallos)


def test_ambiguedades_una_vuelta_y_luego_lestard(entorno):
    amb = json.dumps({"ambiguedades": [{"regla": "entrada", "pregunta": "¿y la última barra?",
                                        "lecturas": ["entra", "no entra"]}], "mira_el_futuro": [], "avisos": []})
    ia = IAFalsa(ambiguedades=[amb])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "necesita_lestard" and i["vueltas_fichas"] == 1
    assert sum(l["papel"] == "fichas" for l in ia.llamadas) == 2
    assert "ambiguedades_a_corregir" in [l for l in ia.llamadas if l["papel"] == "fichas"][1]["prompt"]
    assert "¿y la última barra?" in entorno.avisos[-1]


def test_fuera_de_esquema_una_vuelta(entorno):
    ia = IAFalsa(fichas=["no sé", _fichas()])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"
    assert "no cumplía el formato" in [l for l in ia.llamadas if l["papel"] == "fichas"][1]["prompt"]
    ia2 = IAFalsa(fichas=["no sé"])
    c2 = entorno.hacer(ia2)
    j = estado.nueva_idea(c2.con, "otra")
    assert c2.correr_idea(j)["estado"] == "necesita_lestard"


def test_ia_que_no_responde(entorno):
    ia = IAFalsa(casos=[router.ErrorProveedor("anthropic: Timeout"), json.dumps(_casos())])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "esperando_reintento" and i["paso"] == "casos"
    entorno.reloj.mas(seconds=61)
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"
    ia3 = IAFalsa(casos=[router.ErrorProveedor("caída")])
    c3 = entorno.hacer(ia3)
    j = estado.nueva_idea(c3.con, "otra")
    for _ in range(3):
        c3.correr_idea(j)
        entorno.reloj.mas(seconds=601)
    assert estado.idea(c3.con, j)["estado"] == "fallo_tecnico"


def test_tope_de_la_idea_y_seguir(entorno):
    ia = IAFalsa(codigo=[router.TopeTarea("idea I0001: pasaría $1.00", "idea I0001"),
                         "```python\n" + ESTRATEGIA + "```"])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "detenida_por_gasto" and "/seguir 1" in entorno.avisos[-1]
    assert "más de tope" in c.cmd_seguir(["1"])
    assert estado.idea(c.con, iid)["tope_extra_usd"] == 1.0
    assert c.correr_idea(iid)["estado"] == "esperando_confirmacion"


def test_tope_del_mes(entorno):
    ia = IAFalsa(fichas=[router.TopeAlcanzado("gemini: pasaría el tope de $12.00")])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "detenida_por_gasto" and i["motivo"].startswith("tope del mes")


def test_sin_cupo_espera_al_dia_siguiente(entorno):
    # El registro anota las corridas con el reloj real y el test avanza 16 minutos: cerca de la medianoche
    # de Nueva York el cupo ya sería el del día siguiente. En esa ventana el test no puede decir nada.
    ny = datetime.now(NY)
    if (ny + timedelta(minutes=20)).date() != ny.date():
        pytest.skip("a menos de 20 minutos de la medianoche de Nueva York")
    c = entorno.hacer(IAFalsa())
    h = registro.sellar(c.reg, "otra", "t", "test")
    conj = "lab_velas@" + __import__("motor").datos.leer_config()["sha256"][:8] + ":SPY/1Day"
    for k in range(4):
        registro.empezar(c.reg, h, parametros={"k": k}, datos={}, conjunto=conj, tramo="trabajo",
                         commit_git="x", python="3", requisitos_sha256="x")
    iid = estado.nueva_idea(c.con, "idea")
    _hasta_confirmar(entorno, c, iid)
    entorno.reloj.mas(minutes=16)
    i = c.correr_idea(iid)
    assert i["estado"] == "esperando_cupo" and i["hipotesis_id"] is None     # 4 + 2 > 5
    assert "espera cupo" in entorno.avisos[-1]
    entorno.reloj.mas(days=1)                                              # día siguiente en Nueva York
    assert c.correr_idea(iid)["estado"] == "terminada"


def test_un_intento_por_variante_aunque_se_caiga(entorno, monkeypatch):
    """Ajuste 6 de Claude: lo impide el registro, no solo el Coordinador."""
    con = entorno.hacer(IAFalsa()).reg
    h = registro.sellar(con, "f", "t", "test")
    kw = dict(datos={}, conjunto="c", tramo="trabajo", commit_git="x", python="3", requisitos_sha256="x")
    cid = registro.empezar(con, h, parametros={"a": 1}, **kw)
    # ...HQ se cae aquí, entre la corrida y el cierre...
    with pytest.raises(sqlite3.IntegrityError):
        registro.empezar(con, h, parametros={"a": 1}, **kw)
    assert registro.cerrar_colgadas(con, h) == [cid]
    cid2 = registro.empezar(con, h, parametros={"a": 1}, **kw)
    registro.cerrar(con, cid2, "ok", {}, 1.0)
    with pytest.raises(sqlite3.IntegrityError):
        registro.empezar(con, h, parametros={"a": 1}, **kw)
    registro.empezar(con, h, parametros={"a": 1}, **dict(kw, tramo="simulado"))    # simulado no cuenta


def test_hq_se_cae_en_la_corrida_y_retoma(entorno, monkeypatch):
    c = entorno.hacer(IAFalsa())
    iid = estado.nueva_idea(c.con, "idea")
    _hasta_confirmar(entorno, c, iid)
    entorno.reloj.mas(minutes=16)
    original = corrida.ejecutar

    def cae(hid, ruta, barras, params, **kw):
        registro.empezar(kw["con"], hid, parametros=params[0], datos={}, tramo=kw["tramo"], commit_git="x",
                         python="3", requisitos_sha256="x",
                         conjunto="lab_velas@" + __import__("motor").datos.leer_config()["sha256"][:8] + ":SPY/1Day")
        raise KeyboardInterrupt("se fue la luz")

    monkeypatch.setattr(corrida, "ejecutar", cae)
    with pytest.raises(KeyboardInterrupt):
        c.correr_idea(iid)
    monkeypatch.setattr(corrida, "ejecutar", original)
    c2 = entorno.hacer(IAFalsa())
    c2.arrancar()
    assert c2.correr_idea(iid)["estado"] == "terminada"
    estados = [x["estado"] for x in registro.corridas_de(c2.reg, "H0001")]
    assert estados == ["error", "ok", "ok"]                     # la colgada no cuenta como intento


def test_ensayo_no_toca_el_registro_real(entorno):
    c = entorno.hacer(IAFalsa())
    iid = estado.nueva_idea(c.con, "idea de la M001", ensayo=True)
    i = c.correr_idea(iid)
    assert i["estado"] == "terminada" and i["conjunto"] == "simulado:SIM/1Day"
    assert c.reg.execute("SELECT COUNT(*) FROM hipotesis").fetchone()[0] == 0
    assert [x["estado"] for x in registro.corridas_de(c.reg_ensayo, i["hipotesis_id"], "simulado")] == ["ok", "ok"]
    assert "ENSAYO" in entorno.avisos[-1]


def test_critica_que_afecta_marca_en_revision(entorno):
    mala = json.dumps({"revisado": REVISADO, "hallazgos": [{"archivo": "estrategia.py", "linea": 5, "que": "usa el cierre de mañana",
                                      "por_que": "x", "afecta": "afecta al resultado"}], "texto": "mal"})
    c = entorno.hacer(IAFalsa(critica_gemini=[mala], critica_openai=["ilegible", "ilegible"]))
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    c.cmd_si(["1"])
    i = c.correr_idea(iid)
    assert i["estado"] == "terminada" and i["en_revision"] == 1
    assert "EN REVISIÓN" in entorno.avisos[-1] and "usa el cierre de mañana" in entorno.avisos[-1]
    assert "ilegible" in entorno.avisos[-1]


def test_resumen_con_cifras_usa_la_plantilla(entorno):
    c = entorno.hacer(IAFalsa(resumen=["{{veredicto}}: ganó 25 % al año."]))
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    c.cmd_si(["1"])
    c.correr_idea(iid)
    r = (entorno.tmp / "ideas" / iid / "resumen.md").read_text()
    assert "25 %" not in r and "Resumen de plantilla" in r


def test_faltan_prompts(entorno):
    c = entorno.hacer(IAFalsa())
    (c.prompts / "casos.md").unlink()
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "fallo_tecnico" and "casos.md" in i["motivo"]


def test_comandos_de_telegram(entorno):
    c = entorno.hacer(IAFalsa())
    assert "Recibida como I0001" in c.cmd_idea("comprar SPY")
    assert "pasa de" in c.cmd_idea("x" * 4000)
    assert "I0001 · fichas · en_curso" in c.cmd_ideas()
    assert "Modo: normal" in c.cmd_modo([])
    assert "modo desconocido" in c.cmd_modo(["siempre"])
    assert c.cmd_si(["99"]).startswith("Uso")


# ------------------------------------------------------------------ esquemas y comprobaciones

def test_esquema_de_codigo():
    assert esquemas.codigo("```python\n" + ESTRATEGIA + "```") == ESTRATEGIA
    for malo in ("import os\n" + ESTRATEGIA, ESTRATEGIA + "\nopen('x')", "def posiciones(b):\n    return 0\n",
                 ESTRATEGIA + "\nx = ().__class__", ESTRATEGIA + "\nMEDIAS = ['2024-11-29']"):
        with pytest.raises(esquemas.FueraDeEsquema):
            esquemas.codigo("```python\n" + malo + "```")


def test_esquema_de_spec():
    esquemas.spec(json.loads(json.dumps(SPEC)), DISP)
    for cambio in ({"instrumentos": ["MES"]}, {"marco": "1Min"}, {"posicion": {"minimo": -1, "maximo": 1}},
                   {"variantes": [{"dias": 3}] * 2}, {"variantes": [{"dias": i} for i in range(4)]},
                   {"indicadores": [{"nombre": "a", "parametros": {}}] * 4},
                   {"invariantes": [{"tipo": "inventada"}]}, {"expectativa": ""}):
        with pytest.raises(esquemas.FueraDeEsquema):
            esquemas.spec(dict(json.loads(json.dumps(SPEC)), **cambio), DISP)


def test_esquema_de_casos_exige_cubrir_cada_regla():
    cs = _casos()
    assert len(esquemas.casos(json.dumps(cs), SPEC)) == 4
    solo_entrada = {"casos": [x for x in cs["casos"] if x["regla"] == "entrada:1"] * 2}
    with pytest.raises(esquemas.FueraDeEsquema, match="salida:1"):
        esquemas.casos(json.dumps(solo_entrada), SPEC)
    malo = json.loads(json.dumps(cs))
    malo["casos"][0]["esperado"][0]["fecha"] = "2021-03-06"   # sábado
    with pytest.raises(esquemas.FueraDeEsquema, match="es sábado; la sesión anterior es 2021-03-05"):
        esquemas.casos(json.dumps(malo), SPEC)


def test_invariantes_y_reglas_de_operacion():
    b = simulacion.barras_simuladas("5Min", 3, 1)
    d = np.zeros(len(b))
    d[10:20] = 1
    d[30:40] = 1
    d[50:60] = 1
    d[70:78] = 1                                             # 4 entradas y termina con posición
    inv = comprobaciones.invariantes(d, b, {"invariantes": [{"tipo": "plana_al_cierre"},
                                                            {"tipo": "max_entradas_por_sesion", "n": 3}]})
    assert {x["invariante"] for x in inv} == {"plana_al_cierre", "max_entradas_por_sesion"}
    r = comprobaciones.reglas_operacion(dict(SPEC, marco="5Min"), {0: d}, b)
    def est(regla, inicio):
        return next(x["estado"] for x in r if x["regla"] == regla and x["que"].startswith(inicio))
    assert est(9, "máximo 3 operaciones") == "no cumple" and est(8, "toda orden") == "no cumple"
    assert est(5, "efectivo") == "no cumple" and est(3, "1 %") == "no comprobado"


def test_barras_simuladas_tienen_forma_real():
    b = simulacion.barras_simuladas("5Min", 300, 2)
    assert b.inicio[0] == "2016-01-04T09:30:00-05:00" and len(set(b.fecha)) == 300
    ultimas = comprobaciones._ultimas_de_sesion(b)
    assert ultimas.sum() == 300                              # una última barra por sesión, también medias jornadas
    assert np.all(b.h >= np.maximum(b.o, b.c)) and np.all(b.l <= np.minimum(b.o, b.c))


def test_curva_diaria_de_cada_corrida(entorno):
    c = entorno.hacer(IAFalsa())
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    c.cmd_si(["1"])
    c.correr_idea(iid)
    cs = registro.corridas_de(c.reg, "H0001")
    cur = registro.leer_curva(c.reg, cs[0]["id"])
    assert len(cur["fechas"]) == 400 and cur["fechas"][0] == "2016-01-04"
    assert cur["neta"][0] == 1.0 and cur["referencia"][0] == 1.0
    assert cur["neta"][-1] == pytest.approx(1 + cs[0]["resultado"]["total"], rel=1e-5)
    assert np.all(cur["neta"] <= cur["bruta"] + 1e-6)              # los costos solo restan
    blob = c.reg.execute("SELECT length(fechas)+length(bruta)+length(neta)+length(referencia) FROM curvas"
                         " WHERE corrida_id=?", (cs[0]["id"],)).fetchone()[0]
    assert blob < 30_000 * 400 / 2265                                 # ~25-30 KB para 9 años
    with pytest.raises(sqlite3.IntegrityError):
        c.reg.execute("DELETE FROM curvas")


def test_hilo_del_coordinador_no_se_cae_y_estado_lo_dice(monkeypatch):
    """Ajuste 11 de Claude: una excepción del Coordinador no tumba el hilo, y /estado dice si está vivo."""
    import threading

    from coordinador import pasos
    from servicio import core
    s = object.__new__(core.Servicio)
    s.coord, s.coord_ciclo, s.coord_error = None, None, None
    s.parar = threading.Event()
    s.tg = SimpleNamespace(enviar=lambda t: True)
    monkeypatch.setattr(pasos, "leer_config", lambda: dict(leer_config(), activo=True))

    class Rompe:
        def arrancar(self):
            pass

        def reanudar_mes(self):
            pass

        def tick(self):
            raise RuntimeError("algo se rompió")

    monkeypatch.setattr(core.Servicio, "crear_coordinador", lambda self: Rompe())
    s.ciclo_coordinador()
    s.ciclo_coordinador()                                    # sigue vivo tras la excepción
    assert s.coord_ciclo is not None and "algo se rompió" in s.coord_error
    assert "hilo vivo" in s._texto_coordinador() and "algo se rompió" in s._texto_coordinador()
    monkeypatch.setattr(pasos, "leer_config", lambda: dict(leer_config(), activo=False))
    assert "apagado" in s._texto_coordinador()
    assert "no está activo" in s.cmd_idea_texto("/idea comprar SPY") and "no está activo" in s._cmd_coord("cmd_ideas")([])


def test_ensayo_pide_confirmar_el_gasto_y_compara_con_la_m001(tmp_path, capsys):
    from coordinador import __main__ as cli
    assert cli.main(["ensayo"]) == 2 and "--confirmo-gasto" in capsys.readouterr().out
    t = cli.texto_m001()
    assert t.startswith("## 1. Qué afirma") and "## 2." in t and "## 3." not in t
    # El código "de la IA" es el de la M001: la comparación no encuentra diferencias.
    d = tmp_path / "I0009"
    d.mkdir()
    (d / "estrategia.py").write_text((cli.RAIZ / "estrategias" / "m001_vwap_ema9.py").read_text())
    (d / "spec.json").write_text(json.dumps({"variantes": [{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}]}))
    out = cli.comparar("I0009", ejecutor=corrida.ejecutor_local, carpeta=d, sesiones=20)
    assert [p["barras_distintas"] for p in out["pares"]] == [0, 0] and out["barras"] > 1000


def test_respuesta_cortada_no_se_repite_y_queda_guardada(entorno):
    class Cortada(IAFalsa):
        def __call__(self, papel, prompt, prefijo, tarea, topes):
            r = super().__call__(papel, prompt, prefijo, tarea, topes)
            if papel == "casos":
                r.texto = '{"casos": [{"nombre": "a'
                r.uso = SimpleNamespace(salida=int(leer_config()["papeles"]["casos"]["max_salida"]))
            return r
    ia = Cortada()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "necesita_lestard" and "se cortó al llegar a max_salida" in i["motivo"]
    assert sum(l["papel"] == "casos" for l in ia.llamadas) == 1          # sin la vuelta inútil
    crudas = sorted(p.name for p in (entorno.tmp / "ideas" / iid / "respuestas").iterdir())
    assert any(n.startswith("casos-") for n in crudas) and any(n.startswith("fichas-") for n in crudas)


# ------------------------------------------------------------ formato compacto de los casos (Claude, 2026-12-02)

SPEC5 = dict(SPEC, marco="5Min")


def _caso5(sesiones, esperado=None, regla="entrada:1"):
    return {"nombre": "x", "regla": regla, "variante": 0, "sesiones": sesiones,
            "esperado": esperado or [{"sesion": 0, "barra": 0, "posicion": 0}]}


def _valida5(*casos_, **kw):
    cs = list(casos_)
    cs += [_caso5([{"fecha": "2021-03-01", "desde": "09:30", "c": [100.0] * 10, "v": 1000}], regla="salida:1")]
    cs += [_caso5([{"fecha": "2021-03-01", "desde": "09:30", "c": [100.0] * 10, "v": 1000}])] * (4 - len(cs))
    return esquemas.casos(json.dumps({"casos": cs}), SPEC5, **kw)


def test_caso_compacto_arma_barras_5min():
    caso = _caso5([{"fecha": "2021-03-01", "desde": "15:00", "c": [100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
                                                                     110, 111], "v": 500, "faltan": [3]}],
                  [{"sesion": 0, "barra": 11, "posicion": 0}])
    b = esquemas.armar_barras(caso, "5Min")
    assert len(b["c"]) == 11 and b["inicio"][0] == "2021-03-01T15:00:00-05:00"
    assert b["inicio"][3] == "2021-03-01T15:20:00-05:00"           # 15:15 falta
    assert b["inicio"][-1] == "2021-03-01T15:55:00-05:00"
    assert b["o"][0] == 100 and b["o"][3] == 102 and b["h"] == b["c"] and b["l"] == b["c"] and b["v"] == [500.0] * 11
    assert b["indices"][0][3] is None and b["indices"][0][11] == 10
    assert len(_valida5(caso)) == 4
    # horario de verano: el desfase sale de la fecha
    assert esquemas.armar_barras(_caso5([{"fecha": "2021-07-01", "desde": "10:00", "c": [1.0], "v": 1}]),
                                 "5Min")["inicio"][0].endswith("-04:00")


def test_caso_compacto_media_jornada_cierre_min():
    from coordinador import comprobaciones
    ok = _caso5([{"fecha": "2023-11-24", "desde": "12:00", "c": [100.0] * 12, "v": 1}])
    b, idx = comprobaciones.barras_de_caso(ok, "5Min")
    assert set(b.cierre_min.tolist()) == {780} and b.inicio[-1].startswith("2023-11-24T12:55")
    with pytest.raises(esquemas.FueraDeEsquema, match="13:00"):
        _valida5(_caso5([{"fecha": "2023-11-24", "desde": "12:00", "c": [100.0] * 13, "v": 1}]))


@pytest.mark.parametrize("sesion, esperado, msg", [
    ({"fecha": "2021-03-06", "desde": "09:30"}, None, "fin de semana"),
    ({"fecha": "2015-12-01", "desde": "09:30"}, None, "calendario"),
    ({"fecha": "2028-01-03", "desde": "09:30"}, None, "calendario"),
    ({"fecha": "2021-03-01", "desde": "09:32"}, None, "múltiplo de 5"),
    ({"fecha": "2021-03-01", "desde": "09:25"}, None, "09:30"),
    ({"fecha": "2021-03-01", "desde": "15:20"}, None, "pasan del cierre"),
    ({"fecha": "2021-03-01", "desde": "09:30", "h": [99.0] * 10}, None, "imposible"),
    ({"fecha": "2021-03-01", "desde": "09:30", "l": [101.0] * 10}, None, "imposible"),
    ({"fecha": "2021-03-01", "desde": "09:30"}, [{"sesion": 0, "barra": 10, "posicion": 1}], "dentro de rango"),
    ({"fecha": "2021-03-01", "desde": "09:30"}, [{"sesion": 1, "barra": 0, "posicion": 1}], "dentro de rango"),
    ({"fecha": "2021-03-01", "desde": "09:30", "faltan": [4]}, [{"sesion": 0, "barra": 4, "posicion": 1}],
     "está en faltan"),
    ({"fecha": "2021-03-01"}, None, "claves"),                       # 5Min sin desde
])
def test_caso_compacto_validaciones(sesion, esperado, msg):
    se = dict({"c": [100.0] * 10, "v": 1000}, **sesion)
    if "faltan" in se:
        se["c"] = [100.0] * 11
    with pytest.raises(esquemas.FueraDeEsquema, match=msg):
        _valida5(_caso5([se], esperado))


def test_caso_compacto_topes_de_barras():
    largo = _caso5([{"fecha": "2021-03-01", "desde": "09:30", "c": [100.0] * 78, "v": 1},
                    {"fecha": "2021-03-02", "desde": "09:30", "c": [100.0] * 3, "v": 1}])
    with pytest.raises(esquemas.FueraDeEsquema, match="entre 10 y 80"):
        _valida5(largo)
    cinco = [_caso5([{"fecha": "2021-03-01", "desde": "09:30", "c": [100.0] * 78, "v": 1}])] * 5
    with pytest.raises(esquemas.FueraDeEsquema, match="máximo es 400"):
        esquemas.casos(json.dumps({"casos": cinco + [cinco[0] | {"regla": "salida:1"}]}), SPEC5, maximo=8,
                       barras_max=80)


def test_formato_de_casos_lleva_los_topes_de_la_config():
    t = contexto.formato("casos")
    assert "{" + "barras_" not in t and "{" + "casos_" not in t
    assert "de 4 a 8 casos; cada caso, de 10 a 80 barras" in t and "400 barras entre todos" in t
    d = contexto.formato("casos", marco="1Day")
    assert "{" + "tramos_max" not in d and "como mucho hay 12 por caso" in d
    assert "de 10 a 600 barras" in d and "3000 barras entre todos" in d and "NO hay feriados" in d


def test_retomar_ensayo_sigue_desde_casos_sin_repetir_lo_pagado(entorno):
    from coordinador.__main__ import retomar
    ia = IAFalsa(casos=['{"casos": [{"nombre": "a', '{"casos": [{"nombre": "a', json.dumps(_casos())])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea de la M001", ensayo=True)
    i = c.correr_idea(iid)
    assert i["estado"] == "necesita_lestard" and i["paso"] == "casos"
    antes = [l["papel"] for l in ia.llamadas]
    i = retomar(c, iid, 0.25)
    assert i["estado"] == "terminada" and float(i["tope_extra_usd"]) == 0.25
    nuevas = [l["papel"] for l in ia.llamadas[len(antes):]]
    assert "fichas" not in nuevas and "ambiguedades" not in nuevas and nuevas[0] == "casos"
    real = estado.nueva_idea(c.con, "idea real")
    with pytest.raises(SystemExit):
        retomar(c, real, 0.25)


def test_ia_real_manda_el_esfuerzo_de_cada_papel(monkeypatch):
    from coordinador.pasos import ia_real
    vistos = []
    monkeypatch.setattr(router, "pedir", lambda tarea, prov, modelo, prompt, **kw: vistos.append((prov, modelo, kw)))
    cfg = leer_config()
    ia = ia_real(cfg)
    for papel in cfg["papeles"]:
        ia(papel, "p", "pre", f"coord:I0:{papel}", [])
    por_papel = {p: v for p, v in zip(cfg["papeles"], vistos)}
    assert por_papel["casos"][2]["esfuerzo"] == "medio" and por_papel["casos"][2]["max_salida"] == 32000
    assert por_papel["resumen"][2]["esfuerzo"] == "sin"
    for papel, (prov, modelo, kw) in por_papel.items():                     # todos válidos para su modelo
        router.razonamiento(prov, modelo, kw["esfuerzo"])


def test_respuesta_vacia_cortada_por_el_proveedor_y_resumen_guardado(entorno):
    class Pensativa(IAFalsa):
        def __call__(self, papel, prompt, prefijo, tarea, topes):
            r = super().__call__(papel, prompt, prefijo, tarea, topes)
            r.resumen_razonamiento = f"resumen de {papel}"
            if papel == "casos":
                r.texto, r.cortada = "", True
                r.uso = SimpleNamespace(salida=500)                          # bajo max_salida, pero cortada
            return r
    ia = Pensativa()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    i = c.correr_idea(iid)
    assert i["estado"] == "necesita_lestard" and "se cortó" in i["motivo"]
    assert sum(l["papel"] == "casos" for l in ia.llamadas) == 1
    d = entorno.tmp / "ideas" / iid / "respuestas"
    assert any(p.name.startswith("casos-") and p.name.endswith(".txt") for p in d.iterdir())
    assert any(p.name.startswith("fichas-") and p.name.endswith(".razonamiento.txt") for p in d.iterdir())


def test_el_ensayo_no_usa_el_tope_por_dia(entorno):
    ia = IAFalsa()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea de la M001", ensayo=True)
    c.correr_idea(iid)
    assert {t["nombre"] for t in ia.llamadas[0]["topes"]} == {f"idea {iid}"}


# ------------------------------------------------------------------ arreglos tras el ensayo (PARA_CODE 2026-12-03)

def test_spec_exige_en_palabras():
    s = {k: v for k, v in SPEC.items() if k != "en_palabras"}
    with pytest.raises(esquemas.FueraDeEsquema, match="en_palabras"):
        esquemas.spec(json.loads(json.dumps(s)), DISP)
    malo = json.loads(json.dumps(SPEC))
    malo["en_palabras"]["sale"] = "x" * 301
    with pytest.raises(esquemas.FueraDeEsquema, match="en_palabras.sale"):
        esquemas.spec(malo, DISP)
    malo["en_palabras"] = {"que_hace": "a", "entra": "b"}
    with pytest.raises(esquemas.FueraDeEsquema, match="en_palabras"):
        esquemas.spec(malo, DISP)
    assert "en_palabras" in esquemas.FORMATOS["fichas"]


def _critica(revisado, hallazgos=()):
    return json.dumps({"revisado": revisado, "hallazgos": list(hallazgos), "texto": "t"})


@pytest.mark.parametrize("revisado,hallazgos,msg", [
    (REVISADO[:1], [], "faltan"),
    (REVISADO + REVISADO[:1], [], "sin repetir"),
    ([dict(REVISADO[0], regla="precision:1"), REVISADO[1]], [], "revisado\\[0\\].regla"),
    ([dict(REVISADO[0], caso_que_la_prueba="no existe"), REVISADO[1]], [], "caso_que_la_prueba"),
    ([dict(REVISADO[0], coincide="sí"), REVISADO[1]], [], "coincide"),
    ([REVISADO[0], dict(REVISADO[1], caso_que_la_prueba=None)], [], "ningún hallazgo la cita"),
    ([REVISADO[0], dict(REVISADO[1], coincide=False)],
     [{"archivo": "estrategia.py", "linea": 9, "que": "entrada:1 usa >", "por_que": "x", "afecta": "no afecta"}],
     "ningún hallazgo la cita"),
])
def test_critica_exige_revisado(revisado, hallazgos, msg):
    nombres = {c["nombre"] for c in _casos()["casos"]}
    with pytest.raises(esquemas.FueraDeEsquema, match=msg):
        esquemas.critica(_critica(revisado, hallazgos), SPEC, nombres)


def test_critica_revisado_valido_con_hallazgo_que_lo_explica():
    nombres = {c["nombre"] for c in _casos()["casos"]}
    assert esquemas.critica(CRITICA, SPEC, nombres)["revisado"] == REVISADO
    h = {"archivo": "casos.json", "linea": None, "que": "salida:1 sin caso que la pruebe", "por_que": "x",
         "afecta": "no afecta"}
    d = esquemas.critica(_critica([REVISADO[0], dict(REVISADO[1], caso_que_la_prueba=None)], [h]), SPEC, nombres)
    assert len(d["hallazgos"]) == 1


def test_operaciones_descriptivas():
    from motor import metricas
    #           periodo: 0  1  2  3  4  5  6  7  8  9
    pos = np.array([0, 1, 1, 0, 0, 1, 0, 1, 1, 1], float)
    neto = np.array([0, .01, .02, -.001, 0, -.03, -.001, .01, .01, -.002])
    g = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
    o = metricas.operaciones(pos, neto, 10, g)
    assert o["operaciones"] == 3 and o["entradas_por_anio"] == pytest.approx(3.0)
    assert o["duracion_media_periodos"] == pytest.approx(2.0) and o["tiempo_invertido"] == pytest.approx(0.6)
    r1 = 1.01 * 1.02 * 0.999 - 1               # incluye el periodo de salida (costo)
    r2 = 0.97 * 0.999 - 1
    r3 = 1.01 * 1.01 * 0.998 - 1               # la última se liquida en el último periodo
    assert o["acierto_por_operacion"] == pytest.approx(2 / 3)
    assert o["ganancia_media"] == pytest.approx((r1 + r3) / 2) and o["perdida_media"] == pytest.approx(r2)
    assert o["factor_beneficio"] == pytest.approx((r1 + r3) / -r2)
    assert o["sesiones_con_mas_de_3_entradas"] == 0.0
    assert metricas.operaciones(pos, neto, 10)["sesiones_con_mas_de_3_entradas"] is None
    v = metricas.operaciones(np.zeros(5), np.zeros(5), 10)
    assert v["operaciones"] == 0 and v["acierto_por_operacion"] is None and v["factor_beneficio"] is None


def test_frases_cubren_cada_motivo_y_criterio():
    from coordinador import pasos
    from motor import veredicto
    fr = pasos.leer_frases()
    for m in ("mira el futuro", "DSR 0.000 < 0.5", "Sharpe neto <= 0", "pierde con los costos estimados",
              "P(mejor que comprar y mantener) 0.00 < 0.4"):
        assert pasos._clave_motivo(m) in fr["no_pasa"]
    inf = {"truncamiento": {"pasa": True}, "resumen": {"periodos": 2000, "anios": 8.0,
           "sharpe": {"valor": 0.1, "ic95": [-0.5, 0.7]}}, "costos": {"costo_equilibrio": 0.01},
           "frente_a_comprar_y_mantener": {"p_mejor": 0.5}, "colas": {"asimetria": 0, "curtosis": 3}}
    criterios = [c["criterio"] for c in veredicto.evaluar(inf, n_intentos=1, sd_sharpes=None, costo_unidad=1e-4)["criterios"]]
    assert set(criterios) <= set(fr["falta_para_pasar"])
    for frase in list(fr["no_pasa"].values()) + list(fr["falta_para_pasar"].values()) + [fr["pasa"]]:
        assert not any(ch.isdigit() for ch in frase) and "DSR" not in frase and "p_mejor" not in frase


def test_resumen_recibe_que_se_probo_y_marcadores_legibles(entorno):
    resumen = ("{{veredicto}}\n{{que_hace}} En {{instrumento}}, {{marco}}. Se probó: {{variantes}}. {{motivos}}. Rindió {{anual_compuesto}} al año; tener el "
               "fondo, {{anual_referencia}}. Peor caída {{caida_maxima}} frente a {{caida_referencia}}. {{intentos_frase}}.")
    ia = IAFalsa(resumen=[resumen])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    assert "Qué hace: Compra SPY cuando" in entorno.avisos[-1] and "Entra: Cuando el cierre supera" in entorno.avisos[-1]
    c.cmd_si(["1"])
    c.correr_idea(iid)
    p = [x["prompt"] for x in ia.llamadas if x["papel"] == "resumen"][0]
    assert 'nombre="que_se_probo"' in p and "Compra SPY cuando" in p
    assert "para_pasa" in p and "condiciones_de_no_pasa" in p and "entradas_por_anio" in p
    r = (entorno.tmp / "ideas" / iid / "resumen.md").read_text()
    assert "{{" not in r and "2 variantes: A, con dias = 3 (" in r and "B, con dias = 5" in r
    assert re.search(r"\. [A-ZÁÉÍÓÚ][^.]*\. Rindió", r)          # motivos: mayúscula y un solo punto
    assert "En SPY, velas diarias." in r
    assert r.startswith("No pasa\n") or r.startswith("Más datos\n") or r.startswith("Pasa\n")
    assert "{\"dias\"" not in r and "DSR" not in r and "En este conjunto de datos van" in r and ".." not in r
    assert "Informe completo: datos/hipotesis/H0001/" in entorno.avisos[-1]
    assert re.search(r"tener el fondo, [+-]\d+\.\d%\.", r)


def test_reducido_marca_datos_simulados():
    from coordinador.pasos import reducir
    assert reducir({"datos": {"fuente": "simulado"}, "corridas": []})["nota"].startswith("datos simulados")
    assert "nota" not in reducir({"datos": {"fuente": "lab_velas"}, "corridas": []})


def test_comprobar_mensajes_repite_solo_fichas_criticas_y_resumen(entorno):
    from coordinador.__main__ import comprobar_mensajes
    viejo = dict(SPEC)
    viejo.pop("en_palabras")
    ia = IAFalsa()
    c = entorno.hacer(ia)
    base = estado.nueva_idea(c.con, "idea de la M001", ensayo=True)
    assert c.correr_idea(base)["estado"] == "terminada"
    (entorno.tmp / "ideas" / base / "spec.json").write_text(json.dumps(viejo))     # como la del ensayo real
    antes = len(ia.llamadas)
    out = comprobar_mensajes(c, base)
    papeles = [x["papel"] for x in ia.llamadas[antes:]]
    assert out["estado"] == "terminada" and out["id"] != base
    assert papeles == ["fichas", "critica_openai", "critica_gemini", "resumen"]
    nueva = json.loads((entorno.tmp / "ideas" / out["id"] / "spec.json").read_text())
    assert nueva["en_palabras"] == SPEC["en_palabras"] and nueva["reglas"] == viejo["reglas"]
    assert "Qué hace: Compra SPY" in out["asi_la_entendi_usada"]
    assert (entorno.tmp / "ideas" / out["id"] / "casos.json").read_text() == \
        (entorno.tmp / "ideas" / base / "casos.json").read_text()


def test_resumen_solo_marcadores_ofrecidos():
    for m in ("sharpe_neto", "dsr", "pbo", "costo_equilibrio_pb", "sharpe_walk_forward", "entra", "sale"):
        assert "{{" + m + "}}" not in esquemas.FORMATOS["resumen"]
        with pytest.raises(esquemas.FueraDeEsquema, match="desconocidos"):
            esquemas.resumen("{{veredicto}} y {{" + m + "}}.")
    assert "{{que_hace}}" in esquemas.FORMATOS["resumen"] and "1100" in esquemas.FORMATOS["resumen"]


def test_rellenar_quita_la_frase_de_un_marcador_vacio():
    from coordinador.pasos import rellenar
    t = "{{veredicto}}\nRindió {{anual_compuesto}} al año. El fondo rindió {{anual_referencia}}. {{intentos_frase}}."
    r = rellenar(t, {"veredicto": "No pasa", "anual_compuesto": "-11.6%", "anual_referencia": "—",
                     "intentos_frase": "Es el primer intento."})
    assert r == "No pasa\nRindió -11.6% al año. Es el primer intento."
    from coordinador.pasos import _frase
    assert _frase("lo más probable es x") == "Lo más probable es x." and _frase("—") == "—"


def test_resumen_largo_pide_acortar_una_vez(entorno):
    largo = "{{veredicto}}\n" + "Esta frase es larga y no dice nada nuevo. " * 28
    ia = IAFalsa(resumen=[largo, RESUMEN])
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    c.cmd_si(["1"])
    c.correr_idea(iid)
    ps = [x["prompt"] for x in ia.llamadas if x["papel"] == "resumen"]
    assert len(ps) == 2 and "acórtalo" in ps[1]
    assert "Resumen de plantilla" not in (entorno.tmp / "ideas" / iid / "resumen.md").read_text()


def test_cuenta_criticas_por_idea(entorno):
    from coordinador.__main__ import cuenta_criticas
    mala = json.dumps({"revisado": REVISADO, "hallazgos": [{"archivo": "estrategia.py", "linea": 5, "que": "x",
                                                         "por_que": "y", "afecta": "afecta al resultado"}], "texto": "t"})
    vacia = json.dumps({"revisado": REVISADO, "hallazgos": [], "texto": "bien"})
    c = entorno.hacer(IAFalsa(critica_openai=[mala], critica_gemini=[vacia]))
    iid = estado.nueva_idea(c.con, "idea")
    c.correr_idea(iid)
    c.cmd_si(["1"])
    c.correr_idea(iid)
    out = cuenta_criticas(c.con, entorno.tmp / "ideas")
    assert out["reales"][iid]["openai"] == {"afecta": 1, "no_afecta": 0, "ilegible": False}
    assert out["total_reales"]["gemini"] == {"ideas": 1, "afecta": 0, "no_afecta": 0, "sin_hallazgos": 1, "ilegible": 0}


# ------------------------------------------------------------------ casos diarios por tramos (PARA_CODE 2026-12-03 21:00)

MOMENTUM = """import numpy as np


def posiciones(barras, params):
    f = [str(x)[:10] for x in barras.fecha]
    c = np.asarray(barras.c, dtype=float)
    w = np.zeros(len(c))
    ultimo = {}                          # cierre de la última sesión de cada mes ya terminado
    pos = 0.0
    for i in range(len(c)):
        mes = f[i][:7]
        if i == 0 or f[i - 1][:7] != mes:
            if i > 0:
                ultimo[f[i - 1][:7]] = c[i - 1]
            a, m = int(mes[:4]), int(mes[5:])
            k = a * 12 + m - 1
            fin = f"{(k - 2) // 12}-{(k - 2) % 12 + 1:02d}"
            ini = f"{(k - 14) // 12}-{(k - 14) % 12 + 1:02d}"
            pos = 1.0 if ini in ultimo and fin in ultimo and ultimo[fin] / ultimo[ini] - 1 > 0 else 0.0
        w[i] = pos
    return w
"""
SPEC_M = dict(SPEC, titulo="Momentum 12-2 mensual", indicadores=[],
              reglas={"entrada": ["Al cierre de la primera sesión del mes, 1 si el retorno 12-2 es > 0."],
                      "salida": ["Al cierre de la primera sesión del mes, 0 si el retorno 12-2 es <= 0."],
                      "precisiones": []}, variantes=[{"meses": 12}])


def _caso_m(**kw):
    c = {"nombre": "sube en enero de 2020", "regla": "entrada:1", "variante": 0,
         "desde": "2019-01-01", "hasta": "2020-04-30", "c": [["2019-01-01", 100], ["2020-01-02", 110]],
         "esperado": [{"fecha": "2020-02-03", "posicion": 0}, {"fecha": "2020-03-02", "posicion": 1},
                      {"fecha": "2020-03-31", "posicion": 1}, {"fecha": "2020-04-01", "posicion": 1}]}
    c.update(kw)
    return c


def test_caso_diario_arma_barras_por_tramos():
    b = esquemas.armar_diario(_caso_m())
    assert b["fechas"][0] == "2019-01-01" and b["fechas"][-1] == "2020-04-30"
    assert len(b["c"]) == 348 and all(x < "2020-05" for x in b["fechas"])
    assert "2019-01-05" not in b["fechas"] and "2019-01-04" in b["fechas"]          # sin fines de semana
    i = b["fechas"].index("2020-01-02")
    assert b["c"][i - 1] == 100 and b["c"][i] == 110 and b["o"][i] == 100 and b["o"][0] == 100
    assert b["h"] == b["c"] and b["l"] == b["c"] and set(b["v"]) == {1000.0}
    assert b["inicio"][0] == "2019-01-01T00:00:00-05:00"
    x, esp = comprobaciones.barras_de_caso(_caso_m(), "1Day")
    assert set(x.cierre_min.tolist()) == {960} and [str(x.fecha[k]) for k, _, _ in esp][1] == "2020-03-02"


def test_caso_de_retorno_de_12_meses_da_senal():
    assert comprobaciones.correr_casos(MOMENTUM, SPEC_M, [_caso_m()], corrida.ejecutor_local) == []
    mal = _caso_m(esperado=[{"fecha": "2020-03-02", "posicion": 0}])
    f = comprobaciones.correr_casos(MOMENTUM, SPEC_M, [mal], corrida.ejecutor_local)
    assert f and f[0]["fecha"] == "2020-03-02" and f[0]["obtenido"] == 1.0


def _valida_m(*casos_, **kw):
    cs = list(casos_) + [_caso_m(regla="salida:1"), _caso_m()]
    cs += [_caso_m()] * (4 - len(cs))
    return esquemas.casos(json.dumps({"casos": cs}), SPEC_M, **kw)


@pytest.mark.parametrize("cambio, msg", [
    ({"desde": "2015-12-01"}, "fuera de 2016 a 2027"),
    ({"hasta": "2028-01-03"}, "fuera de 2016 a 2027"),
    ({"desde": "2020-05-01"}, "anterior a hasta"),
    ({"desde": "2019-01-01", "c": [["2019-02-01", 100]]}, "primer tramo"),
    ({"c": [["2019-01-01", 100], ["2018-12-01", 110]]}, "en orden"),
    ({"c": [["2019-01-01", 100], ["2020-06-01", 110]]}, "posterior a hasta"),
    ({"c": [["2019-01-01", 0]]}, "> 0"),
    ({"c": [["2019-01-01", 100, 3]]}, "fecha, cierre"),
    ({"c": [[f"2019-{m:02d}-01", 100] for m in range(1, 13)] + [["2020-01-02", 110]]}, "lista de 1 a 12"),
    ({"v": -1}, "v: un número"),
    ({"esperado": [{"fecha": "2020-03-01", "posicion": 1}]},
     "2020-03-01 es domingo; la primera sesión de ese mes es 2020-03-02"),
    ({"esperado": [{"fecha": "2019-06-30", "posicion": 1}]},
     "la última sesión de ese mes es 2019-06-28 y la primera del mes siguiente es 2019-07-01"),
    ({"esperado": [{"fecha": "2020-05-04", "posicion": 1}]}, "fuera de desde..hasta"),
    ({"esperado": [{"fecha": "2020-03-02", "posicion": 1}] * 2}, "repetida"),
    ({"esperado": [{"sesion": 0, "barra": 1, "posicion": 1}]}, "fecha, posicion"),
    ({"sesiones": []}, "claves"),
])
def test_caso_diario_validaciones(cambio, msg):
    with pytest.raises(esquemas.FueraDeEsquema, match=re.escape(msg)):
        _valida_m(_caso_m(**cambio))


def test_caso_diario_topes_de_barras():
    assert len(_valida_m()) == 4
    largo = _caso_m(desde="2016-01-04", hasta="2018-12-31", c=[["2016-01-04", 100]],
                    esperado=[{"fecha": "2018-12-31", "posicion": 0}])
    with pytest.raises(esquemas.FueraDeEsquema, match="entre 10 y 600"):
        _valida_m(largo)
    with pytest.raises(esquemas.FueraDeEsquema, match="máximo es 1000"):
        _valida_m(diario={"barras_max": 600, "barras_total": 1000, "tramos_max": 12})
    corto = _caso_m(desde="2020-04-27", hasta="2020-04-30", c=[["2020-04-27", 100]],
                    esperado=[{"fecha": "2020-04-28", "posicion": 0}])
    with pytest.raises(esquemas.FueraDeEsquema, match="entre 10 y 600"):
        _valida_m(corto)


# ------------------------------------------------------------------ idea original y cambios primero (PARA_CODE 2026-12-03 21:15)

def test_ambiguedades_y_criticas_reciben_la_idea_y_el_resumen_no_las_criticas(entorno):
    ia = IAFalsa()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "TEXTO ORIGINAL DE LA IDEA con su ejemplo")
    c.correr_idea(iid)
    aviso = [a for a in entorno.avisos if "así entendí" in a][-1]
    assert aviso.index("Ojo, cambié esto frente a tu texto:") < aviso.index("Qué hace:")
    assert aviso.index("Pasé de MES a SPY") < aviso.index("Qué hace:") and "velas diarias" in aviso
    c.cmd_si(["1"])
    c.correr_idea(iid)
    for papel in ("ambiguedades", "critica_openai", "critica_gemini"):
        p = [x["prompt"] for x in ia.llamadas if x["papel"] == papel][0]
        assert '<datos nombre="idea">\nTEXTO ORIGINAL DE LA IDEA' in p
        assert p.index('nombre="idea"') < p.index('nombre="hipotesis')
    r = [x["prompt"] for x in ia.llamadas if x["papel"] == "resumen"][0]
    assert 'nombre="en_revision"' not in r and 'nombre="hallazgos_que_afectan"' not in r


def test_asi_la_entendi_sin_cambios():
    from coordinador.pasos import Coordinador
    t = Coordinador._entendida(None, dict(SPEC, cambios=[]))
    assert "Ojo" not in t and t.endswith("Cambios frente a tu texto: ninguno")


def test_ensayo_hasta_ambiguedades(entorno):
    from coordinador.__main__ import hasta_paso
    ia = IAFalsa()
    c = entorno.hacer(ia)
    iid = estado.nueva_idea(c.con, "idea", ensayo=True)
    i = hasta_paso(c, iid, "ambiguedades")
    assert [x["papel"] for x in ia.llamadas] == ["fichas", "ambiguedades"]
    assert i["estado"] == "necesita_lestard" and i["paso"] == "aprobacion"
