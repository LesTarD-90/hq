"""Lo que corre DENTRO del sandbox `hq-caja` (usuario hq-caja, sin red, sin /home/hq).

Lee /home/caja/entrada/{trabajo.json, estrategia.py, datos.npz}, llama a la estrategia con cada
juego de parámetros y con cada corte de la prueba de truncamiento, y escribe solo números en
/home/caja/salida/decisiones.npz. Las métricas se calculan fuera: la estrategia no puede
inventarlas. Solo usa la biblioteca estándar y numpy.
"""

from __future__ import annotations

import json
import resource
import runpy
import signal
import sys
from pathlib import Path

import numpy as np

ENTRADA = Path("/home/caja/entrada")
SALIDA = Path("/home/caja/salida")
MAX_CLAVES = 64
LIMITE_MEMORIA = 1 << 30


class BarrasCaja:
    """Las barras que ve la estrategia (mismo contrato que motor.datos.Barras)."""

    def __init__(self, inicio, o, h, l, c, v, simbolo="", marco="", cierre_min=None):
        self.inicio, self.o, self.h, self.l, self.c, self.v = inicio, o, h, l, c, v
        self.simbolo, self.marco = simbolo, marco
        self.cierre_min = cierre_min      # minuto del cierre programado de la sesión (F3-07); None en trabajos viejos

    def __len__(self):
        return len(self.c)

    @property
    def fecha(self):
        return np.array([s[:10] for s in self.inicio])

    def hasta(self, n):
        return BarrasCaja(self.inicio[:n], self.o[:n], self.h[:n], self.l[:n], self.c[:n], self.v[:n],
                          self.simbolo, self.marco, None if self.cierre_min is None else self.cierre_min[:n])


def validar_trabajo(t: dict) -> dict:
    """Esquema del trabajo. Solo datos: nada de esto se ejecuta ni se usa como ruta."""
    if not isinstance(t, dict) or set(t) - {"id", "parametros", "cortes", "limite_segundos", "simbolo", "marco"}:
        raise ValueError("claves no permitidas en trabajo.json")
    if not isinstance(t.get("id"), str) or len(t["id"]) > 64:
        raise ValueError("id inválido")
    ps = t.get("parametros")
    if not isinstance(ps, list) or not 1 <= len(ps) <= MAX_CLAVES:
        raise ValueError("parametros: lista de 1 a 64 juegos")
    for p in ps:
        if not isinstance(p, dict) or not all(isinstance(k, str) and isinstance(v, (int, float, str, bool))
                                              for k, v in p.items()):
            raise ValueError("cada juego de parámetros es un dict plano de números o textos")
    cortes = t.get("cortes", [])
    if not isinstance(cortes, list) or len(cortes) > 200 or not all(isinstance(c, int) and c > 0 for c in cortes):
        raise ValueError("cortes: lista de hasta 200 enteros positivos")
    lim = t.get("limite_segundos", 1800)
    if not isinstance(lim, int) or not 1 <= lim <= 1800:
        raise ValueError("limite_segundos entre 1 y 1800")
    return t


def calcular(trabajo: dict, barras, posiciones) -> dict:
    """Decisiones de cada juego de parámetros y de cada corte de la prueba de truncamiento."""
    n = len(barras)
    out = {}
    for i, p in enumerate(trabajo["parametros"]):
        d = np.asarray(posiciones(barras, dict(p)), dtype=float)
        if d.shape != (n,):
            raise ValueError(f"juego {i}: devolvió forma {d.shape}, se esperaba ({n},)")
        out[f"p{i}"] = d
        # La prueba de truncamiento va con cada juego: un parámetro podría activar otro camino.
        for t in trabajo.get("cortes", []):
            if t < n:
                dt = np.asarray(posiciones(barras.hasta(t), dict(p)), dtype=float)
                out[f"corte_{i}_{t}"] = dt if dt.ndim == 1 else np.full(1, np.nan)
    return out


def _vencido(*_):
    raise TimeoutError("la estrategia pasó su límite de tiempo")


def main(entrada: Path = ENTRADA, salida: Path = SALIDA) -> int:
    trabajo = validar_trabajo(json.loads((entrada / "trabajo.json").read_text(encoding="utf-8")))
    lim = trabajo.get("limite_segundos", 1800)
    resource.setrlimit(resource.RLIMIT_AS, (LIMITE_MEMORIA, LIMITE_MEMORIA))
    resource.setrlimit(resource.RLIMIT_CPU, (lim + 5, lim + 10))
    signal.signal(signal.SIGALRM, _vencido)
    signal.alarm(lim)

    with np.load(entrada / "datos.npz", allow_pickle=False) as z:
        barras = BarrasCaja(z["inicio"], z["o"], z["h"], z["l"], z["c"], z["v"],
                            trabajo.get("simbolo", ""), trabajo.get("marco", ""),
                            z["cierre_min"] if "cierre_min" in z.files else None)
    modulo = runpy.run_path(str(entrada / "estrategia.py"), run_name="estrategia")
    posiciones = modulo.get("posiciones")
    if not callable(posiciones):
        raise ValueError("estrategia.py debe definir posiciones(barras, params)")

    salida_arrays = calcular(trabajo, barras, posiciones)
    signal.alarm(0)
    np.savez(salida / "decisiones.npz", **salida_arrays)
    return 0


def main_si_hay() -> int:
    """Punto de entrada de la unidad: sin trabajo preparado (cola vacía o rechazado), no hace nada."""
    if not (ENTRADA / "trabajo.json").exists():
        print("sin trabajo")
        return 0
    return main()


if __name__ == "__main__":
    sys.exit(main_si_hay())
