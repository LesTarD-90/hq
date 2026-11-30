"""Motor de backtests de HQ (fase 3). Código propio: el del curso solo sirve de referencia.

Las IAs proponen y Python decide: este paquete calcula, no fija umbrales (los decide Lestard).
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / "config"
