"""F3-07 D: recalculo INFORMATIVO de la H0001 y la H0002 con el motor corregido (no es una corrida
ni un intento, y no registra nada).

Uso (como hq, en /home/hq/HQ): venv/bin/python scripts/recalculo_f307.py
Lee las decisiones que devolvió el sandbox en los trabajos originales (no vuelve a correr ninguna
estrategia), las evalúa con `corrida.evaluar_lote` y pone al lado lo que guardó el registro. El
registro se abre solo para leer.
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/hq/HQ")
from motor import RAIZ, corrida, datos  # noqa: E402

HECHO = Path("/var/lib/hq-caja/hecho")
CASOS = [
    {"hipotesis": "H0001", "trabajo": "20261130034707-e781407f", "simbolo": "SPY", "marco": "1Day",
     "parametros": [{}], "corridas": [1], "walk_forward": False},
    {"hipotesis": "H0002", "trabajo": "20261201032253-b24f4ae1", "simbolo": "SPY", "marco": "5Min",
     "parametros": [{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}], "corridas": [2, 3], "walk_forward": None},
]


def resumen(inf: dict) -> dict:
    r, ref, v = inf["resumen"], inf.get("frente_a_comprar_y_mantener") or {}, inf.get("veredicto") or {}
    dsr = next((c["valor"] for c in v.get("criterios", []) if c["criterio"] == "dsr"), None)
    return {
        "veredicto": v.get("estado_que_daria"), "motivos_no_pasa": v.get("motivos_no_pasa"),
        "criterios": {c["criterio"]: [c["valor"], c["umbral"], c["cumple"]] for c in v.get("criterios", [])},
        "dsr": dsr,
        "sharpe_neto": [r["sharpe"]["valor"], r["sharpe"]["ic95"]],
        "anual_compuesto": [r["anual_compuesto"]["valor"], r["anual_compuesto"]["ic95"]],
        "caida_maxima": r["caida_maxima"]["valor"],
        "total_neto": inf["total"], "total_bruto": inf["total_bruto"], "sharpe_bruto": inf["sharpe_bruto"],
        "p_mejor": ref.get("p_mejor"), "dif_sharpe_ic95": ref.get("diferencia_ic95"),
        "alfa_anual": ref.get("alfa_anual"), "alfa_ic95": ref.get("alfa_ic95"), "alfa_t": ref.get("alfa_t"),
        "beta": ref.get("beta"),
        "costo_equilibrio_pb": 1e4 * inf["costos"]["costo_equilibrio"],
        "costo_por_unidad_observado_pb": (1e4 * inf["costos"]["costo_por_unidad_observado"]
                                          if "costo_por_unidad_observado" in inf["costos"] else None),
        "rotacion_anual": inf["costos"]["rotacion_anual"],
        "acierto_barras_invertidas": r.get("acierto_barras_invertidas"), "acierto_viejo": (r.get("acierto") or {}).get("valor"),
        "truncamiento": inf["truncamiento"]["pasa"],
        "notas": [n for n in inf.get("notas", []) if "liquidación" in n],
    }


def main() -> int:
    cfg = corrida.leer_config()
    est = cfg["estadistica"]
    con = sqlite3.connect(f"file:{RAIZ / 'datos' / 'registro.db'}?mode=ro", uri=True)
    salida, para = {}, []
    for caso in CASOS:
        b = datos.cargar(caso["simbolo"], caso["marco"])
        with np.load(HECHO / caso["trabajo"] / "decisiones.npz", allow_pickle=False) as z:
            dec = {k: z[k] for k in z.files}
        n = len(b)
        cortes = corrida.cortes_truncamiento(n, int(est["cortes_truncamiento"]), int(est["semilla"]))
        for i in range(len(caso["parametros"])):
            if len(dec[f"p{i}"]) != n or not all(f"corte_{i}_{t}" in dec for t in cortes if t < n):
                raise SystemExit(f"{caso['hipotesis']}: las decisiones no corresponden a estas barras")
        if caso["hipotesis"] == "H0001" and not np.all(dec["p0"] == 1):
            raise SystemExit("H0001: se esperaban decisiones 1 en todas las barras")
        ev = corrida.evaluar_lote(b, dec, caso["parametros"], cortes, cfg, n_antes=0, sharpes_antes=[],
                                  walk_forward=caso["walk_forward"])
        originales = {}
        for cid in caso["corridas"]:
            fila = con.execute("SELECT resultado FROM corridas WHERE id=?", (cid,)).fetchone()
            originales[cid] = json.loads(fila[0])
        salida[caso["hipotesis"]] = {
            "barras": n, "desde": str(b.inicio[0]), "hasta": str(b.inicio[-1]),
            "lote": {k: v for k, v in ev["lote"].items() if k != "walk_forward"} |
                    {"walk_forward": {k: v for k, v in (ev["lote"]["walk_forward"] or {}).items() if k != "elecciones"}
                     or None},
            "variantes": [{"parametros": p, "original": resumen(originales[cid]), "recalculo": resumen(inf)}
                          for p, cid, inf in zip(caso["parametros"], caso["corridas"], ev["corridas"])],
        }
        if caso["hipotesis"] == "H0002":
            para += [inf["parametros"] for inf in ev["corridas"] if inf["veredicto"]["estado_que_daria"] != "no pasa"]
    salida["PARAR"] = bool(para)
    salida["variantes_que_dejan_de_ser_no_pasa"] = para
    print(json.dumps(salida, indent=1, ensure_ascii=False, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
