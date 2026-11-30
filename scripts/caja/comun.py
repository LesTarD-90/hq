"""Rutas y lecturas seguras para los ayudantes de root de hq-caja (instalados en
/usr/local/lib/hq-caja/ por scripts/instalar_caja.sh; hq no puede modificarlos)."""

import json
import os
import pwd
import re
import stat
import time

COLA = "/home/hq/HQ/datos/sandbox/cola"
BASE = "/var/lib/hq-caja"
ENTRADA = BASE + "/entrada"
SALIDA = BASE + "/salida"
HECHO = BASE + "/hecho"
ACTUAL = BASE + "/actual"
REGISTRO = BASE + "/registro.txt"
VERSION = "/opt/hq-caja/VERSION"

NOMBRE_ID = re.compile(r"^\d{14}-[0-9a-f]{8}$")
ARCHIVOS = {"trabajo.json": 64 * 1024, "estrategia.py": 256 * 1024, "datos.npz": 64 * 1024 * 1024, "listo": 64}
SALIDAS = {"decisiones.npz": 256 * 1024 * 1024}
TOPE_COLA = 20
RETENER = 300

HQ = pwd.getpwnam("hq")
CAJA = pwd.getpwnam("hq-caja")


def abrir_dir_seguro(ruta, dueno_uid):
    """Abre `ruta` componente a componente sin seguir enlaces. Desde /home/hq, cada componente
    debe ser del usuario `dueno_uid` (así root nunca lee algo que ese usuario no pudiera leer)."""
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    partes = [p for p in ruta.split("/") if p]
    try:
        for i, p in enumerate(partes):
            nuevo = os.open(p, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nuevo
            st = os.fstat(fd)
            if i >= 1 and st.st_uid != dueno_uid:   # /home es de root; de /home/<x> en adelante
                raise PermissionError(f"{'/'.join(partes[:i + 1])} no es del usuario esperado")
        return fd
    except Exception:
        os.close(fd)
        raise


def leer_seguro(dir_fd, nombre, tope, dueno_uid):
    fd = os.open(nombre, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid != dueno_uid or st.st_nlink != 1:
            raise PermissionError(f"{nombre}: no es un archivo propio y normal")
        if st.st_size > tope:
            raise ValueError(f"{nombre}: {st.st_size} bytes, tope {tope}")
        partes, total = [], 0
        while True:
            b = os.read(fd, 1 << 20)
            if not b:
                break
            total += len(b)
            if total > tope:
                raise ValueError(f"{nombre}: pasa el tope de {tope} bytes")
            partes.append(b)
        return b"".join(partes)
    finally:
        os.close(fd)


def escribir(ruta, datos: bytes, modo=0o640, uid=0, gid=0):
    tmp = ruta + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, modo)
    try:
        os.write(fd, datos)
        os.fchown(fd, uid, gid)
        os.fchmod(fd, modo)
    finally:
        os.close(fd)
    os.replace(tmp, ruta)


def vaciar(carpeta):
    for e in os.scandir(carpeta):
        if e.is_dir(follow_symlinks=False):
            vaciar(e.path)
            os.rmdir(e.path)
        else:
            os.unlink(e.path)


def resultado(id_, estado: dict, extra: dict | None = None):
    """Deja el resultado en /var/lib/hq-caja/hecho/<id>/ (root:hq 750/640)."""
    d = os.path.join(HECHO, id_)
    os.makedirs(d, mode=0o750, exist_ok=True)
    os.chown(d, 0, HQ.pw_gid)
    os.chmod(d, 0o750)                          # la unidad corre con UMask=0077
    estado = dict(estado, id=id_, fin_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    try:
        estado["caja"] = open(VERSION).read().strip()
    except OSError:
        pass
    for nombre, datos in (extra or {}).items():
        escribir(os.path.join(d, nombre), datos, 0o640, 0, HQ.pw_gid)
    escribir(os.path.join(d, "estado.json"), json.dumps(estado, ensure_ascii=False).encode(), 0o640, 0, HQ.pw_gid)
    # Retención: solo los últimos RETENER resultados.
    viejos = sorted(e.name for e in os.scandir(HECHO) if NOMBRE_ID.match(e.name))[:-RETENER]
    for v in viejos:
        vaciar(os.path.join(HECHO, v))
        os.rmdir(os.path.join(HECHO, v))
