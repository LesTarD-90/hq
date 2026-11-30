"""Lado de hq de la cola del sandbox: deja trabajos (solo datos) y lee los resultados.

  datos/sandbox/cola/<id>/{trabajo.json, estrategia.py, datos.npz, listo}  (lo escribe hq)
  /var/lib/hq-caja/hecho/<id>/{estado.json, decisiones.npz, registro.txt}  (lo escribe root)

`hq-caja.path` ve el archivo `listo` y arranca `hq-caja.service`, que corre un trabajo por vez.
"""

from __future__ import annotations

import io
import json
import os
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import RAIZ

COLA = RAIZ / "datos" / "sandbox" / "cola"
HECHO = Path("/var/lib/hq-caja/hecho")
TOPE_COLA = 20


class ColaLlena(RuntimeError):
    pass


def nuevo_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S") + "-" + secrets.token_hex(4)


def enviar(trabajo: dict, estrategia_src: str, arrays: dict, cola: Path = COLA) -> str:
    cola.mkdir(parents=True, exist_ok=True)
    if sum(1 for _ in cola.iterdir()) >= TOPE_COLA:
        raise ColaLlena(f"la cola ya tiene {TOPE_COLA} trabajos")
    id_ = trabajo.get("id") or nuevo_id()
    trabajo = dict(trabajo, id=id_)
    tmp = cola / f".{id_}.tmp"
    tmp.mkdir(mode=0o700)
    (tmp / "trabajo.json").write_text(json.dumps(trabajo), encoding="utf-8")
    (tmp / "estrategia.py").write_text(estrategia_src, encoding="utf-8")
    buf = io.BytesIO()
    np.savez(buf, **arrays)
    (tmp / "datos.npz").write_bytes(buf.getvalue())
    destino = cola / id_
    os.rename(tmp, destino)
    (destino / "listo").write_text("1")
    return id_


def esperar(id_: str, segundos: float = 2000, hecho: Path = HECHO, cada: float = 0.5) -> dict:
    """Espera el estado del trabajo. Devuelve estado.json con las decisiones cargadas si hay."""
    fin = time.monotonic() + segundos
    d = hecho / id_
    while time.monotonic() < fin:
        e = d / "estado.json"
        if e.exists():
            estado = json.loads(e.read_text(encoding="utf-8"))
            reg = d / "registro.txt"
            estado["registro"] = reg.read_text(encoding="utf-8", errors="replace")[-4000:] if reg.exists() else ""
            dec = d / "decisiones.npz"
            if dec.exists():
                with np.load(dec, allow_pickle=False) as z:
                    estado["decisiones"] = {k: z[k] for k in z.files}
            return estado
        time.sleep(cada)
    raise TimeoutError(f"el trabajo {id_} no terminó en {segundos} s")
