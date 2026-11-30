"""Lectura del código del curso sin ejecutarlo: comentarios, docstrings y funciones (ast)."""

import ast
import io
import re
import tokenize
from dataclasses import dataclass
from pathlib import Path

_MODULO = re.compile(r"^modulo-(\d{2})$")


@dataclass
class Pieza:
    modulo: int
    ruta: str        # relativa a la carpeta del curso: modulo-NN/archivo.py
    funcion: str     # "" para la fila del archivo completo
    linea: int
    titulo: str
    texto: str


def _comentarios(fuente: str) -> list[tuple[int, str]]:
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(fuente).readline):
            if tok.type == tokenize.COMMENT:
                out.append((tok.start[0], tok.string.lstrip("#").strip()))
    except (tokenize.TokenError, SyntaxError):
        pass
    return out


def _palabras(nombre: str) -> str:
    return nombre.replace("_", " ")


def piezas_de_archivo(curso: Path, ruta: Path) -> list[Pieza]:
    modulo = int(_MODULO.match(ruta.parent.name).group(1))
    rel = f"{ruta.parent.name}/{ruta.name}"
    fuente = ruta.read_text(encoding="utf-8")
    comentarios = _comentarios(fuente)
    titulo = comentarios[0][1] if comentarios and comentarios[0][0] <= 2 else ruta.name
    try:
        arbol = ast.parse(fuente)
    except SyntaxError:
        arbol = None

    piezas, nombres = [], []
    doc_archivo = (ast.get_docstring(arbol) or "") if arbol else ""
    if arbol:
        for nodo in ast.walk(arbol):
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                nombres.append(nodo.name)
                ini, fin = nodo.lineno, nodo.end_lineno or nodo.lineno
                coms = [c for (n, c) in comentarios if ini <= n <= fin]
                args = []
                if not isinstance(nodo, ast.ClassDef):
                    args = [a.arg for a in nodo.args.args + nodo.args.kwonlyargs]
                texto = "\n".join(
                    [_palabras(nodo.name), " ".join(args), ast.get_docstring(nodo) or ""] + coms
                )
                piezas.append(Pieza(modulo, rel, nodo.name, ini, nodo.name, texto.strip()))

    texto_archivo = "\n".join(
        [ruta.name, _palabras(ruta.stem), doc_archivo, " ".join(_palabras(n) for n in nombres)]
        + [c for _, c in comentarios]
    )
    piezas.insert(0, Pieza(modulo, rel, "", 1, titulo, texto_archivo.strip()))
    return piezas


def modulos_con_codigo(curso: Path) -> dict[int, list[Path]]:
    out = {}
    if not curso.is_dir():
        return out
    for d in sorted(curso.iterdir()):
        m = _MODULO.match(d.name)
        if m and d.is_dir():
            archivos = sorted(d.glob("*.py"))
            if archivos:
                out[int(m.group(1))] = archivos
    return out


def todas(curso: Path) -> list[Pieza]:
    piezas = []
    for archivos in modulos_con_codigo(curso).values():
        for ruta in archivos:
            piezas.extend(piezas_de_archivo(curso, ruta))
    return piezas
