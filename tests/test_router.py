import pytest

from llm import gasto, precios, router
from llm.precios import Uso

PRESUPUESTO = {"topes": {"anthropic": 30.0, "openai": 20.0, "gemini": 15.0},
               "reserva": 10.0, "avisos": [80, 100]}
SEC = {"ANTHROPIC_API_KEY": "a", "OPENAI_API_KEY": "o", "GEMINI_API_KEY": "g"}


def _precios_aprobados():
    t = precios.leer()
    for ms in t["modelos"].values():
        for p in ms.values():
            p["estado"] = "aprobado"
    return t


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    conn = gasto.abrir(tmp_path / "r.db")
    usos = {}

    def falso(prov):
        def llamar(llave, modelo, prompt, prefijo, max_salida, extra):
            assert llave == SEC[router.LLAVE[prov]]
            return "respuesta", usos.get(prov, Uso(entrada=5000, cache_lectura=15000, salida=2000))
        return llamar
    for prov in router.PROVEEDORES:
        monkeypatch.setitem(router.LLAMADORES, prov, falso(prov))
    kw = dict(db=conn, tabla_precios=_precios_aprobados(), presupuesto=PRESUPUESTO, sec=SEC)
    return conn, usos, kw


@pytest.mark.parametrize("prov,modelo,esperado", [
    ("anthropic", "claude-haiku-5-5", 0.00165), ("anthropic", "claude-opus-5-5", 0.063),
    ("openai", "gpt-6-luna", 0.00165), ("openai", "gpt-6.2-sol", 0.0315),
    ("gemini", "gemini-3.1-flash-lite", 0.004625), ("gemini", "gemini-4-carbon", 0.063)])
def test_costo_cuadra_con_precios_yaml(entorno, prov, modelo, esperado):
    conn, _, kw = entorno
    r = router.pedir("prueba", prov, modelo, "hola", prefijo_fijo="fijo", **kw)
    assert r.costo_usd == pytest.approx(esperado)
    fila = conn.execute("SELECT estado, costo_usd, tokens_cache_lectura FROM llamadas WHERE id=?",
                        (r.id_llamada,)).fetchone()
    assert fila == ("ok", pytest.approx(esperado), 15000)
    assert r.costo_estimado_usd >= r.costo_usd


def test_tope_bloquea_antes_de_llamar(entorno, monkeypatch):
    conn, _, kw = entorno
    conn.execute("INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado, costo_usd) "
                 "VALUES ('x', ?, 'openai', 'm', 't', 'ok', 19.999)", (gasto.mes_ny(),))
    conn.commit()
    llamado = []
    monkeypatch.setitem(router.LLAMADORES, "openai", lambda *a: llamado.append(1))
    with pytest.raises(router.TopeAlcanzado):
        router.pedir("prueba", "openai", "gpt-6.2-sol", "hola", max_salida=2000, **kw)
    assert llamado == []
    (estado,) = conn.execute("SELECT estado FROM llamadas ORDER BY id DESC LIMIT 1").fetchone()
    assert estado == "bloqueada"
    # otro proveedor no se ve afectado
    router.pedir("prueba", "gemini", "gemini-3.1-flash-lite", "hola", **kw)


def test_estimado_cuenta_mientras_esta_en_curso(entorno):
    conn, _, kw = entorno
    mes = gasto.mes_ny()
    id1 = router._reservar(conn, "t", "anthropic", "m", 29.0, False, PRESUPUESTO)
    assert gasto.gasto_mes(conn, mes)["anthropic"] == pytest.approx(29.0)
    with pytest.raises(router.TopeAlcanzado):  # la segunda en paralelo no cabe
        router._reservar(conn, "t", "anthropic", "m", 2.0, False, PRESUPUESTO)
    router._cerrar_llamada(conn, id1, "ok", Uso(salida=10), 0.5, None)
    assert gasto.gasto_mes(conn, mes)["anthropic"] == pytest.approx(0.5)


