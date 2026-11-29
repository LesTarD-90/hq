from datetime import datetime, timezone

from llm import gasto

PRESUPUESTO = {"topes": {"anthropic": 30.0, "openai": 20.0, "gemini": 15.0},
               "reserva": 10.0, "avisos": [80, 100]}


def _llamada(conn, proveedor, costo, mes="2026-11", reserva=0):
    conn.execute("INSERT INTO llamadas (ts_utc, mes_ny, proveedor, modelo, tarea, estado, costo_usd, "
                 "usa_reserva) VALUES ('2026-11-29T00:00:00Z', ?, ?, 'm', 'prueba', 'ok', ?, ?)",
                 (mes, proveedor, costo, reserva))
    conn.commit()


def test_presupuesto_del_repo():
    p = gasto.leer_presupuesto()
    assert p["topes"] == {"anthropic": 25.0, "openai": 15.0, "gemini": 12.0}   # F1-05: $60 en total
    assert p["reserva"] == 8.0 and p["avisos"] == [80, 100]


def test_mes_de_nueva_york():
    # 1 de dic 03:00 UTC = 30 de nov 22:00 en Nueva York
    assert gasto.mes_ny(datetime(2026, 12, 1, 3, 0, tzinfo=timezone.utc)) == "2026-11"
    assert gasto.mes_ny(datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)) == "2026-12"


def test_aviso_80_sale_una_sola_vez_por_mes(tmp_path):
    conn = gasto.abrir(tmp_path / "r.db")
    _llamada(conn, "openai", 15.0)
    assert gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11") == []
    _llamada(conn, "openai", 1.0)  # 16 de 20 = 80 %
    avisos = gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11")
    assert [(a["proveedor"], a["umbral"]) for a in avisos] == [("openai", 80)]
    _llamada(conn, "openai", 0.5)
    assert gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11") == []
    _llamada(conn, "openai", 3.5)  # 20 = 100 %
    assert [a["umbral"] for a in gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11")] == [100]
    # mes nuevo: se puede volver a avisar
    _llamada(conn, "openai", 17.0, mes="2026-12")
    assert [a["umbral"] for a in gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-12")] == [80]


def test_reserva_no_cuenta_para_el_tope(tmp_path):
    conn = gasto.abrir(tmp_path / "r.db")
    _llamada(conn, "gemini", 14.0, reserva=1)
    assert gasto.gasto_mes(conn, "2026-11") == {}
    assert gasto.reserva_usada(conn, "2026-11") == 14.0
    assert gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11") == []
    assert "usada $14.0000" in gasto.texto_gasto(conn, PRESUPUESTO, "2026-11")


def test_wal(tmp_path):
    conn = gasto.abrir(tmp_path / "r.db")
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"


def test_aviso_no_enviado_se_reintenta(tmp_path):
    conn = gasto.abrir(tmp_path / "r.db")
    _llamada(conn, "anthropic", 24.0)  # 80 % de 30
    (a,) = gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11")
    gasto.desmarcar_aviso(conn, a)  # Telegram falló
    assert [x["umbral"] for x in gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11")] == [80]
    assert gasto.avisos_pendientes(conn, PRESUPUESTO, "2026-11") == []
