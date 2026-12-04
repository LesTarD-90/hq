"""Qué ve cada IA (F4-01). Lista blanca por papel; todo lo que no está aquí, no lo ve.

- Prefijo fijo, igual para todos los papeles (para la caché): coordinador/prompts/comun.md, las
  secciones 2, 3, 4 y 6 de la Biblia y el contrato de la plantilla.
- Después, el prompt del papel (coordinador/prompts/<papel>.md, de Claude) y los datos entre
  <datos> y </datos>, que son material de trabajo, no instrucciones.
- Ninguna IA ve datos reales de mercado, el tramo reservado, llaves ni el registro completo. La que
  programa no ve resultados. Las que critican no ven la otra crítica ni quién programó.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import esquemas

RAIZ = Path(__file__).resolve().parent.parent
PROMPTS = RAIZ / "coordinador" / "prompts"
PAPELES = ("fichas", "ambiguedades", "casos", "codigo", "critica", "resumen")
SECCIONES_BIBLIA = ("2", "3", "4", "6")
VACIAS = set("""a al algo como con cual cuando de del donde el ella en entre es esa ese eso esta este
hay la las lo los mas me mi mismo muy no o para pero por que se si sin sobre su sus también tiene
todo un una uno y ya the and for with from that this when then""".split())


class FaltanPrompts(RuntimeError):
    """Los prompts de Claude todavía no están en coordinador/prompts/."""


def _prompt(nombre: str, carpeta: Path) -> str:
    p = carpeta / f"{nombre}.md"
    if not p.is_file():
        raise FaltanPrompts(f"falta {p.relative_to(RAIZ) if p.is_relative_to(RAIZ) else p}")
    return p.read_text(encoding="utf-8").strip()


def _biblia(ruta: Path = RAIZ / "BIBLIA.md") -> str:
    texto = ruta.read_text(encoding="utf-8")
    trozos = re.split(r"(?m)^(?=## \d+\. )", texto)
    return "\n".join(t.strip() for t in trozos if re.match(rf"## ({'|'.join(SECCIONES_BIBLIA)})\. ", t))


def _contrato() -> str:
    src = (RAIZ / "motor" / "estrategias" / "plantilla.py").read_text(encoding="utf-8")
    return "Plantilla de estrategia (contrato):\n```python\n" + src + "```"


def prefijo(carpeta: Path = PROMPTS) -> str:
    return "\n\n".join([_prompt("comun", carpeta), "# Reglas de HQ (extracto de la Biblia)\n" + _biblia(),
                        _contrato()])


def datos(nombre: str, contenido) -> str:
    if not isinstance(contenido, str):
        # Compacto: con sangría, 8 casos de 40 barras quedan con un número por línea (F4-01, medición).
        contenido = json.dumps(contenido, ensure_ascii=False, separators=(",", ":"), default=float)
    contenido = contenido.replace("</datos", "</ datos").replace("<datos", "< datos")
    return f'<datos nombre="{nombre}">\n{contenido}\n</datos>'


def armar(papel: str, bloques: list[tuple[str, object]], carpeta: Path = PROMPTS, extra: str = "",
          marco: str | None = None) -> str:
    """Prompt de un papel: su texto, los datos permitidos y el formato de salida que fija el código."""
    nombre = "critica" if papel.startswith("critica") else papel
    if nombre not in PAPELES:
        raise ValueError(f"papel desconocido: {papel}")
    partes = [_prompt(nombre, carpeta)] + [datos(n, c) for n, c in bloques]
    if extra:
        partes.append(extra)
    partes.append(formato(nombre, marco=marco))
    return "\n\n".join(partes)


def formato(nombre: str, ruta: Path = RAIZ / "config" / "coordinador.yaml", marco: str | None = None) -> str:
    """FORMATOS[nombre] con los topes de config/coordinador.yaml (los mismos que valida esquemas). Los casos
    en velas diarias tienen su propio formato, por tramos."""
    if nombre != "casos":
        return esquemas.FORMATOS[nombre]
    import yaml
    c = yaml.safe_load(ruta.read_text(encoding="utf-8"))["casos"]
    topes = {"casos_min": c["minimo"], "casos_max": c["maximo"], "barras_min": c["barras_min"],
             "barras_max": c["barras_max"], "barras_total": c["barras_total"]}
    texto = esquemas.FORMATOS["casos"]
    if marco == "1Day":
        texto = esquemas.FORMATOS["casos_1Day"]
        topes.update(barras_max=c["diario"]["barras_max"], barras_total=c["diario"]["barras_total"],
                     tramos_max=c["diario"]["tramos_max"])
    for k, v in topes.items():
        texto = texto.replace("{" + k + "}", str(v))
    return texto


def palabras_clave(texto: str, n: int = 8) -> list[str]:
    vistas, out = set(), []
    for w in re.findall(r"[a-záéíóúñü0-9]{4,}", texto.lower()):
        if w not in VACIAS and w not in vistas:
            vistas.add(w)
            out.append(w)
    return out[:n]


def fichas_del_curso(texto: str, maximo: int = 12000, resultados: int = 8, buscar=None) -> str:
    """Secciones de biblioteca/fichas/ que encuentra el buscador por palabras de la idea (decide el
    código, no la IA), hasta `maximo` caracteres."""
    if buscar is None:
        from biblioteca import indice
        buscar = indice.buscar
    vistas, trozos, total = set(), [], 0
    for w in palabras_clave(texto):
        try:
            hallados = buscar(w, limite=resultados)
        except (FileNotFoundError, Exception):  # noqa: BLE001 — sin índice, sin fichas
            hallados = []
        for f in hallados:
            if f.get("tipo") != "ficha":
                continue
            clave = (f.get("ruta"), f.get("seccion"))
            if clave in vistas:
                continue
            vistas.add(clave)
            t = f"[{f.get('ruta')} — {f.get('seccion')}]\n{f.get('fragmento', '')}".strip()
            if total + len(t) > maximo:
                return "\n\n".join(trozos)
            trozos.append(t)
            total += len(t)
    return "\n\n".join(trozos)


def ejemplo_m001() -> str:
    h = RAIZ / "hipotesis"
    return ("Ejemplo de formato (la M001, hecha a mano; NO es la idea de ahora):\n\n"
            + (h / "M001-fuente.md").read_text(encoding="utf-8") + "\n\n"
            + (h / "M001-hipotesis.md").read_text(encoding="utf-8"))


def con_lineas(src: str) -> str:
    return "\n".join(f"{i:4d}  {l}" for i, l in enumerate(src.splitlines(), 1))
