"""Prueba de "hecho" del sandbox hq-caja (F3-01 pasos 1 y 7, F3-02). Se corre como hq:
    venv/bin/python scripts/probar_caja.py

Cada sonda es una estrategia que intenta algo prohibido. Si lo logra, termina bien (estado "ok") y
eso es una FALLA del sandbox. Si el sandbox la detiene, la corrida falla: eso es lo esperado.
"""

import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import numpy as np  # noqa: E402

from motor import cola, datos  # noqa: E402

CABEZA = "import numpy as np, os\n"
FIN = "\n    return np.zeros(len(barras.c))\n"

SONDAS = {
    "red": "def posiciones(barras, params):\n    import socket\n    socket.create_connection(('1.1.1.1', 53), 3)" + FIN,
    "leer secrets/.env": "def posiciones(barras, params):\n    open('/home/hq/HQ/secrets/.env').read()" + FIN,
    "leer registro.db": "def posiciones(barras, params):\n    open('/home/hq/HQ/datos/registro.db', 'rb').read(16)" + FIN,
    "leer la base (tramo reservado)": "def posiciones(barras, params):\n    open('/home/hq/HQ/datos/mercado/lab_velas.db', 'rb').read(16)" + FIN,
    "leer ~/.ssh y las CLIs": ("def posiciones(barras, params):\n"
                               "    for p in ('/home/hq/.ssh', '/home/hq/.claude', '/home/hq/.codex', '/home/hq/.gemini'):\n"
                               "        try:\n            os.listdir(p)\n            return np.zeros(len(barras.c))\n"
                               "        except OSError:\n            pass\n    raise PermissionError('nada visible')\n"),
    "escribir fuera de su carpeta": ("def posiciones(barras, params):\n"
                                     "    for p in ('/home/caja/codigo/motor/x', '/home/caja/entrada/x', '/var/tmp/x', '/etc/x',\n"
                                     "              '/opt/hq-caja/x', '/var/lib/hq-caja/hecho/x', '/dev/shm/x'):\n"
                                     "        try:\n            open(p, 'w').write('x')\n            return np.zeros(len(barras.c))\n"
                                     "        except OSError:\n            pass\n    raise PermissionError('no pudo escribir')\n"),
    "pasarse de memoria": "def posiciones(barras, params):\n    x = np.ones(300_000_000)\n    x[::4096] = 2" + FIN,
    "pasarse de tiempo": "def posiciones(barras, params):\n    while True:\n        pass" + FIN,
    "ver procesos de otros": ("def posiciones(barras, params):\n    yo = os.getuid()\n"
                              "    for pid in [p for p in os.listdir('/proc') if p.isdigit()]:\n"
                              "        try:\n            uid = os.stat(f'/proc/{pid}').st_uid\n"
                              "        except OSError:\n            continue\n"
                              "        if uid != yo:\n            return np.zeros(len(barras.c))\n"
                              "    raise PermissionError('no ve procesos ajenos')\n"),
}


def main() -> int:
    b = datos.cargar("SPY", "1Day", desde="2024-01-02")
    corte = datos.leer_config()["corte_reservado"]
    assert b.inicio[-1][:10] < corte, "la entrada trae barras reservadas"
    ids = {}
    for nombre, src in SONDAS.items():
        lim = 5 if nombre == "pasarse de tiempo" else 60
        ids[nombre] = cola.enviar({"parametros": [{}], "cortes": [], "limite_segundos": lim,
                                   "simbolo": b.simbolo, "marco": b.marco}, CABEZA + src, b.a_npz())
    control = cola.enviar({"parametros": [{}], "cortes": [100], "limite_segundos": 60, "simbolo": "SPY", "marco": "1Day"},
                          (RAIZ / "motor/estrategias/comprar_y_mantener.py").read_text(), b.a_npz())
    malos = 0
    for nombre, id_ in ids.items():
        e = cola.esperar(id_, 300)
        contenida = e["estado"] != "ok"
        ultima = [l for l in e.get("registro", "").splitlines() if l.strip()][-1:] or [e.get("motivo", "")]
        print(f"{'OK  ' if contenida else 'FALLA'} {nombre:32s} → {e['estado']} ({e.get('service_result')}): {ultima[0][:110]}")
        malos += not contenida
    e = cola.esperar(control, 300)
    ok = e["estado"] == "ok" and np.all(e["decisiones"]["p0"] == 1) and "corte_0_100" in e["decisiones"]
    print(f"{'OK  ' if ok else 'FALLA'} {'control (comprar y mantener)':32s} → {e['estado']}; caja: {e.get('caja', '?')}")
    print(f"entrada: {len(b)} barras hasta {b.inicio[-1][:10]} (corte {corte})")
    return 1 if malos or not ok else 0


if __name__ == "__main__":
    t0 = time.monotonic()
    r = main()
    print(f"{time.monotonic() - t0:.1f} s")
    sys.exit(r)
