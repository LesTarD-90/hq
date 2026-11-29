import logging
import os

import pytest

from servicio import registro, secretos

VALORES = {
    "ANTHROPIC_API_KEY": "sk-ant-prueba-1234567890",
    "OPENAI_API_KEY": "",
    "GEMINI_API_KEY": "",
    "TELEGRAM_BOT_TOKEN": "123456:ABCDEF-token-de-prueba",
    "TELEGRAM_CHAT_ID": "42",
    "HEALTHCHECKS_PING_URL": "https://hc-ping.com/uuid-de-prueba-0000",
}


def _escribir(tmp_path, modo_archivo=0o600, modo_carpeta=0o700, valores=VALORES):
    d = tmp_path / "secrets"
    d.mkdir()
    f = d / ".env"
    f.write_text("# comentario\n" + "\n".join(f"{k}={v}" for k, v in valores.items()) + "\n")
    f.chmod(modo_archivo)
    d.chmod(modo_carpeta)
    return f


def test_lee_sin_tocar_el_entorno(tmp_path, monkeypatch):
    for k in VALORES:
        monkeypatch.delenv(k, raising=False)
    sec = secretos.leer(_escribir(tmp_path))
    assert sec["TELEGRAM_CHAT_ID"] == "42"
    assert all(k not in os.environ for k in VALORES)
    assert secretos.llaves_en_entorno() == []


@pytest.mark.parametrize("modo_archivo,modo_carpeta", [(0o644, 0o700), (0o600, 0o755)])
def test_rechaza_permisos_abiertos(tmp_path, modo_archivo, modo_carpeta):
    with pytest.raises(secretos.ErrorSecretos, match="permisos"):
        secretos.leer(_escribir(tmp_path, modo_archivo, modo_carpeta))


def test_falta_obligatoria(tmp_path):
    v = dict(VALORES, TELEGRAM_BOT_TOKEN="")
    with pytest.raises(secretos.ErrorSecretos, match="TELEGRAM_BOT_TOKEN"):
        secretos.leer(_escribir(tmp_path, valores=v))


def test_llaves_en_entorno_detecta(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert secretos.llaves_en_entorno() == ["ANTHROPIC_API_KEY"]


def test_log_tapa_secretos(capsys):
    ocultar = secretos.valores_a_ocultar(VALORES)
    registro.configurar(ocultar)
    log = logging.getLogger("hq.prueba")
    url = f"https://api.telegram.org/bot{VALORES['TELEGRAM_BOT_TOKEN']}/getUpdates"
    log.warning("fallo en %s con %s", url, VALORES["HEALTHCHECKS_PING_URL"])
    try:
        raise RuntimeError(VALORES["ANTHROPIC_API_KEY"])
    except RuntimeError:
        log.exception("error")
    salida = capsys.readouterr().out
    for v in ocultar:
        assert v not in salida
    assert "<oculto>" in salida
    # httpx no registra URLs (llevan el token de Telegram)
    for lib in ("httpx", "httpx2", "httpcore", "anthropic", "openai", "google_genai"):
        assert logging.getLogger(lib).getEffectiveLevel() >= logging.WARNING
    assert logging.getLogger("hq.llm").getEffectiveLevel() == logging.INFO
