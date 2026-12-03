"""F3-10: el lector de Schwab solo toca precios, no filtra secretos y respeta el tramo reservado."""
import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import numpy as np
import pytest

from fuentes import schwab
from motor import datos

RAIZ = Path(__file__).resolve().parent.parent
PROHIBIDO = re.compile(r"trader/|/accounts|/orders|accountNumbers", re.IGNORECASE)
LLAVE, SECRETO = "LLAVE-FALSA-123", "SECRETO-FALSO-456"


def test_ningun_codigo_toca_cuentas_ni_ordenes():
    hallazgos = []
    for p in RAIZ.rglob("*.py"):
        if any(x in p.parts for x in ("venv", ".git", "tests")):
            continue
        for n, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if PROHIBIDO.search(linea):
                hallazgos.append(f"{p.relative_to(RAIZ)}:{n}")
    assert hallazgos == []


def test_lista_blanca_de_tres_urls():
    assert schwab.PERMITIDAS == {
        "https://api.schwabapi.com/v1/oauth/authorize",
        "https://api.schwabapi.com/v1/oauth/token",
        "https://api.schwabapi.com/marketdata/v1/pricehistory",
    }
    for otra in ("https://api.schwabapi.com/trader/v1/accounts", "https://api.schwabapi.com/marketdata/v1/quotes",
                 "https://api.schwabapi.com/v1/oauth/token/", "http://api.schwabapi.com/v1/oauth/token"):
        with pytest.raises(schwab.ErrorSchwab):
            schwab._comprobar_url(otra)


@pytest.fixture
def entorno(tmp_path):
    sec = tmp_path / "secrets"
    sec.mkdir(mode=0o700)
    env = sec / ".env"
    env.write_text(f"SCHWAB_APP_KEY={LLAVE}\nSCHWAB_APP_SECRET={SECRETO}\n")
    env.chmod(0o600)
    return sec


def _cliente(entorno, manejador, dormir=lambda s: None):
    return schwab.Cliente(httpx.Client(transport=httpx.MockTransport(manejador)),
                          ruta_tokens=entorno / "schwab_tokens.json", ruta_secretos=entorno / ".env", dormir=dormir)


def _velas(dias):
    t0 = datetime(2016, 1, 4, 6, tzinfo=timezone.utc)   # medianoche central, como dicen terceros
    return {"symbol": "SPY", "empty": False, "candles": [
        {"datetime": int((t0 + timedelta(days=i)).timestamp() * 1000), "open": 1, "high": 2, "low": 0.5,
         "close": 1.5, "volume": 10} for i in range(dias)]}


def test_login_tokens_600_y_sin_secretos_en_errores(entorno, caplog):
    vistos = []

    def manejador(req):
        vistos.append(req)
        if req.url.path == "/v1/oauth/token":
            return httpx.Response(200, json={"access_token": "AT-1", "refresh_token": "RT-1", "expires_in": 1800})
        return httpx.Response(200, json=_velas(3))

    c = _cliente(entorno, manejador)
    c.entrar("https://127.0.0.1:8182/?code=C0DE%40abc&session=x")
    cuerpo = vistos[0].content.decode()
    assert "code=C0DE%40abc" in cuerpo                    # decodificado una vez y vuelto a codificar al enviar
    assert vistos[0].headers["authorization"].startswith("Basic ")
    tok = entorno / "schwab_tokens.json"
    assert tok.stat().st_mode & 0o777 == 0o600
    assert schwab.dias_restantes(tok) == pytest.approx(7, abs=0.01)
    r = c.precios("SPY", "2016-01-04", "2016-01-06")
    assert len(r["candles"]) == 3 and vistos[-1].headers["authorization"] == "Bearer AT-1"

    def falla(req):
        return httpx.Response(500, text=f"eco {LLAVE} {SECRETO} AT-1 RT-1")

    with pytest.raises(schwab.ErrorSchwab) as e:
        _cliente(entorno, falla).entrar("https://127.0.0.1:8182/?code=x")
    for s in (LLAVE, SECRETO, "AT-1", "RT-1"):
        assert s not in str(e.value) and s not in caplog.text


def test_direccion_de_retorno_exacta():
    assert schwab.Cliente.codigo_de("https://127.0.0.1:8182/?code=a%40b&session=s") == "a@b"
    for mala in ("https://127.0.0.1:8183/?code=a", "http://127.0.0.1:8182/?code=a", "https://127.0.0.1:8182/?x=1",
                 "https://otro.com/?code=a"):
        with pytest.raises(schwab.ErrorSchwab):
            schwab.Cliente.codigo_de(mala)


