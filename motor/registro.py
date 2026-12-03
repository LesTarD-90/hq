"""Registro de intentos en registro.db (F3-01 paso 3). Sin IA.

- hipotesis: se sella antes de su primera corrida y después no cambia (triggers).
- corridas: cada corrida se anota al empezar (`en_curso`) y se cierra una sola vez.
- aperturas: permiso de Lestard para leer el tramo reservado, una por hipótesis, de un solo uso.
- familias_referencia: familias marcadas como referencia (comprar y mantener). Sus hipótesis no
  reciben veredicto, pero sus corridas cuentan como intentos igual que las demás (F3-08).

El número de intentos por conjunto de datos (para el DSR y las correcciones) sale de aquí.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from . import RAIZ

DB = RAIZ / "datos" / "registro.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS hipotesis (
    id TEXT PRIMARY KEY,                -- H0001, H0002...
    familia TEXT NOT NULL,              -- agrupa variantes de una misma idea
    texto TEXT NOT NULL,
    autor TEXT NOT NULL,
    sellada_utc TEXT NOT NULL,
    sha256 TEXT NOT NULL                -- de familia + texto
);
CREATE TRIGGER IF NOT EXISTS hipotesis_sin_cambios BEFORE UPDATE ON hipotesis
BEGIN SELECT RAISE(ABORT, 'una hipótesis sellada no cambia'); END;
CREATE TRIGGER IF NOT EXISTS hipotesis_sin_borrar BEFORE DELETE ON hipotesis
BEGIN SELECT RAISE(ABORT, 'una hipótesis sellada no se borra'); END;

CREATE TABLE IF NOT EXISTS corridas (
    id INTEGER PRIMARY KEY,
    hipotesis_id TEXT NOT NULL REFERENCES hipotesis(id),
    inicio_utc TEXT NOT NULL,
    fin_utc TEXT,
    duracion_s REAL,
    parametros TEXT NOT NULL,           -- JSON
    datos TEXT NOT NULL,                -- JSON: símbolos, marco, desde, hasta, ajuste
    conjunto TEXT NOT NULL,             -- base@sha:símbolos/marco (para contar intentos)
    tramo TEXT NOT NULL CHECK (tramo IN ('trabajo', 'reservado', 'simulado')),
    apertura_id INTEGER REFERENCES aperturas(id),
    semilla INTEGER,
    commit_git TEXT NOT NULL,
    python TEXT NOT NULL,
    requisitos_sha256 TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('en_curso', 'ok', 'rechazada', 'error')),
    resultado TEXT                      -- JSON
);
CREATE INDEX IF NOT EXISTS corridas_conjunto ON corridas (conjunto, estado);
CREATE TRIGGER IF NOT EXISTS corridas_se_cierran_una_vez BEFORE UPDATE ON corridas
WHEN OLD.estado != 'en_curso'
BEGIN SELECT RAISE(ABORT, 'una corrida cerrada no cambia'); END;
CREATE TRIGGER IF NOT EXISTS corridas_sin_borrar BEFORE DELETE ON corridas
BEGIN SELECT RAISE(ABORT, 'las corridas no se borran: cada intento cuenta'); END;
CREATE TRIGGER IF NOT EXISTS corridas_hipotesis_sellada BEFORE INSERT ON corridas
WHEN (SELECT COUNT(*) FROM hipotesis WHERE id = NEW.hipotesis_id) = 0
BEGIN SELECT RAISE(ABORT, 'la hipótesis debe estar sellada antes de correr'); END;

-- F4-01 (ajuste 6 de Claude): una variante de una hipótesis no puede tener más de una corrida
-- terminada (ok o rechazada) ni en curso en el tramo de trabajo de un mismo conjunto, pase lo que
-- pase con reinicios y reintentos. Una corrida que quedó en curso por una caída se cierra como
-- 'error' (no cuenta como intento) y entonces se puede volver a correr.
CREATE TRIGGER IF NOT EXISTS corridas_un_intento_por_variante BEFORE INSERT ON corridas
WHEN NEW.tramo = 'trabajo' AND EXISTS (
    SELECT 1 FROM corridas WHERE hipotesis_id = NEW.hipotesis_id AND conjunto = NEW.conjunto
    AND tramo = 'trabajo' AND parametros = NEW.parametros AND estado IN ('ok', 'rechazada', 'en_curso'))
BEGIN SELECT RAISE(ABORT, 'esta variante ya tiene una corrida en el tramo de trabajo'); END;

-- F4-01: curva de capital diaria de cada corrida (bruta, neta y referencia), para un panel. float32
-- comprimido con zlib; ~25-30 KB por corrida de 9 años. Solo de inserción, como el resto.
CREATE TABLE IF NOT EXISTS curvas (
    corrida_id INTEGER PRIMARY KEY REFERENCES corridas(id),
    puntos INTEGER NOT NULL,
    fechas BLOB NOT NULL,
    bruta BLOB NOT NULL,
    neta BLOB NOT NULL,
    referencia BLOB NOT NULL
);
CREATE TRIGGER IF NOT EXISTS curvas_sin_cambios BEFORE UPDATE ON curvas
BEGIN SELECT RAISE(ABORT, 'una curva guardada no cambia'); END;
CREATE TRIGGER IF NOT EXISTS curvas_sin_borrar BEFORE DELETE ON curvas
BEGIN SELECT RAISE(ABORT, 'las curvas no se borran'); END;

CREATE TABLE IF NOT EXISTS aperturas (
    id INTEGER PRIMARY KEY,
    hipotesis_id TEXT NOT NULL UNIQUE REFERENCES hipotesis(id),
    quien TEXT NOT NULL,
    motivo TEXT NOT NULL,
    abierta_utc TEXT NOT NULL,
    usada_en_corrida INTEGER REFERENCES corridas(id)
);
CREATE TABLE IF NOT EXISTS familias_referencia (
    familia TEXT PRIMARY KEY,
    motivo TEXT NOT NULL,
    marcada_utc TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS familias_referencia_sin_cambios BEFORE UPDATE ON familias_referencia
BEGIN SELECT RAISE(ABORT, 'una marca de referencia no cambia'); END;
CREATE TRIGGER IF NOT EXISTS familias_referencia_sin_borrar BEFORE DELETE ON familias_referencia
BEGIN SELECT RAISE(ABORT, 'una marca de referencia no se borra'); END;

CREATE TRIGGER IF NOT EXISTS aperturas_sin_borrar BEFORE DELETE ON aperturas
BEGIN SELECT RAISE(ABORT, 'las aperturas no se borran'); END;
CREATE TRIGGER IF NOT EXISTS aperturas_un_uso BEFORE UPDATE ON aperturas
WHEN OLD.usada_en_corrida IS NOT NULL OR NEW.id != OLD.id OR NEW.hipotesis_id != OLD.hipotesis_id
     OR NEW.quien != OLD.quien OR NEW.motivo != OLD.motivo OR NEW.abierta_utc != OLD.abierta_utc
BEGIN SELECT RAISE(ABORT, 'una apertura se usa una sola vez y no cambia'); END;
"""


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def abrir(ruta: Path | str = DB) -> sqlite3.Connection:
    con = sqlite3.connect(str(ruta), timeout=30)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=30000")
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(ESQUEMA)
    return con


