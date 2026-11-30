"""Biblioteca de HQ: fichas del curso, índice de búsqueda y verificador del código.

Rutas:
- biblioteca/fichas/modulo-NN.md   fichas (resúmenes propios de Claude; van a git)
- biblioteca/curso/modulo-NN/*.py  código del curso (derechos de autor; nunca a git)
- datos/biblioteca/                índice y salidas del verificador (nunca a git)

En la Mac, HQ_BIBLIOTECA_CURSO puede apuntar a ~/homelab/Biblioteca/curso.
"""

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FICHAS = RAIZ / "biblioteca" / "fichas"
GLOSARIO = RAIZ / "biblioteca" / "glosario.yaml"
DATOS = RAIZ / "datos" / "biblioteca"
INDICE = DATOS / "indice.db"

# Lote A de la F2-01 (más el módulo 1, ya leído).
LOTE_A = (1, 8, 15, 16, 17, 18, 19, 20, 24, 35, 39, 58, 60)
TOTAL_MODULOS = 62

PARA_VALIDOS = ("motor", "riesgo", "estrategias", "ejecucion", "reportes", "opciones", "largo_plazo")
PRIORIDADES = ("A", "B", "C")


def ruta_curso() -> Path:
    return Path(os.environ.get("HQ_BIBLIOTECA_CURSO", RAIZ / "biblioteca" / "curso"))
