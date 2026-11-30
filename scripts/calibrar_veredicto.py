"""Tabla de calibración del veredicto (F3-06), solo con datos simulados. Corre como hq:
    nice venv/bin/python scripts/calibrar_veredicto.py [simulaciones]"""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from motor import calibracion  # noqa: E402

BASE = {"dsr_minimo": 0.95, "sharpe_neto_minimo": 0.5, "sharpe_meta_anual": 1.0, "dsr_no_pasa": 0.5}
JUEGOS = {
    "A propuesta (P(mejor que SPY) >= 0.90)": dict(BASE, p_mejor_minimo=0.90, p_mejor_no_pasa=0.5),
    "B sin comparar con SPY": dict(BASE, p_mejor_minimo=0.0, p_mejor_no_pasa=0.0),
    "C laxa (DSR >= 0.90, P(mejor) >= 0.75)": dict(BASE, dsr_minimo=0.90, p_mejor_minimo=0.75, p_mejor_no_pasa=0.4),
}
SRS = (0.0, 0.5, 1.0, 1.5)
NS = (1, 10, 100, 500)


def una(args):
    sr, n, sims, semilla = args
    t0 = time.monotonic()
    r = calibracion.celda(sr, n, sims, semilla, JUEGOS)
    r.update(sr=sr, n=n, segundos=round(time.monotonic() - t0, 1))
    return r


def main():
    sims = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    tareas = [(sr, n, sims, 1000 + 17 * i) for i, (sr, n) in enumerate((a, b) for a in SRS for b in NS)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(una, tareas))
    salida = RAIZ / "datos" / "calibracion_veredicto.json"
    salida.write_text(json.dumps({"juegos": JUEGOS, "celdas": res}, ensure_ascii=False, indent=1))
    for nombre in JUEGOS:
        print(f"\n### {nombre}")
        print("| Sharpe real | N | elegida = la real | pasa (real) | pasa (falso) | más datos | no pasa | confirma el reservado (real / falso) |")
        print("|---|---|---|---|---|---|---|---|")
        for r in res:
            j = r["juegos"][nombre]
            e = lambda p: f"{p:.1%} ± {calibracion.error(p, r['sims']):.1%}"
            print(f"| {r['sr']} | {r['n']} | {r['elegida_real']:.0%} | {e(j['pasa_real'])} | {e(j['pasa_falso'])} | "
                  f"{j['mas_datos']:.0%} | {j['no_pasa']:.0%} | {j['confirma_real']:.1%} / {j['confirma_falso']:.1%} |")
    print(f"\n{sims} simulaciones por celda; {sum(r['segundos'] for r in res):.0f} s de cálculo")


if __name__ == "__main__":
    main()
