"""Registro de gasto en registro.db y topes mensuales (mes calendario de Nueva York).

En la fase 1 el servicio solo LEE el gasto y manda avisos; el router (llm.pedir, paso 4)
es quien registra cada llamada y bloquea antes de pasar el tope.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

RAIZ = Path(__file__).resolve().parent.parent
DB_POR_DEFECTO = RAIZ / "datos" / "registro.db"
PRESUPUESTO_POR_DEFECTO = RAIZ / "config" / "presupuesto.yaml"
NY = ZoneInfo("America/New_York")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS llamadas (
    id INTEGER PRIMARY KEY,
    ts_utc TEXT NOT NULL,
    mes_ny TEXT NOT NULL,                 -- 'AAAA-MM' en hora de Nueva York
    proveedor TEXT NOT NULL,              -- anthropic | openai | gemini
    modelo TEXT NOT NULL,
    tarea TEXT NOT NULL,
    estado TEXT NOT NULL,                 -- ok | bloqueada | error
    tokens_entrada INTEGER NOT NULL DEFAULT 0,
    tokens_salida INTEGER NOT NULL DEFAULT 0,
    tokens_cache_lectura INTEGER NOT NULL DEFAULT 0,
    tokens_cache_escritura INTEGER NOT NULL DEFAULT 0,
    costo_estimado_usd REAL,
    costo_usd REAL NOT NULL DEFAULT 0,
    usa_reserva INTEGER NOT NULL DEFAULT 0,
    detalle TEXT
);
CREATE INDEX IF NOT EXISTS llamadas_mes ON llamadas (mes_ny, proveedor);
CREATE TABLE IF NOT EXISTS avisos_gasto (
    mes_ny TEXT NOT NULL,
    proveedor TEXT NOT NULL,
    umbral INTEGER NOT NULL,              -- 80 | 100
    ts_utc TEXT NOT NULL,
    PRIMARY KEY (mes_ny, proveedor, umbral)
);
"""


def abrir(ruta: Path | str = DB_POR_DEFECTO) -> sqlite3.Connection:
    conn = sqlite3.connect(str(ruta), timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.executescript(ESQUEMA)
    return conn


def mes_ny(ahora: datetime | None = None) -> str:
    ahora = ahora or datetime.now(timezone.utc)
    return ahora.astimezone(NY).strftime("%Y-%m")


def leer_presupuesto(ruta: Path | str = PRESUPUESTO_POR_DEFECTO) -> dict:
    datos = yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))
    topes = {k: float(v) for k, v in datos["topes_mensuales_usd"].items()}
    return {"topes": topes, "reserva": float(datos["reserva_usd"]),
            "avisos": sorted(int(x) for x in datos["avisos_porcentaje"])}


def gasto_mes(conn: sqlite3.Connection, mes: str) -> dict[str, float]:
    """Gasto real del mes por proveedor, sin contar lo cargado a la reserva."""
    filas = conn.execute(
        "SELECT proveedor, COALESCE(SUM(costo_usd), 0) FROM llamadas "
        "WHERE mes_ny = ? AND usa_reserva = 0 GROUP BY proveedor", (mes,)).fetchall()
    return {p: float(c) for p, c in filas}


def reserva_usada(conn: sqlite3.Connection, mes: str) -> float:
    (c,) = conn.execute("SELECT COALESCE(SUM(costo_usd), 0) FROM llamadas "
                        "WHERE mes_ny = ? AND usa_reserva = 1", (mes,)).fetchone()
    return float(c)


def avisos_pendientes(conn: sqlite3.Connection, presupuesto: dict, mes: str) -> list[dict]:
    """Umbrales cruzados este mes que todavía no se avisaron. Marca cada uno como avisado,
    de forma atómica (INSERT OR IGNORE), así cada aviso sale una sola vez por mes."""
    gasto = gasto_mes(conn, mes)
    nuevos = []
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for proveedor, tope in presupuesto["topes"].items():
        g = gasto.get(proveedor, 0.0)
        for umbral in presupuesto["avisos"]:
            if tope > 0 and g >= tope * umbral / 100:
                cur = conn.execute("INSERT OR IGNORE INTO avisos_gasto VALUES (?, ?, ?, ?)",
                                   (mes, proveedor, umbral, ahora))
                if cur.rowcount == 1:
                    nuevos.append({"mes": mes, "proveedor": proveedor, "umbral": umbral, "gasto": g, "tope": tope})
    conn.commit()
    return nuevos


def desmarcar_aviso(conn: sqlite3.Connection, aviso: dict) -> None:
    """Deshace la marca de un aviso que no se pudo enviar, para reintentarlo."""
    conn.execute("DELETE FROM avisos_gasto WHERE mes_ny = ? AND proveedor = ? AND umbral = ?",
                 (aviso["mes"], aviso["proveedor"], aviso["umbral"]))
    conn.commit()


def texto_gasto(conn: sqlite3.Connection, presupuesto: dict, mes: str) -> str:
    gasto = gasto_mes(conn, mes)
    lineas = [f"Gasto de IA — {mes} (mes de Nueva York)"]
    total = 0.0
    for proveedor, tope in presupuesto["topes"].items():
        g = gasto.get(proveedor, 0.0)
        total += g
        pct = 100 * g / tope if tope else 0
        marca = "  BLOQUEADO" if g >= tope else ("  aviso" if pct >= 80 else "")
        lineas.append(f"• {proveedor}: ${g:.4f} de ${tope:.0f} ({pct:.1f}%){marca}")
    r = reserva_usada(conn, mes)
    lineas.append(f"• reserva: ${r:.4f} de ${presupuesto['reserva']:.0f} (solo con tu comando)")
    lineas.append(f"Total: ${total + r:.4f}")
    (n,) = conn.execute("SELECT COUNT(*) FROM llamadas WHERE mes_ny = ?", (mes,)).fetchone()
    lineas.append(f"Llamadas este mes: {n}")
    return "\n".join(lineas)
