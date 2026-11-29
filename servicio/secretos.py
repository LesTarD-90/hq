"""Lectura de secrets/.env.

Reglas:
- Los valores se devuelven en un dict y NUNCA se ponen en os.environ.
  (Si ANTHROPIC_API_KEY quedara en el entorno del shell de hq, Claude Code cobraría por API.)
- El archivo debe tener permisos 600 y su carpeta 700; si no, no se lee.
- Nada de este módulo imprime ni registra valores.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_POR_DEFECTO = RAIZ / "secrets" / ".env"

LLAVES_IA = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY")
OBLIGATORIAS = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "HEALTHCHECKS_PING_URL")


class ErrorSecretos(Exception):
    """secrets/.env falta, tiene permisos abiertos o le faltan variables."""


def _revisar_permisos(ruta: Path) -> None:
    for p, nombre in ((ruta, "archivo"), (ruta.parent, "carpeta")):
        modo = stat.S_IMODE(p.stat().st_mode)
        if modo & 0o077:
            raise ErrorSecretos(f"permisos abiertos en el {nombre} {p} ({oct(modo)}); usa 600/700")


def leer(ruta: Path | str = RUTA_POR_DEFECTO, obligatorias=OBLIGATORIAS) -> dict[str, str]:
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorSecretos(f"no existe {ruta}")
    _revisar_permisos(ruta)
    valores: dict[str, str] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "'\"":
            valor = valor[1:-1]
        valores[clave.strip()] = valor
    faltan = [k for k in obligatorias if not valores.get(k)]
    if faltan:
        raise ErrorSecretos("faltan variables en secrets/.env: " + ", ".join(faltan))
    return valores


def valores_a_ocultar(secretos: dict[str, str]) -> list[str]:
    """Valores que nunca deben salir en un log (se ignoran los muy cortos, como el chat id)."""
    return sorted({v for k, v in secretos.items() if v and len(v) >= 8 and k != "TELEGRAM_CHAT_ID"},
                  key=len, reverse=True)


def llaves_en_entorno() -> list[str]:
    """Nombres de llaves de IA presentes en os.environ (no debería haber ninguna)."""
    return [k for k in LLAVES_IA if os.environ.get(k)]
