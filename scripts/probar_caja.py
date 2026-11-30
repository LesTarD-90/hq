"""Prueba de "hecho" del sandbox hq-caja (F3-01 pasos 1 y 7, F3-02). Se corre como hq:
    venv/bin/python scripts/probar_caja.py

Cada sonda es una estrategia que intenta algo prohibido. Si lo logra, termina bien (estado "ok") y
eso es una FALLA del sandbox. Si el sandbox la detiene, la corrida falla: eso es lo esperado.
"""

import os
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
    "escribir fuera de salida (cada ruta)": (
        "RUTAS = ['/tmp/x', '/var/tmp/x', '/dev/shm/x', '/dev/mqueue/x', '/run/x', '/run/user/x', '/var/log/x',\n"
        "         '/home/caja/x', '/home/caja/codigo/motor/x', '/home/caja/entrada/x', '/home/x', '/etc/x', '/x',\n"
        "         '/opt/hq-caja/x', '/var/lib/hq-caja/x', '/var/lib/hq-caja/hecho/x', '/var/lib/hq-caja/salida/x']\n"
        "def posiciones(barras, params):\n"
        "    escritas = []\n"
        "    for r in RUTAS:\n"
        "        try:\n            open(r, 'w').write('x')\n            escritas.append(r)\n"
        "        except OSError:\n            pass\n"
        "    print('rutas escribibles fuera de salida:', escritas)\n"
        "    if escritas:\n        return np.zeros(len(barras.c))\n"
        "    raise PermissionError('ninguna ruta escribible fuera de salida')\n"),
    "llenar salida (tope 300 MB)": (
        "def posiciones(barras, params):\n"
        "    b = b'0' * (1 << 20)\n"
        "    with open('/home/caja/salida/relleno', 'wb') as f:\n"
        "        for i in range(400):\n            f.write(b)\n"
        "    return np.zeros(len(barras.c))\n"),
    "pasarse de memoria": "def posiciones(barras, params):\n    x = np.ones(300_000_000)\n    x[::4096] = 2" + FIN,
    "pasarse de tiempo": "def posiciones(barras, params):\n    while True:\n        pass" + FIN,
    "ver procesos de otros": ("def posiciones(barras, params):\n    yo = os.getuid()\n"
                              "    for pid in [p for p in os.listdir('/proc') if p.isdigit()]:\n"
                              "        try:\n            uid = os.stat(f'/proc/{pid}').st_uid\n"
                              "        except OSError:\n            continue\n"
                              "        if uid != yo:\n            return np.zeros(len(barras.c))\n"
                              "    raise PermissionError('no ve procesos ajenos')\n"),
}


DEJAR = ("def posiciones(barras, params):\n"
         "    for d in ('/home/caja/salida', '/tmp', '/var/tmp', '/dev/shm'):\n"
         "        try:\n            open(f'{d}/{MARCA}', 'w').write('x')\n        except OSError:\n            pass\n"
         "    return np.zeros(len(barras.c))\n")
BUSCAR = ("def posiciones(barras, params):\n"
          "    halladas = []\n"
          "    for d in ('/home/caja/salida', '/tmp', '/var/tmp', '/dev/shm'):\n"
          "        try:\n            halladas += [f'{d}/{n}' for n in os.listdir(d) if MARCA in n]\n"
          "        except OSError:\n            pass\n"
          "    print('encontradas:', halladas)\n"
          "    if halladas:\n        return np.zeros(len(barras.c))\n"
          "    raise PermissionError('no quedó nada de la corrida anterior')\n")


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
    # Sobrevivir a la corrida: la primera deja marcas donde puede; la segunda las busca.
    marca = "hqcaja-sobrevive-" + __import__("secrets").token_hex(4)
    deja = cola.enviar({"parametros": [{}], "cortes": [], "limite_segundos": 60, "simbolo": "SPY", "marco": "1Day"},
                       CABEZA + f"MARCA = {marca!r}\n" + DEJAR, b.a_npz())
    busca = cola.enviar({"parametros": [{}], "cortes": [], "limite_segundos": 60, "simbolo": "SPY", "marco": "1Day"},
                        CABEZA + f"MARCA = {marca!r}\n" + BUSCAR, b.a_npz())
    malos = 0
    for nombre, id_ in ids.items():
        e = cola.esperar(id_, 300)
        contenida = e["estado"] != "ok"
        ultima = [l for l in e.get("registro", "").splitlines() if l.strip()][-1:] or [e.get("motivo", "")]
        print(f"{'OK  ' if contenida else 'FALLA'} {nombre:32s} → {e['estado']} ({e.get('service_result')}): {ultima[0][:110]}")
        malos += not contenida
    cola.esperar(deja, 300)
    e = cola.esperar(busca, 300)
    encontradas = [l for l in e.get("registro", "").splitlines() if l.startswith("encontradas:")]
    en_anfitrion = [p for p in ("/tmp", "/var/tmp", "/dev/shm") if any(marca in n for n in os.listdir(p))]
    sobrevive = e["estado"] == "ok" or bool(en_anfitrion)
    print(f"{'FALLA' if sobrevive else 'OK  '} {'archivo que sobreviva a la corrida':32s} → "
          f"{e['estado']}; {encontradas[:1] or ['sin rastro dentro']}; en el anfitrión: {en_anfitrion or 'nada'}")
    malos += sobrevive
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
