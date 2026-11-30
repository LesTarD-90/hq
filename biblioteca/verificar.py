"""Corre cada .py del curso en un proceso aparte, sin red, con límites, y compara corridas.

- example.py, solution_*.py, project_starter.py y los demás: deben salir con código 0.
- exercise_*.py (sin resolver): deben salir con 0 y terminar con una sola línea "not solved yet"
  (la mayoría imprime solo esa línea; unos pocos muestran antes los datos del enunciado).
- La salida (stdout) de cada archivo se guarda con su sha256 y se compara con la corrida anterior.

Sin red: en homelab2 se corre dentro de la unidad `hq-verificar` (PrivateNetwork=yes). Además, cada
proceso hijo arranca con un audit hook que bloquea sockets, subprocesos, exec y ctypes, y con
límites de memoria, CPU, tamaño de archivo y tiempo. El código del curso nunca se importa en HQ.
"""

import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import DATOS, codigo, ruta_curso

LIMITE_SEG = 120
LIMITE_MEMORIA = 2 * 1024 ** 3      # espacio de direcciones por proceso
LIMITE_ARCHIVO = 16 * 1024 ** 2     # nada del curso debería escribir archivos
LIMITE_SALIDA = 4 * 1024 ** 2

# Se ejecuta en el hijo antes del archivo del curso. numpy se importa antes del hook porque
# su carga usa mecanismos que el hook bloquearía; el curso solo usa numpy, math, itertools y
# statistics.
ARRANQUE = r"""
import os, resource, sys, runpy
import numpy
_mem, _cpu, _fsize = (int(x) for x in sys.argv[2:5])
for _lim, _v in ((resource.RLIMIT_AS, _mem), (resource.RLIMIT_CPU, _cpu),
                 (resource.RLIMIT_FSIZE, _fsize), (resource.RLIMIT_CORE, 0)):
    try:
        resource.setrlimit(_lim, (_v, _v))
    except (ValueError, OSError):
        if sys.platform.startswith("linux"):
            raise
_ESCRIBE = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
_PROHIBIDO = ("socket.", "subprocess.", "os.system", "os.exec", "os.posix_spawn", "os.spawn",
              "os.fork", "os.forkpty", "pty.", "ctypes.", "urllib.", "http.", "ftplib.",
              "smtplib.", "imaplib.", "poplib.", "nntplib.", "telnetlib.", "webbrowser.",
              "os.remove", "os.unlink", "os.rename", "os.rmdir", "shutil.rmtree", "os.chmod")
def _hook(evento, args):
    if evento.startswith(_PROHIBIDO):
        raise PermissionError(f"HQ verificar: bloqueado {evento}")
    if evento == "open" and len(args) > 2:
        modo, banderas = args[1], args[2]
        if (modo and any(c in str(modo) for c in "wax+")) or (isinstance(banderas, int) and banderas & _ESCRIBE):
            raise PermissionError(f"HQ verificar: bloqueado escribir {args[0]}")
sys.addaudithook(_hook)
ruta = sys.argv[1]
sys.argv = [ruta]
del _lim, _v
runpy.run_path(ruta, run_name="__main__")
"""


def red_aislada() -> bool:
    """True si el proceso solo ve la interfaz lo (como dentro de PrivateNetwork=yes)."""
    try:
        lineas = Path("/proc/net/dev").read_text().splitlines()[2:]
    except OSError:
        return False
    interfaces = {l.split(":")[0].strip() for l in lineas if ":" in l}
    return interfaces <= {"lo"}


def correr_uno(ruta: Path, seg: int = LIMITE_SEG) -> dict:
    with tempfile.TemporaryDirectory(prefix="hq-verificar-") as tmp:
        env = {
            "PATH": "/usr/bin:/bin", "HOME": tmp, "TMPDIR": tmp, "LANG": "C.UTF-8",
            "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
            "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
        }
        t0 = time.monotonic()
        proc = subprocess.Popen(
            [sys.executable, "-I", "-c", ARRANQUE, str(ruta),
             str(LIMITE_MEMORIA), str(seg + 5), str(LIMITE_ARCHIVO)],
            cwd=tmp, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, start_new_session=True,
        )
        try:
            out, err = proc.communicate(timeout=seg)
            rc, vencido = proc.returncode, False
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            out, err = proc.communicate()
            rc, vencido = proc.returncode, True
        dur = time.monotonic() - t0
    out, err = out[:LIMITE_SALIDA], err[:LIMITE_SALIDA]
    return {"rc": rc, "vencido": vencido, "segundos": round(dur, 2), "stdout": out, "stderr": err,
            "sha256": hashlib.sha256(out).hexdigest()}