def test_error_del_proveedor_no_cobra(entorno, monkeypatch):
    conn, _, kw = entorno

    def falla(*a):
        raise RuntimeError("caído")
    monkeypatch.setitem(router.LLAMADORES, "anthropic", falla)
    with pytest.raises(router.ErrorProveedor):
        router.pedir("prueba", "anthropic", "claude-haiku-5-5", "hola", **kw)
    assert conn.execute("SELECT estado, costo_usd FROM llamadas").fetchone() == ("error", 0.0)


def test_modelo_no_aprobado_no_sale(entorno):
    _, _, kw = entorno
    kw["tabla_precios"] = precios.leer()   # en el repo, opus/astra/carbon siguen en 'propuesto'
    for prov, modelo in (("anthropic", "claude-opus-5-5"), ("openai", "gpt-6.2-astra"),
                         ("gemini", "gemini-4-carbon")):
        with pytest.raises(ValueError, match="no está aprobado"):
            router.pedir("prueba", prov, modelo, "hola", **kw)


def test_reserva_solo_con_lo_habilitado(entorno):
    conn, _, kw = entorno
    mes = gasto.mes_ny()
    with pytest.raises(router.TopeAlcanzado):   # sin /reserva no hay nada habilitado
        router.pedir("prueba", "openai", "gpt-6-luna", "hola", usar_reserva=True, **kw)
    gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "openai", 1.0, "telegram")
    router.pedir("prueba", "openai", "gpt-6-luna", "hola", usar_reserva=True, **kw)
    assert gasto.gasto_mes(conn, mes) == {}
    assert gasto.reserva_usada(conn, mes, "openai") == pytest.approx(0.00165)
    with pytest.raises(router.TopeAlcanzado):   # lo habilitado para openai no sirve para gemini
        router.pedir("prueba", "gemini", "gemini-3.1-flash-lite", "hola", usar_reserva=True, **kw)


def test_reserva_no_pasa_de_10_al_mes(entorno):
    conn, _, _ = entorno
    mes = gasto.mes_ny()
    assert gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "openai", 6, "telegram") == pytest.approx(4)
    with pytest.raises(ValueError, match="quedan"):
        gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "anthropic", 4.01, "telegram")
    gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "anthropic", 4, "telegram")
    for malo in (0, -1, 11):
        with pytest.raises(ValueError):
            gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "gemini", malo, "telegram")
    with pytest.raises(ValueError):
        gasto.habilitar_reserva(conn, PRESUPUESTO, mes, "webull", 1, "telegram")
    texto = gasto.texto_gasto(conn, PRESUPUESTO, mes)
    assert "habilitada $10.00 de $10" in texto


def test_modelo_que_desaparece_queda_bloqueado(entorno):
    conn, _, kw = entorno
    disp = {"anthropic": {"claude-haiku-5-5"}, "openai": None,
            "gemini": {"gemini-3.1-flash-lite", "gemini-4-hydrogen"}}
    nuevos = router.revisar_modelos(conn, kw["tabla_precios"], disp)
    assert "anthropic/claude-sonnet-5-5" in nuevos
    assert not any(n.startswith("openai/") for n in nuevos)   # no se pudo listar: no se toca
    with pytest.raises(ValueError, match="bloqueado"):
        router.pedir("prueba", "anthropic", "claude-sonnet-5-5", "hola", **kw)
    assert router.revisar_modelos(conn, kw["tabla_precios"], disp) == []   # avisa una sola vez
    disp["anthropic"].add("claude-sonnet-5-5")
    router.revisar_modelos(conn, kw["tabla_precios"], disp)
    router.pedir("prueba", "anthropic", "claude-sonnet-5-5", "hola", **kw)


def test_precios_del_repo_aprobados_segun_F1_04():
    t = precios.leer()["modelos"]
    aprobados = {m for ms in t.values() for m, p in ms.items() if p["estado"] == "aprobado"}
    assert aprobados == {"claude-haiku-5-5", "claude-sonnet-5-5", "gpt-6-luna", "gpt-6.2-sol",
                         "gemini-3.1-flash-lite", "gemini-4-hydrogen"}