def sellar(con, familia: str, texto: str, autor: str) -> str:
    """Sella una hipótesis nueva y devuelve su id. Si el mismo texto ya existe, devuelve ese id."""
    h = hashlib.sha256(f"{familia}\n{texto}".encode()).hexdigest()
    previa = con.execute("SELECT id FROM hipotesis WHERE sha256=?", (h,)).fetchone()
    if previa:
        return previa[0]
    n = con.execute("SELECT COUNT(*) FROM hipotesis").fetchone()[0] + 1
    hid = f"H{n:04d}"
    with con:
        con.execute("INSERT INTO hipotesis VALUES (?,?,?,?,?,?)", (hid, familia, texto, autor, _ahora(), h))
    return hid


def marcar_referencia(con, familia: str, motivo: str) -> None:
    """Marca una familia como referencia (sus hipótesis no reciben veredicto). Idempotente."""
    if not motivo.strip():
        raise ValueError("hace falta un motivo")
    with con:
        con.execute("INSERT OR IGNORE INTO familias_referencia VALUES (?,?,?)", (familia, motivo.strip(), _ahora()))


def es_referencia(con, hipotesis_id: str) -> bool:
    return con.execute("SELECT 1 FROM hipotesis h JOIN familias_referencia f ON f.familia = h.familia"
                       " WHERE h.id=?", (hipotesis_id,)).fetchone() is not None


