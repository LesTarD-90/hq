"""ExecStartPre=+ de hq-caja.service (root): toma el trabajo más viejo de la cola de hq, lo valida
como DATOS y lo copia a /var/lib/hq-caja/entrada. Nunca ejecuta nada ni usa rutas del trabajo."""

import json
import os
import sys

sys.path.insert(0, "/usr/local/lib/hq-caja")
from comun import (ACTUAL, ARCHIVOS, CAJA, COLA, ENTRADA, HQ, NOMBRE_ID, REGISTRO, SALIDA,  # noqa: E402
                   TOPE_COLA, abrir_dir_seguro, escribir, leer_seguro, resultado, vaciar)

CLAVES = {"id", "parametros", "cortes", "limite_segundos", "simbolo", "marco"}


def validar(t, id_):
    if not isinstance(t, dict) or set(t) - CLAVES or t.get("id") != id_:
        raise ValueError("trabajo.json: claves no permitidas o id distinto del nombre")
    if not isinstance(t.get("parametros"), list) or not 1 <= len(t["parametros"]) <= 64:
        raise ValueError("trabajo.json: parametros")
    lim = t.get("limite_segundos", 1800)
    if not isinstance(lim, int) or not 1 <= lim <= 1800:
        raise ValueError("trabajo.json: limite_segundos")


def borrar_de_cola(cola_fd, id_):
    try:
        fd = os.open(id_, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=cola_fd)
    except OSError:
        try:
            os.unlink(id_, dir_fd=cola_fd)      # un enlace o un archivo: solo se quita el nombre
        except OSError:
            pass
        return
    try:
        for nombre in os.listdir(fd):
            try:
                os.unlink(nombre, dir_fd=fd)
            except IsADirectoryError:
                pass
    finally:
        os.close(fd)
    try:
        os.rmdir(id_, dir_fd=cola_fd)
    except OSError:
        pass


def main():
    for p in (ENTRADA, SALIDA):
        vaciar(p)
    if os.path.exists(ACTUAL):
        os.unlink(ACTUAL)
    escribir(REGISTRO, b"", 0o600)              # la unidad agrega aquí la salida de la corrida
    os.chown(SALIDA, CAJA.pw_uid, CAJA.pw_gid)
    os.chmod(SALIDA, 0o700)
    cola_fd = abrir_dir_seguro(COLA, HQ.pw_uid)
    try:
        ids = sorted(n for n in os.listdir(cola_fd) if NOMBRE_ID.match(n))
        for sobra in ids[TOPE_COLA:]:
            resultado(sobra, {"estado": "rechazada_por_cola", "motivo": f"cola llena (tope {TOPE_COLA})"})
            borrar_de_cola(cola_fd, sobra)
        for id_ in ids[:TOPE_COLA]:
            try:
                fd = os.open(id_, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=cola_fd)
            except OSError:
                resultado(id_, {"estado": "rechazada_por_cola", "motivo": "no es una carpeta"})
                borrar_de_cola(cola_fd, id_)
                continue
            try:
                if os.fstat(fd).st_uid != HQ.pw_uid:
                    raise PermissionError("la carpeta no es de hq")
                nombres = set(os.listdir(fd))
                if "listo" not in nombres:
                    continue                    # todavía se está escribiendo
                if nombres != set(ARCHIVOS):
                    raise ValueError(f"archivos inesperados: {sorted(nombres ^ set(ARCHIVOS))}")
                datos = {n: leer_seguro(fd, n, tope, HQ.pw_uid) for n, tope in ARCHIVOS.items()}
                validar(json.loads(datos["trabajo.json"]), id_)
            except Exception as e:  # noqa: BLE001
                resultado(id_, {"estado": "rechazada_por_cola", "motivo": str(e)[:500]})
                borrar_de_cola(cola_fd, id_)
                continue
            finally:
                os.close(fd)
            for n in ("trabajo.json", "estrategia.py", "datos.npz"):
                escribir(os.path.join(ENTRADA, n), datos[n], 0o640, 0, CAJA.pw_gid)
            escribir(ACTUAL, id_.encode(), 0o600)
            borrar_de_cola(cola_fd, id_)
            return 0
    finally:
        os.close(cola_fd)
    return 0


def retirar_todo(motivo):
    """Último recurso (F3-04): ante un error no previsto, quitar `listo` de cada trabajo visible y
    dejar su resultado, para que la unidad .path no vuelva a disparar en bucle."""
    try:
        cola_fd = abrir_dir_seguro(COLA, HQ.pw_uid)
    except Exception as e:  # noqa: BLE001
        print(f"preparar: no se puede abrir la cola ({e}); queda para el freno de systemd", file=sys.stderr)
        return
    try:
        for id_ in [n for n in os.listdir(cola_fd) if NOMBRE_ID.match(n)]:
            try:
                resultado(id_, {"estado": "rechazada_por_cola", "motivo": f"error de preparar: {motivo}"[:500]})
            except Exception as e:  # noqa: BLE001
                print(f"preparar: sin resultado para {id_}: {e}", file=sys.stderr)
            borrar_de_cola(cola_fd, id_)
    finally:
        os.close(cola_fd)


def ejecutar():
    """Punto de entrada: siempre termina en 0 (F3-04). Lo que no pudo procesar lo saca de la cola."""
    try:
        return main()
    except Exception as e:  # noqa: BLE001
        print(f"preparar: error no previsto: {e!r}", file=sys.stderr)
        try:
            for p in (ENTRADA, SALIDA):
                vaciar(p)
            if os.path.exists(ACTUAL):
                os.unlink(ACTUAL)
        except Exception:  # noqa: BLE001
            pass
        retirar_todo(repr(e))
        return 0


if __name__ == "__main__":
    sys.exit(ejecutar())
