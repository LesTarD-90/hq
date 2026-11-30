"""Lectura de fichas: encabezado YAML y secciones `## ...`."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import PARA_VALIDOS, PRIORIDADES

SECCIONES = (
    "Idea central",
    "Fórmulas",
    "Reglas prácticas",
    "Errores comunes",
    "Qué cambia en HQ",
    "Funciones del código del curso que se reutilizan",
    "Preguntas abiertas",
)
CAMPOS = ("modulo", "titulo", "nivel", "parte", "url", "prioridad", "para", "requiere", "archivos", "leido")

_NOMBRE = re.compile(r"^modulo-(\d{2})\.md$")


class FichaInvalida(ValueError):
    pass


@dataclass
class Ficha:
    ruta: Path
    meta: dict
    secciones: list = field(default_factory=list)  # [(titulo, texto, linea)]

    @property
    def modulo(self) -> int:
        return int(self.meta["modulo"])


def leer(ruta: Path) -> Ficha:
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n"):
        raise FichaInvalida(f"{ruta.name}: falta el encabezado YAML")
    fin = texto.find("\n---\n", 4)
    if fin < 0:
        raise FichaInvalida(f"{ruta.name}: el encabezado YAML no se cierra")
    meta = yaml.safe_load(texto[4:fin]) or {}
    faltan = [c for c in CAMPOS if c not in meta]
    if faltan:
        raise FichaInvalida(f"{ruta.name}: faltan campos {faltan}")
    m = _NOMBRE.match(ruta.name)
    if not m or int(m.group(1)) != int(meta["modulo"]):
        raise FichaInvalida(f"{ruta.name}: el nombre no coincide con modulo={meta['modulo']}")
    meta["prioridad"] = str(meta["prioridad"]).upper()
    if meta["prioridad"] not in PRIORIDADES:
        raise FichaInvalida(f"{ruta.name}: prioridad {meta['prioridad']!r} no es A, B ni C")
    meta["para"] = list(meta.get("para") or [])
    malos = [p for p in meta["para"] if p not in PARA_VALIDOS]
    if malos:
        raise FichaInvalida(f"{ruta.name}: 'para' no válido: {malos}")

    cuerpo = texto[fin + 5:]
    linea0 = texto[: fin + 5].count("\n") + 1
    secciones, actual, buf, inicio = [], None, [], 0
    for i, linea in enumerate(cuerpo.splitlines()):
        if linea.startswith("## "):
            if actual:
                secciones.append((actual, "\n".join(buf).strip(), inicio))
            actual, buf, inicio = linea[3:].strip(), [], linea0 + i
        elif actual:
            buf.append(linea)
    if actual:
        secciones.append((actual, "\n".join(buf).strip(), inicio))
    return Ficha(ruta, meta, secciones)


def todas(carpeta: Path) -> tuple[list, list]:
    """Devuelve (fichas válidas, errores)."""
    fichas, errores = [], []
    if not carpeta.is_dir():
        return fichas, errores
    for ruta in sorted(carpeta.glob("modulo-*.md")):
        try:
            fichas.append(leer(ruta))
        except (FichaInvalida, yaml.YAMLError) as e:
            errores.append(str(e))
    return fichas, errores


_REF = re.compile(r"([A-Za-z0-9_\-]+\.py):([A-Za-z_]\w*)")


def referencias(f: Ficha) -> tuple[list[str], list[tuple[str, str]]]:
    """(archivos del YAML, pares (archivo, función) citados en el texto de la ficha)."""
    archivos = [str(a) for a in (f.meta.get("archivos") or [])]
    citas = []
    for _, texto, _ in f.secciones:
        for m in _REF.finditer(texto):
            if (m.group(1), m.group(2)) not in citas:
                citas.append((m.group(1), m.group(2)))
    return archivos, citas


def comprobar(f: Ficha, curso: Path) -> list[str]:
    """Avisos por archivos o funciones citados que no existen en curso/modulo-NN/."""
    import ast

    carpeta = curso / f"modulo-{f.modulo:02d}"
    avisos = []
    if not carpeta.is_dir():
        return [f"modulo-{f.modulo:02d}: no hay código del curso para comprobar"]
    archivos, citas = referencias(f)
    for a in archivos:
        if not (carpeta / a).is_file():
            avisos.append(f"modulo-{f.modulo:02d}: 'archivos' cita {a}, que no existe")
    nombres: dict[str, set[str]] = {}
    for archivo, funcion in citas:
        ruta = carpeta / archivo
        if not ruta.is_file():
            avisos.append(f"modulo-{f.modulo:02d}: cita {archivo}:{funcion}, pero {archivo} no existe")
            continue
        if archivo not in nombres:
            try:
                arbol = ast.parse(ruta.read_text(encoding="utf-8"))
                nombres[archivo] = {n.name for n in ast.walk(arbol)
                                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            except SyntaxError:
                nombres[archivo] = set()
        if funcion not in nombres[archivo]:
            avisos.append(f"modulo-{f.modulo:02d}: cita {archivo}:{funcion}, pero esa función no existe")
    return avisos
