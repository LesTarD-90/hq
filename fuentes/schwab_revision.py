"""Revisión de la base de Schwab y comparación con lab_velas (F3-10).

- Los precios se leen solo con `motor.datos.cargar` (sin apertura): nunca del tramo reservado.
- Del tramo reservado solo se miran fechas (primera, última, cuántas, huecos), con una consulta que
  no pide ninguna columna de precio.
- Si los precios vienen ajustados se comprueba con los datos, no se supone.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import numpy as np

from motor import datos

SIMBOLOS = ("SPY", "QQQ", "IXUS", "BIL", "BND", "GLD")
EN_LAS_DOS = ("SPY", "QQQ")                       # los que también están en lab_velas.db
DIVIDENDOS_FALTANTES_LAB_VELAS = ("2016-03-18", "2018-06-15")
DIVISION_QQQ = "2000-03-20"                       # 2 por 1
HUECO_DIAS = 4                                    # más de 4 días naturales sin sesión = hueco


def _base(base: Path | None, cfg: dict) -> Path:
    return base or datos.base_de("schwab", cfg)[0]


def _cargar(simbolo, cfg, base, desde=None):
    # Con `base` explícita no se comprueba el sha256 (sirve antes de anotarlo); el corte sí se aplica.
    return datos.cargar(simbolo, "1Day", desde, fuente="schwab", config=cfg, base=base)


def _huecos(fechas: list[str]) -> list[list]:
    d = [date.fromisoformat(f) for f in fechas]
    return [[str(a), str(b), (b - a).days] for a, b in zip(d[:-1], d[1:]) if (b - a).days > HUECO_DIAS]


def _fechas(con, simbolo, corte) -> tuple[list[str], list[str]]:
    """Solo fechas: las del tramo de trabajo y las del reservado, sin leer ningún precio."""
    filas = [r[0][:10] for r in con.execute(
        "SELECT inicio FROM velas WHERE simbolo=? AND marco='1Day' ORDER BY inicio", (simbolo,))]
    return [f for f in filas if f < corte], [f for f in filas if f >= corte]


def revisar(base: Path | None = None) -> dict:
    cfg = datos.leer_config()
    base = _base(base, cfg)
    corte = cfg["corte_reservado"]
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    out = {"base": str(base), "corte_reservado": corte, "simbolos": {}}
    try:
        horas = dict(con.execute("SELECT simbolo, horas_utc FROM respuestas"))
        for s in SIMBOLOS:
            trabajo, reservado = _fechas(con, s, corte)
            if not trabajo:
                out["simbolos"][s] = {"sin_datos": True}
                continue
            out["simbolos"][s] = {
                "primera": trabajo[0], "ultima_trabajo": trabajo[-1], "velas_trabajo": len(trabajo),
                "huecos_trabajo": _huecos(trabajo),
                "reservado": {"velas": len(reservado), "primera": reservado[0] if reservado else None,
                              "ultima": reservado[-1] if reservado else None,
                              "huecos": _huecos(reservado)},
                "horas_utc_de_datetime": horas.get(s),
            }
    finally:
        con.close()

    # Ajuste por divisiones: el 2 por 1 de QQQ. Sin ajustar, el cierre cae a la mitad ese día.
    q = _cargar("QQQ", cfg, base, "2000-03-01")
    i = int(np.searchsorted(q.fecha, DIVISION_QQQ))
    out["division_qqq_2000_03_20"] = (
        {"fecha": str(q.fecha[i]), "cierre_antes": float(q.c[i - 1]), "cierre": float(q.c[i]),
         "razon": float(q.c[i] / q.c[i - 1]),
         "lectura": "ajustado por divisiones" if q.c[i] / q.c[i - 1] > 0.75 else "SIN ajustar por divisiones"}
        if 0 < i < len(q) and q.fecha[i] == DIVISION_QQQ else {"sin_dato": True})

    # Dividendos sin depender de otra base: BIL paga cada mes. Sin ajustar, su precio se queda en una
    # banda estrecha (sube y cae en cada pago); ajustado, sube con el rendimiento de las letras.
    b = _cargar("BIL", cfg, base, "2016-01-01")
    out["bil_2016_a_corte"] = {"cierre_inicio": float(b.c[0]), "cierre_fin": float(b.c[-1]),
                               "cambio": float(b.c[-1] / b.c[0] - 1), "min": float(b.c.min()), "max": float(b.c.max()),
                               "nota": "BIL rindió ~1.5 %/año en 2016-2024: ajustado ⇒ +12 % o más; sin ajustar ⇒ casi plano"}
    return out


def comparar(base: Path | None = None) -> dict:
    """SPY y QQQ contra lab_velas.db, solo en el tramo de trabajo (2016-01-04 a 2024-11-27)."""
    cfg = datos.leer_config()
    base = _base(base, cfg)
    out = {"tramo": "trabajo (hasta el día anterior al corte)", "simbolos": {}}
    for s in EN_LAS_DOS:
        a = datos.cargar(s, "1Day", config=cfg)                      # lab_velas, sin reservado
        w = _cargar(s, cfg, base, str(a.fecha[0]))
        fa, fw = set(a.fecha.tolist()), set(w.fecha.tolist())
        comunes = sorted(fa & fw)
        ia = {f: k for k, f in enumerate(a.fecha)}
        iw = {f: k for k, f in enumerate(w.fecha)}
        ca = np.array([a.c[ia[f]] for f in comunes])
        cw = np.array([w.c[iw[f]] for f in comunes])
        dif_pb = 1e4 * (cw / ca - 1)
        # Retornos diarios: si una base está ajustada por dividendos y la otra no, difieren solo en
        # los días ex-dividendo (por el tamaño del dividendo).
        ra, rw = ca[1:] / ca[:-1] - 1, cw[1:] / cw[:-1] - 1
        drt = 1e4 * (rw - ra)
        grandes = np.flatnonzero(np.abs(drt) > 1)
        log_razon = np.log(cw / ca)
        anios = (date.fromisoformat(comunes[-1]) - date.fromisoformat(comunes[0])).days / 365.25
        dias = {}
        for f in DIVIDENDOS_FALTANTES_LAB_VELAS:
            if f in iw and f in ia:
                k = comunes.index(f)
                dias[f] = {"dif_retorno_pb": float(drt[k - 1]), "ret_schwab_pb": float(1e4 * rw[k - 1]),
                           "ret_lab_velas_pb": float(1e4 * ra[k - 1])}
        out["simbolos"][s] = {
            "dias_comunes": len(comunes), "solo_lab_velas": sorted(fa - fw)[:20], "n_solo_lab_velas": len(fa - fw),
            "solo_schwab": sorted(fw - fa)[:20], "n_solo_schwab": len(fw - fa),
            "cierres_dif_mayor_1pb": int(np.sum(np.abs(dif_pb) > 1)),
            "cierre_dif_pb": {"primera": float(dif_pb[0]), "ultima": float(dif_pb[-1]),
                              "max_abs": float(np.max(np.abs(dif_pb)))},
            "deriva_log_razon_por_anio": float((log_razon[-1] - log_razon[0]) / anios),
            "retornos_dif_mayor_1pb": int(len(grandes)),
            "retornos_dif_mayores": [[comunes[k + 1], round(float(drt[k]), 2)]
                                     for k in grandes[np.argsort(-np.abs(drt[grandes]))][:25]],
            "dividendos_que_le_faltan_a_lab_velas": dias,
        }
    return out
