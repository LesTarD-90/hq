"""Índice SQLite FTS5 de fichas y código del curso. Se reconstruye entero con `indexar`."""

import os
import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import FICHAS, GLOSARIO, INDICE, codigo, fichas, ruta_curso

ESQUEMA = """
CREATE VIRTUAL TABLE docs USING fts5(
    titulo, texto,
    tipo UNINDEXED, modulo UNINDEXED, ruta UNINDEXED, seccion UNINDEXED, linea UNINDEXED,
    tokenize = 'unicode61 remove_diacritics 2'
);
CREATE TABLE fichas (modulo INTEGER PRIMARY KEY, titulo TEXT, prioridad TEXT, ruta TEXT);
CREATE TABLE ficha_para (modulo INTEGER, para TEXT);
CREATE TABLE meta (clave TEXT PRIMARY KEY, valor TEXT);
"""


def indexar(destino: Path = INDICE, carpeta_fichas: Path = FICHAS, curso: Path | None = None) -> dict:
    curso = curso or ruta_curso()
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".db.nuevo")
    tmp.unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    con.executescript(ESQUEMA)

    lista, errores = fichas.todas(carpeta_fichas)
    for f in lista:
        rel = os.path.relpath(f.ruta, carpeta_fichas.parent.parent)
        con.execute("INSERT INTO fichas VALUES (?,?,?,?)",
                    (f.modulo, f.meta.get("titulo", ""), f.meta["prioridad"], rel))
        con.executemany("INSERT INTO ficha_para VALUES (?,?)", [(f.modulo, p) for p in f.meta["para"]])
        for titulo, texto, linea in f.secciones:
            con.execute("INSERT INTO docs VALUES (?,?,?,?,?,?,?)",
                        (f"{f.meta.get('titulo', '')} — {titulo}", texto, "ficha", f.modulo, rel, titulo, linea))

    piezas = codigo.todas(curso)
    for p in piezas:
        con.execute("INSERT INTO docs VALUES (?,?,?,?,?,?,?)",
                    (p.titulo, p.texto, "funcion" if p.funcion else "archivo",
                     p.modulo, f"biblioteca/curso/{p.ruta}", p.funcion, p.linea))

    resumen = {
        "fichas": len(lista),
        "secciones": sum(len(f.secciones) for f in lista),
        "archivos": sum(1 for p in piezas if not p.funcion),
        "funciones": sum(1 for p in piezas if p.funcion),
        "errores": errores,
    }
    con.executemany("INSERT INTO meta VALUES (?,?)", [
        ("creado", datetime.now(timezone.utc).isoformat(timespec="seconds")),
        ("curso", str(curso)),
    ])
    con.commit()
    con.close()
    os.replace(tmp, destino)
    return resumen


def _normal(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def cargar_glosario(ruta: Path = GLOSARIO) -> dict[str, set[str]]:
    """Pares español↔inglés, en los dos sentidos. Claves y valores normalizados."""
    if not ruta.exists():
        return {}
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    out: dict[str, set[str]] = {}
    for es, ens in datos.items():
        ens = [ens] if isinstance(ens, str) else ens
        for en in ens:
            a, b = _normal(str(es)), _normal(str(en))
            out.setdefault(a, set()).add(b)
            out.setdefault(b, set()).add(a)
    return out


def _termino(t: str) -> str:
    palabras = re.findall(r"\w+", t)
    if len(palabras) == 1:
        return f'"{palabras[0]}"*'
    return '"' + " ".join(palabras) + '"'


# Palabras que no se exigen en la búsqueda por palabras sueltas (sí cuentan en la frase exacta).
VACIAS = frozenset("""a al de del el en es la las lo los o para por que se su un una y
    an and are as at be by for in is it of on or the to with""".split())


def consulta_fts(texto: str, glosario: dict[str, set[str]]) -> str:
    grupos = []
    tokens = re.findall(r"\w+", _normal(texto))
    if any(t not in VACIAS for t in tokens):
        tokens = [t for t in tokens if t not in VACIAS]
    for tok in tokens:
        alternativas = [tok] + sorted(glosario.get(tok, ()))
        grupos.append("(" + " OR ".join(_termino(a) for a in alternativas) + ")")
    return " AND ".join(grupos)


def buscar(texto: str, para: str | None = None, prioridad: str | None = None,
           limite: int = 10, indice: Path = INDICE, glosario: dict | None = None) -> list[dict]:
    if not indice.exists():
        raise FileNotFoundError(f"no existe {indice}; corre `python -m biblioteca indexar`")
    glosario = cargar_glosario() if glosario is None else glosario
    q = consulta_fts(texto, glosario)
    if not q:
        return []
    palabras = re.findall(r"\w+", _normal(texto))
    # Primero lo que trae las palabras juntas y en orden; después el resto.
    consultas = ['"' + " ".join(palabras) + '"*'] if len(palabras) > 1 else []
    consultas.append(q)
    vistos, candidatos = set(), []
    con = sqlite3.connect(f"file:{indice}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        for i, c in enumerate(consultas):
            for f in _consultar(con, c, para, prioridad, max(limite * 5, 50)):
                if f["rowid"] not in vistos:
                    vistos.add(f["rowid"])
                    f["frase"] = i == 0 and len(consultas) > 1
                    candidatos.append(f)
    finally:
        con.close()
    # Orden final: fichas, luego el código de los módulos cuya ficha coincidió, luego el resto.
    # Las fichas se agrupan por módulo: gana el módulo que más trata el tema (la suma de bm25 de
    # todas sus secciones que coinciden), no la sección suelta más corta que lo menciona de paso.
    # Las coincidencias de la frase exacta pesan el doble. El código de esos módulos sigue el mismo
    # orden. Dentro de cada módulo se respeta el orden anterior.
    peso: dict[int, float] = {}
    for f in candidatos:
        if f["tipo"] == "ficha":
            m = int(f["modulo"])
            peso[m] = peso.get(m, 0.0) + (-f["puntaje"]) * (2.0 if f["frase"] else 1.0)
    rango = {m: i for i, m in enumerate(sorted(peso, key=lambda m: -peso[m]))}
    def clave(f):
        m = int(f["modulo"])
        if f["tipo"] == "ficha":
            return (0, rango[m])
        return (1, rango[m]) if m in rango else (2, 0)
    return sorted(candidatos, key=clave)[:limite]


def _consultar(con, q, para, prioridad, limite) -> list[dict]:
    filtros, args = [], [q]
    if para:
        filtros.append("CAST(d.modulo AS INTEGER) IN (SELECT modulo FROM ficha_para WHERE para = ?)")
        args.append(para)
    if prioridad:
        filtros.append("CAST(d.modulo AS INTEGER) IN (SELECT modulo FROM fichas WHERE prioridad = ?)")
        args.append(prioridad.upper())
    donde = "".join(f" AND {f}" for f in filtros)
    args.append(limite)
    filas = con.execute(
        "SELECT d.rowid AS rowid, d.tipo, d.modulo, d.ruta, d.seccion, d.linea, d.titulo,"
        " snippet(docs, 1, '«', '»', '…', 14) AS fragmento, bm25(docs, 5.0, 1.0) AS puntaje"
        f" FROM docs d WHERE docs MATCH ?{donde} ORDER BY puntaje LIMIT ?", args
    ).fetchall()
    return [dict(f) for f in filas]