def empezar(con, hipotesis_id: str, *, parametros: dict, datos: dict, conjunto: str, tramo: str,
            commit_git: str, python: str, requisitos_sha256: str, semilla: int | None = None,
            apertura_id: int | None = None) -> int:
    with con:
        if tramo == "reservado":
            fila = con.execute("SELECT hipotesis_id, usada_en_corrida FROM aperturas WHERE id=?",
                               (apertura_id,)).fetchone()
            if not fila or fila[0] != hipotesis_id or fila[1] is not None:
                raise PermissionError("sin apertura válida para el tramo reservado")
        cur = con.execute(
            "INSERT INTO corridas (hipotesis_id, inicio_utc, parametros, datos, conjunto, tramo,"
            " apertura_id, semilla, commit_git, python, requisitos_sha256, estado)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?, 'en_curso')",
            (hipotesis_id, _ahora(), json.dumps(parametros, sort_keys=True), json.dumps(datos, sort_keys=True),
             conjunto, tramo, apertura_id, semilla, commit_git, python, requisitos_sha256))
        cid = cur.lastrowid
        if tramo == "reservado":
            con.execute("UPDATE aperturas SET usada_en_corrida=? WHERE id=?", (cid, apertura_id))
    return cid


def cerrar(con, corrida_id: int, estado: str, resultado: dict, duracion_s: float) -> None:
    with con:
        con.execute("UPDATE corridas SET estado=?, resultado=?, fin_utc=?, duracion_s=? WHERE id=?",
                    (estado, json.dumps(resultado, sort_keys=True, default=float), _ahora(), duracion_s, corrida_id))


def cerrar_colgadas(con, hipotesis_id: str, motivo: str = "HQ se reinició a mitad de la corrida") -> list[int]:
    """Cierra como 'error' las corridas que quedaron en curso (no cuentan como intentos)."""
    ids = [r[0] for r in con.execute("SELECT id FROM corridas WHERE hipotesis_id=? AND estado='en_curso'",
                                     (hipotesis_id,))]
    for cid in ids:
        cerrar(con, cid, "error", {"motivo": motivo}, 0.0)
    return ids


def corridas_de(con, hipotesis_id: str, tramo: str = "trabajo") -> list[dict]:
    return [{"id": i, "parametros": json.loads(p), "estado": e, "conjunto": c, "inicio_utc": t,
             "resultado": json.loads(r) if r else None}
            for i, p, e, c, t, r in con.execute(
                "SELECT id, parametros, estado, conjunto, inicio_utc, resultado FROM corridas"
                " WHERE hipotesis_id=? AND tramo=? ORDER BY id", (hipotesis_id, tramo))]


def intentos_desde(con, desde_utc: str, hasta_utc: str) -> dict[str, int]:
    """Variantes empezadas en el tramo de trabajo en [desde, hasta), por conjunto (tope nocturno)."""
    return {c: n for c, n in con.execute(
        "SELECT conjunto, COUNT(*) FROM corridas WHERE tramo='trabajo' AND estado != 'error'"
        " AND inicio_utc >= ? AND inicio_utc < ? GROUP BY conjunto", (desde_utc, hasta_utc))}


def guardar_curva(con, corrida_id: int, curva: dict) -> None:
    import zlib

    import numpy as np
    z = lambda a: zlib.compress(np.asarray(a, dtype="<f4").tobytes(), 9)  # noqa: E731
    with con:
        con.execute("INSERT INTO curvas VALUES (?,?,?,?,?,?)",
                    (corrida_id, len(curva["fechas"]), zlib.compress("\n".join(curva["fechas"]).encode(), 9),
                     z(curva["bruta"]), z(curva["neta"]), z(curva["referencia"])))