def test_renovacion_y_vencimiento(entorno):
    llamadas = []

    def manejador(req):
        llamadas.append(req.url.path)
        if req.url.path == "/v1/oauth/token":
            return httpx.Response(200, json={"access_token": "AT-2", "refresh_token": "RT-1", "expires_in": 1800})
        return httpx.Response(200, json=_velas(1))

    tok = entorno / "schwab_tokens.json"
    ahora = datetime.now(timezone.utc)
    schwab._guardar_tokens({"access_token": "AT-1", "refresh_token": "RT-1",
                            "access_vence_utc": (ahora - timedelta(minutes=1)).isoformat(),
                            "refresh_emitido_utc": (ahora - timedelta(days=2)).isoformat()}, tok)
    _cliente(entorno, manejador).precios("SPY", "2016-01-04", "2016-01-04")
    assert llamadas == ["/v1/oauth/token", "/marketdata/v1/pricehistory"]
    t = json.loads(tok.read_text())
    assert t["access_token"] == "AT-2"
    assert schwab.dias_restantes(tok) == pytest.approx(5, abs=0.01)    # renovar no alarga los 7 días
    t["refresh_emitido_utc"] = (ahora - timedelta(days=8)).isoformat()
    schwab._guardar_tokens(t, tok)
    with pytest.raises(schwab.HayQueEntrar):
        _cliente(entorno, manejador).precios("SPY", "2016-01-04", "2016-01-04")


def test_429_espera_y_reintenta(entorno):
    n = {"k": 0}
    esperas = []

    def manejador(req):
        if req.url.path == "/v1/oauth/token":
            return httpx.Response(200, json={"access_token": "A", "refresh_token": "R"})
        n["k"] += 1
        return httpx.Response(429) if n["k"] < 3 else httpx.Response(200, json=_velas(1))

    c = _cliente(entorno, manejador, dormir=esperas.append)
    c.entrar("https://127.0.0.1:8182/?code=x")
    c.precios("SPY", "2016-01-04", "2016-01-04")
    assert esperas == [60, 60]


def test_descarga_sigue_donde_quedo(entorno, tmp_path):
    vencido = {"si": False}

    def manejador(req):
        if req.url.path == "/v1/oauth/token":
            return httpx.Response(200, json={"access_token": "A", "refresh_token": "R"})
        if req.url.params["symbol"] == "QQQ" and vencido["si"]:
            return httpx.Response(401)
        return httpx.Response(200, json=_velas(5))

    c = _cliente(entorno, manejador)
    c.entrar("https://127.0.0.1:8182/?code=x")
    base = tmp_path / "d" / "s.db"
    vencido["si"] = True
    with pytest.raises(schwab.HayQueEntrar):
        schwab.descargar(c, base, ("SPY", "QQQ"), dormir=lambda s: None)
    vencido["si"] = False
    out = schwab.descargar(c, base, ("SPY", "QQQ"), dormir=lambda s: None)
    assert out["ya_estaban"] == ["SPY"] and out["descargados"] == {"QQQ": 5}
    con = sqlite3.connect(base)
    inicio = con.execute("SELECT inicio FROM velas WHERE simbolo='SPY' ORDER BY inicio").fetchone()[0]
    assert inicio == "2016-01-04T00:00:00-05:00"                      # mismo formato que lab_velas.db
    assert json.loads(con.execute("SELECT horas_utc FROM respuestas WHERE simbolo='SPY'").fetchone()[0]) == {"06:00": 5}


def test_schwab_respeta_el_tramo_reservado_y_no_entra_en_corridas(tmp_path):
    base = tmp_path / "s.db"
    con = sqlite3.connect(base)
    con.executescript(schwab.ESQUEMA)
    fechas = ["2010-06-01", "2024-11-26", "2024-11-27", "2024-11-29", "2025-03-03"]
    con.executemany("INSERT INTO velas VALUES ('BIL','1Day',?,1,1,1,1,1)", [(f + "T00:00:00-05:00",) for f in fechas])
    con.commit()
    con.close()
    cfg = datos.leer_config()
    b = datos.cargar("BIL", "1Day", fuente="schwab", config=cfg, base=base)
    assert b.fecha.tolist() == fechas[:3] and b.fuente == "schwab" and not b.reservado_incluido
    with pytest.raises(datos.TramoReservado):
        datos.cargar("BIL", "1Day", "2024-11-28", fuente="schwab", config=cfg, base=base)
    with pytest.raises(ValueError):
        datos.cargar("BIL", "5Min", fuente="schwab", config=cfg, base=base)
    from motor import corrida
    with pytest.raises(ValueError, match="todavía no se usan"):
        corrida.ejecutar("H9999", RAIZ / "motor/estrategias/plantilla.py", b, [{}], tramo="trabajo",
                         con=sqlite3.connect(":memory:"))


def test_schwab_exige_su_sha256(tmp_path):
    cfg = datos.leer_config()
    cfg["fuentes"] = {"schwab": {"base": str(tmp_path / "s.db"), "sha256": "0" * 64, "marcos": ["1Day"]}}
    (tmp_path / "s.db").write_bytes(b"x")
    with pytest.raises(ValueError, match="sha256"):
        datos.cargar("SPY", "1Day", fuente="schwab", config=cfg)
    assert np.all(datos.cargar("SPY", "1Day", "2016-01-04", "2016-01-08").fuente == "lab_velas")


def test_estado_muestra_dias_del_token(monkeypatch):
    from servicio import core
    monkeypatch.setattr(schwab, "dias_restantes", lambda: None)
    assert "sin login" in core.Servicio._texto_schwab(None)
    monkeypatch.setattr(schwab, "dias_restantes", lambda: 3.25)
    assert "3.2 días" in core.Servicio._texto_schwab(None)
    monkeypatch.setattr(schwab, "dias_restantes", lambda: -0.5)
    assert "vencido" in core.Servicio._texto_schwab(None)