def test_sin_llave_no_sale(entorno):
    _, _, kw = entorno
    kw["sec"] = {}
    with pytest.raises(router.ErrorProveedor, match="falta"):
        router.pedir("prueba", "gemini", "gemini-4-carbon", "hola", **kw)


def test_lotes_quedan_para_fase_4():
    with pytest.raises(NotImplementedError):
        router.pedir_lote()


def test_cota_cubre_la_prueba_real_del_29_nov():
    """Caso medido: prefijo de 16 359 caracteres + prompt corto. Claude usó 6 678 tokens de entrada
    (todos escritos en caché) y 4 de salida. La cota previa debe ser >= el costo real."""
    p = precios.precio(precios.leer(), "anthropic", "claude-sonnet-5-5")
    tokens_estimados = (16359 + len("Responde solo: ok")) // router.CARACTERES_POR_TOKEN + 50
    cota = precios.costo_maximo(p, tokens_estimados, 200)
    real = precios.costo(p, Uso(entrada=14, cache_escritura=6664, salida=4))
    assert real == pytest.approx(0.016728, abs=1e-6)
    assert cota >= real


def test_topes_extra_por_idea_y_por_dia(entorno, monkeypatch):
    """F4-01: tope propio por grupo de tareas, en la misma transacción que el del mes."""
    conn, _, kw = entorno
    conn.execute("INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado, costo_usd) "
                 "VALUES ('2026-12-02T10:00:00+00:00', ?, 'openai', 'm', 'coord:I0001:fichas:1', 'ok', 0.95)",
                 (gasto.mes_ny(),))
    conn.execute("INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado, costo_usd) "
                 "VALUES ('2026-12-01T10:00:00+00:00', ?, 'openai', 'm', 'coord:I0002:fichas:1', 'ok', 2.5)",
                 (gasto.mes_ny(),))
    conn.commit()
    llamado = []
    monkeypatch.setitem(router.LLAMADORES, "openai", lambda *a: llamado.append(1))
    idea = {"nombre": "idea I0001", "prefijo": "coord:I0001:", "tope": 1.0}
    with pytest.raises(router.TopeTarea) as e:
        router.pedir("coord:I0001:codigo:1", "openai", "gpt-6.2-sol", "x" * 2000, max_salida=8000,
                     topes_extra=[idea], **kw)
    assert e.value.nombre == "idea I0001" and llamado == []
    assert isinstance(e.value, router.TopeAlcanzado)
    # Otra idea cabe; el tope del día solo cuenta desde `desde_utc` (la de ayer no suma).
    dia = {"nombre": "día", "prefijo": "coord:", "tope": 3.0, "desde_utc": "2026-12-02T05:00:00+00:00"}
    monkeypatch.setitem(router.LLAMADORES, "openai", lambda *a: ("ok", Uso(entrada=10, salida=10)))
    router.pedir("coord:I0003:fichas:1", "openai", "gpt-6.2-sol", "hola", max_salida=100,
                 topes_extra=[{"nombre": "idea I0003", "prefijo": "coord:I0003:", "tope": 1.0}, dia], **kw)
    dia["tope"] = 0.96
    with pytest.raises(router.TopeTarea) as e:
        router.pedir("coord:I0003:fichas:2", "openai", "gpt-6.2-sol", "hola", max_salida=2000,
                     topes_extra=[dia], **kw)
    assert e.value.nombre == "día"


# ------------------------------------------------ razonamiento por papel (F4-01, 2026-12-02)

def test_razonamiento_por_proveedor():
    assert router.razonamiento("anthropic", "claude-sonnet-5-5", "medio") == {
        "output_config": {"effort": "medium"}, "thinking": {"type": "adaptive", "display": "summarized"}}
    assert router.razonamiento("openai", "gpt-6.2-sol", "medio") == {"reasoning": {"effort": "medium"}}
    assert router.razonamiento("gemini", "gemini-4-hydrogen", "bajo") == {
        "thinking_config": {"thinking_level": "LOW", "include_thoughts": True}}
    assert router.razonamiento("anthropic", "claude-haiku-5-5", "sin") == {
        "output_config": {"effort": "low"}, "thinking": {"type": "disabled"}}
    assert router.razonamiento("openai", "gpt-6.2-sol", None) == {}
    with pytest.raises(ValueError, match="no está documentado"):
        router.razonamiento("anthropic", "claude-sonnet-5-5", "sin")       # en Sonnet 5.5 sería un 400
    with pytest.raises(ValueError, match="desconocido"):
        router.razonamiento("openai", "gpt-6.2-sol", "máximo")


