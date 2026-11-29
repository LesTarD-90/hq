"""HQ no tiene código de órdenes ni de brókers (regla de HQ) y git no lleva secretos."""
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROHIBIDO = re.compile(r"\b(webull|alpaca|ibkr|interactive.?brokers|place_?order|submit_?order|"
                       r"orden(es)?_?(compra|venta)|broker)\b", re.IGNORECASE)


def _archivos_de_codigo():
    for p in RAIZ.rglob("*.py"):
        if any(x in p.parts for x in ("venv", ".git", "tests")):
            continue
        yield p


def test_no_hay_codigo_de_ordenes_ni_brokers():
    hallazgos = [f"{p.relative_to(RAIZ)}:{n}" for p in _archivos_de_codigo()
                 for n, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if PROHIBIDO.search(l)]
    assert hallazgos == []


def test_git_no_lleva_secretos_ni_bases():
    salida = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    for f in salida.splitlines():
        assert not f.startswith(("secrets/", "datos/")), f
        assert not re.search(r"(^|/)\.env$|\.db(-wal|-shm)?$", f), f