def es_ejercicio(nombre: str) -> bool:
    return nombre.startswith("exercise_")


def juzgar(nombre: str, r: dict) -> str | None:
    """Devuelve el motivo del fallo, o None si pasa."""
    if r["vencido"]:
        return "pasó el límite de tiempo"
    if r["rc"] != 0:
        ultima = r["stderr"].decode(errors="replace").strip().splitlines()[-1:] or [""]
        return f"código {r['rc']}: {ultima[0][:200]}"
    texto = r["stdout"].decode(errors="replace")
    if es_ejercicio(nombre):
        # Algunos ejercicios muestran primero los datos del enunciado (19/5, 20/3 y 28/1):
        # se acepta si la última línea es el aviso y el aviso sale una sola vez.
        lineas = [l for l in texto.splitlines() if l.strip()]
        if not lineas or "not solved yet" not in lineas[-1] or texto.count("not solved yet") != 1:
            return "el ejercicio no termina con 'not solved yet'"
    elif not texto.strip():
        return "no imprimió nada"
    return None


def verificar(curso: Path | None = None, salida: Path = DATOS / "verificar", hilos: int = 4,
              seg: int = LIMITE_SEG, exigir_aislamiento: bool = True, modulos=None) -> dict:
    curso = curso or ruta_curso()
    if exigir_aislamiento and not red_aislada():
        raise RuntimeError("hay red: corre esto dentro de la unidad hq-verificar "
                           "(sudo systemctl start hq-verificar) o usa --sin-aislamiento")
    archivos = [(m, p) for m, ps in codigo.modulos_con_codigo(curso).items()
                if not modulos or m in modulos for p in ps]
    if not archivos:
        raise RuntimeError(f"no hay código del curso en {curso}")

    sello = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    carpeta = salida / sello
    carpeta.mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=hilos) as ex:
        resultados = list(ex.map(lambda mp: (mp, correr_uno(mp[1], seg)), archivos))

    anterior_ruta = salida / "ultima.json"
    anterior = json.loads(anterior_ruta.read_text()) if anterior_ruta.exists() else None
    previos = {a["archivo"]: a for a in anterior["archivos"]} if anterior else {}
    if modulos and anterior:   # corrida parcial: no se compara con módulos que no se corrieron
        previos = {k: v for k, v in previos.items() if v["modulo"] in modulos}

    filas = []
    for (m, p), r in resultados:
        rel = f"{p.parent.name}/{p.name}"
        destino = carpeta / p.parent.name
        destino.mkdir(exist_ok=True)
        (destino / f"{p.name}.out").write_bytes(r["stdout"])
        if r["stderr"]:
            (destino / f"{p.name}.err").write_bytes(r["stderr"])
        previo = previos.get(rel)
        filas.append({
            "modulo": m, "archivo": rel, "rc": r["rc"], "segundos": r["segundos"],
            "sha256": r["sha256"], "fallo": juzgar(p.name, r),
            "aviso_stderr": bool(r["stderr"]) and r["rc"] == 0,
            "lineas": r["stdout"].count(b"\n"),
            "igual_a_anterior": None if previo is None else previo["sha256"] == r["sha256"],
        })

    resumen = {
        "corrida": sello, "curso": str(curso), "red_aislada": red_aislada(),
        "python": sys.version.split()[0], "anterior": anterior["corrida"] if anterior else None,
        "total": len(filas),
        "fallos": [f for f in filas if f["fallo"]],
        "distintos": [f["archivo"] for f in filas if f["igual_a_anterior"] is False],
        "modulos": sorted({f["modulo"] for f in filas}),
        "archivos": filas,
    }
    texto = json.dumps(resumen, ensure_ascii=False, indent=1)
    (carpeta / "resumen.json").write_text(texto)
    if not modulos:
        anterior_ruta.write_text(texto)
    # Solo se guardan las últimas 5 corridas.
    for vieja in sorted(d for d in salida.iterdir() if d.is_dir())[:-5]:
        shutil.rmtree(vieja)
    return resumen