def test_registra_razonamiento_stop_y_segundos(entorno, monkeypatch):
    conn, _, kw = entorno
    vistos = {}

    def llamar(llave, modelo, prompt, prefijo, max_salida, extra):
        vistos.update(extra)
        return "", Uso(entrada=100, salida=32000, razonamiento=32000), {"stop_reason": "max_tokens",
                                                                       "resumen": "pensé en el VWAP"}
    monkeypatch.setitem(router.LLAMADORES, "anthropic", llamar)
    r = router.pedir("t", "anthropic", "claude-sonnet-5-5", "hola", max_salida=32000, esfuerzo="medio", **kw)
    assert vistos["output_config"] == {"effort": "medium"}
    assert r.cortada and r.stop_reason == "max_tokens" and r.resumen_razonamiento == "pensé en el VWAP"
    fila = conn.execute("SELECT tokens_salida, tokens_razonamiento, stop_reason, segundos FROM llamadas "
                        "WHERE id=?", (r.id_llamada,)).fetchone()
    assert fila[:3] == (32000, 32000, "max_tokens") and fila[3] is not None and fila[3] >= 0
    # las respuestas viejas de dos valores siguen valiendo (sin razonamiento conocido)
    r2 = router.pedir("t", "openai", "gpt-6.2-sol", "hola", **kw)
    assert not r2.cortada and r2.stop_reason is None
    assert conn.execute("SELECT tokens_razonamiento FROM llamadas WHERE id=?", (r2.id_llamada,)).fetchone() == (None,)


@pytest.mark.parametrize("stop, cortada", [("max_tokens", True), ("incomplete:max_output_tokens", True),
                                          ("MAX_TOKENS", True), ("end_turn", False), ("completed", False),
                                          ("STOP", False)])
def test_cortada_segun_cada_proveedor(entorno, monkeypatch, stop, cortada):
    _, _, kw = entorno
    monkeypatch.setitem(router.LLAMADORES, "gemini",
                        lambda *a: ("x", Uso(entrada=1, salida=1), {"stop_reason": stop}))
    assert router.pedir("t", "gemini", "gemini-4-hydrogen", "hola", **kw).cortada is cortada


def test_base_vieja_recibe_las_columnas_nuevas(tmp_path):
    import sqlite3
    ruta = tmp_path / "vieja.db"
    c = sqlite3.connect(ruta)
    c.execute("CREATE TABLE llamadas (id INTEGER PRIMARY KEY, ts_utc TEXT NOT NULL, mes_ny TEXT NOT NULL, "
              "proveedor TEXT NOT NULL, modelo TEXT NOT NULL, tarea TEXT NOT NULL, estado TEXT NOT NULL, "
              "tokens_entrada INTEGER NOT NULL DEFAULT 0, tokens_salida INTEGER NOT NULL DEFAULT 0, "
              "tokens_cache_lectura INTEGER NOT NULL DEFAULT 0, tokens_cache_escritura INTEGER NOT NULL DEFAULT 0, "
              "costo_estimado_usd REAL, costo_usd REAL NOT NULL DEFAULT 0, usa_reserva INTEGER NOT NULL DEFAULT 0, "
              "detalle TEXT)")
    c.execute("INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado) VALUES ('x','2026-12','a','m','t','ok')")
    c.commit()
    c.close()
    conn = gasto.abrir(ruta)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(llamadas)")}
    assert {"tokens_razonamiento", "stop_reason", "segundos"} <= cols
    assert conn.execute("SELECT COUNT(*) FROM llamadas").fetchone() == (1,)
    gasto.abrir(ruta).close()                                              # dos veces no falla
