"""ExecStopPost=+ de hq-caja.service (root): copia la salida de la corrida (solo los archivos
permitidos, sin seguir enlaces) y el estado de la unidad a /var/lib/hq-caja/hecho/<id>/."""

import os
import sys

sys.path.insert(0, "/usr/local/lib/hq-caja")
from comun import ACTUAL, CAJA, ENTRADA, REGISTRO, SALIDA, SALIDAS, leer_seguro, resultado, vaciar  # noqa: E402


def main():
    if not os.path.exists(ACTUAL):
        return 0
    id_ = open(ACTUAL).read().strip()
    estado = {
        "estado": "ok" if os.environ.get("SERVICE_RESULT") == "success" else "fallo",
        "service_result": os.environ.get("SERVICE_RESULT"),
        "exit_code": os.environ.get("EXIT_CODE"),
        "exit_status": os.environ.get("EXIT_STATUS"),
    }
    extra = {}
    try:
        with open(REGISTRO, "rb") as f:
            extra["registro.txt"] = f.read()[-256 * 1024:]
    except OSError:
        pass
    fd = os.open(SALIDA, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for nombre in os.listdir(fd):
            if nombre in SALIDAS and estado["estado"] == "ok":
                try:
                    extra[nombre] = leer_seguro(fd, nombre, SALIDAS[nombre], CAJA.pw_uid)
                except Exception as e:  # noqa: BLE001
                    estado["estado"] = "fallo"
                    estado["motivo"] = f"salida rechazada: {e}"[:500]
            elif nombre not in SALIDAS:
                estado.setdefault("ignorados", []).append(nombre[:100])
    finally:
        os.close(fd)
    resultado(id_, estado, extra)
    vaciar(ENTRADA)
    vaciar(SALIDA)
    os.unlink(ACTUAL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