def leer_curva(con, corrida_id: int) -> dict | None:
    import zlib

    import numpy as np
    f = con.execute("SELECT fechas, bruta, neta, referencia FROM curvas WHERE corrida_id=?", (corrida_id,)).fetchone()
    if not f:
        return None
    a = lambda b: np.frombuffer(zlib.decompress(b), dtype="<f4").astype(float)  # noqa: E731
    return {"fechas": zlib.decompress(f[0]).decode().split("\n"), "bruta": a(f[1]), "neta": a(f[2]),
            "referencia": a(f[3])}


def intentos(con, conjunto: str) -> int:
    """Corridas terminadas (ok o rechazadas) sobre un conjunto de datos: la N del DSR."""
    return con.execute("SELECT COUNT(*) FROM corridas WHERE conjunto=? AND estado IN ('ok','rechazada')",
                       (conjunto,)).fetchone()[0]


def abrir_reservado(con, hipotesis_id: str, quien: str, motivo: str) -> int:
    """Solo la llama el comando interactivo de Lestard (`python -m motor abrir-reservado`)."""
    if not motivo.strip():
        raise ValueError("hace falta un motivo")
    with con:
        if not con.execute("SELECT 1 FROM hipotesis WHERE id=?", (hipotesis_id,)).fetchone():
            raise ValueError(f"no existe la hipótesis {hipotesis_id}")
        cur = con.execute("INSERT INTO aperturas (hipotesis_id, quien, motivo, abierta_utc) VALUES (?,?,?,?)",
                          (hipotesis_id, quien, motivo.strip(), _ahora()))
    return cur.lastrowid


def apertura_valida(con, apertura_id: int) -> bool:
    f = con.execute("SELECT usada_en_corrida FROM aperturas WHERE id=?", (apertura_id,)).fetchone()
    return bool(f) and f[0] is None


def presupuesto(anios: float, sharpe_meta_anual: float = 1.0) -> int:
    """Intentos N con los que Y_min = (M_N / meta)^2 todavía cabe en `anios` de datos (F3-06)."""
    from .metricas import anios_minimos
    if anios_minimos(2, sharpe_meta_anual) > anios:
        return 1
    bajo, alto = 2, 2
    while anios_minimos(alto, sharpe_meta_anual) <= anios and alto < 10 ** 9:
        bajo, alto = alto, alto * 2
    while alto - bajo > 1:
        medio = (bajo + alto) // 2
        if anios_minimos(medio, sharpe_meta_anual) <= anios:
            bajo = medio
        else:
            alto = medio
    return bajo


def uso_por_conjunto(con, sharpe_meta_anual: float = 1.0) -> list[dict]:
    """Por conjunto de datos: intentos usados y presupuesto según los años de sus corridas."""
    out = []
    for conjunto, n, anios in con.execute(
            "SELECT conjunto, SUM(estado IN ('ok','rechazada')), MAX(json_extract(resultado, '$.resumen.anios'))"
            " FROM corridas WHERE tramo != 'simulado' GROUP BY conjunto ORDER BY conjunto"):
        out.append({"conjunto": conjunto, "usados": int(n or 0), "anios": anios,
                    "presupuesto": presupuesto(anios, sharpe_meta_anual) if anios else None})
    return out


def sharpes_por_periodo(con, conjunto: str) -> list[float]:
    """Sharpe por periodo de las corridas terminadas de un conjunto (para la sd del DSR)."""
    out = []
    for sr, periodos, anios in con.execute(
            "SELECT json_extract(resultado,'$.resumen.sharpe.valor'), json_extract(resultado,'$.resumen.periodos'),"
            " json_extract(resultado,'$.resumen.anios') FROM corridas WHERE conjunto=? AND estado IN ('ok','rechazada')",
            (conjunto,)):
        if sr is not None and periodos and anios:
            out.append(sr / (periodos / anios) ** 0.5)
    return out
