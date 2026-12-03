"""Estado del Coordinador en datos/coordinador.db (F4-01).

Aparte de registro.db: el registro solo admite agregar, y el estado de una idea cambia. Un panel
puede leer estas tablas en solo lectura sin tocar el Coordinador:
- ideas: una fila por idea, con el paso en que va y su estado.
- pasos: una fila por cada intento de cada paso (la "caja negra" de la idea).
- modo_aprobacion: historial de /modo.
- hipotesis_spec: la spec JSON de cada hipótesis sellada (instrumentos, indicadores, reglas, variantes).
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DB = RAIZ / "datos" / "coordinador.db"
IDEAS = RAIZ / "datos" / "ideas"
HIPOTESIS = RAIZ / "datos" / "hipotesis"

PASOS = ("fichas", "ambiguedades", "aprobacion", "casos", "codigo", "comprobaciones", "confirmacion",
         "sello", "corrida", "critica", "resumen", "salida")
ESTADOS = ("en_curso", "esperando_aprobacion", "esperando_confirmacion", "esperando_cupo",
           "esperando_reintento", "necesita_lestard", "fallo_tecnico", "detenida_por_gasto",
           "rechazada_por_lestard", "cancelada", "terminada")
FINALES = ("necesita_lestard", "fallo_tecnico", "rechazada_por_lestard", "cancelada", "terminada")
MODOS = ("normal", "confirmar_todas")

ESQUEMA = f"""
CREATE TABLE IF NOT EXISTS ideas (
    id TEXT PRIMARY KEY,                  -- I0001...
    origen TEXT NOT NULL CHECK (origen IN ('lestard', 'ia')),
    texto TEXT NOT NULL,
    recibida_utc TEXT NOT NULL,
    paso TEXT NOT NULL CHECK (paso IN {PASOS!r}),
    estado TEXT NOT NULL CHECK (estado IN {ESTADOS!r}),
    ensayo INTEGER NOT NULL DEFAULT 0,    -- 1: datos simulados, no cuenta como intento
    hipotesis_id TEXT,
    conjunto TEXT,
    vueltas_fichas INTEGER NOT NULL DEFAULT 0,
    arreglos INTEGER NOT NULL DEFAULT 0,
    tope_extra_usd REAL NOT NULL DEFAULT 0,
    gasto_usd REAL NOT NULL DEFAULT 0,
    fallos_ia INTEGER NOT NULL DEFAULT 0,   -- fallos seguidos de una IA en el paso actual
    en_revision INTEGER NOT NULL DEFAULT 0,
    espera_hasta_utc TEXT,
    motivo TEXT,
    actualizada_utc TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pasos (
    id INTEGER PRIMARY KEY,
    idea_id TEXT NOT NULL REFERENCES ideas(id),
    paso TEXT NOT NULL,
    intento INTEGER NOT NULL,
    inicio_utc TEXT NOT NULL,
    fin_utc TEXT,
    estado TEXT NOT NULL CHECK (estado IN ('en_curso', 'ok', 'error')),
    entrada_sha256 TEXT,
    salida_sha256 TEXT,
    llamadas TEXT,                        -- JSON: ids de registro.db/llamadas y costo
    trabajos TEXT,                        -- JSON: ids de trabajos de hq-caja
    error TEXT
);
CREATE INDEX IF NOT EXISTS pasos_idea ON pasos (idea_id, id);
CREATE TABLE IF NOT EXISTS modo_aprobacion (
    id INTEGER PRIMARY KEY,
    desde_utc TEXT NOT NULL,
    regla TEXT NOT NULL CHECK (regla IN {MODOS!r}),
    quien TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS hipotesis_spec (
    hipotesis_id TEXT PRIMARY KEY,
    idea_id TEXT NOT NULL,
    spec TEXT NOT NULL
);
"""


def ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def abrir(ruta: Path | str = DB) -> sqlite3.Connection:
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(ruta), timeout=30, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=30000")
    con.executescript(ESQUEMA)
    return con


def nueva_idea(con, texto: str, origen: str = "lestard", ensayo: bool = False) -> str:
    with con:
        n = con.execute("SELECT COUNT(*) FROM ideas").fetchone()[0] + 1
        iid = f"I{n:04d}"
        t = ahora()
        con.execute("INSERT INTO ideas (id, origen, texto, recibida_utc, paso, estado, ensayo, actualizada_utc)"
                    " VALUES (?,?,?,?, 'fichas', 'en_curso', ?, ?)", (iid, origen, texto, t, int(ensayo), t))
    return iid


def idea(con, iid: str) -> dict | None:
    f = con.execute("SELECT * FROM ideas WHERE id=?", (iid,)).fetchone()
    return dict(f) if f else None


def actualizar(con, iid: str, **campos) -> None:
    if "paso" in campos and campos["paso"] not in PASOS:
        raise ValueError(f"paso desconocido: {campos['paso']}")
    if "estado" in campos and campos["estado"] not in ESTADOS:
        raise ValueError(f"estado desconocido: {campos['estado']}")
    campos["actualizada_utc"] = ahora()
    with con:
        con.execute(f"UPDATE ideas SET {', '.join(f'{k}=?' for k in campos)} WHERE id=?", (*campos.values(), iid))


def empezar_paso(con, iid: str, paso: str, entrada_sha256: str | None = None) -> int:
    with con:
        n = con.execute("SELECT COUNT(*) FROM pasos WHERE idea_id=? AND paso=?", (iid, paso)).fetchone()[0] + 1
        cur = con.execute("INSERT INTO pasos (idea_id, paso, intento, inicio_utc, estado, entrada_sha256)"
                          " VALUES (?,?,?,?, 'en_curso', ?)", (iid, paso, n, ahora(), entrada_sha256))
    return cur.lastrowid


def cerrar_paso(con, pid: int, estado: str, *, salida_sha256=None, llamadas=None, trabajos=None, error=None) -> None:
    with con:
        con.execute("UPDATE pasos SET estado=?, fin_utc=?, salida_sha256=?, llamadas=?, trabajos=?, error=?"
                    " WHERE id=?", (estado, ahora(), salida_sha256, json.dumps(llamadas) if llamadas else None,
                                   json.dumps(trabajos) if trabajos else None, error, pid))


def cerrar_pasos_colgados(con) -> int:
    """Al arrancar: los pasos que quedaron en curso por una caída se cierran como error."""
    with con:
        return con.execute("UPDATE pasos SET estado='error', fin_utc=?, error='HQ se reinició'"
                           " WHERE estado='en_curso'", (ahora(),)).rowcount


def modo(con, por_defecto: str = "normal") -> str:
    f = con.execute("SELECT regla FROM modo_aprobacion ORDER BY id DESC LIMIT 1").fetchone()
    return f[0] if f else por_defecto


def cambiar_modo(con, regla: str, quien: str = "Lestard (Telegram)") -> None:
    if regla not in MODOS:
        raise ValueError(f"modo desconocido: {regla}; use {', '.join(MODOS)}")
    with con:
        con.execute("INSERT INTO modo_aprobacion (desde_utc, regla, quien) VALUES (?,?,?)", (ahora(), regla, quien))


def guardar_spec(con, hipotesis_id: str, iid: str, spec: dict) -> None:
    with con:
        con.execute("INSERT OR IGNORE INTO hipotesis_spec VALUES (?,?,?)",
                    (hipotesis_id, iid, json.dumps(spec, sort_keys=True, ensure_ascii=False)))


def cola(con) -> list[dict]:
    return [dict(f) for f in con.execute("SELECT * FROM ideas ORDER BY id")]


def pendientes(con, ahora_utc: str | None = None) -> list[dict]:
    """Ideas que pueden avanzar ahora, en orden de llegada."""
    t = ahora_utc or ahora()
    return [dict(f) for f in con.execute(
        "SELECT * FROM ideas WHERE estado='en_curso'"
        " OR (estado IN ('esperando_confirmacion','esperando_reintento','esperando_cupo')"
        "     AND COALESCE(espera_hasta_utc, '') <= ?)"
        " ORDER BY id", (t,))]
