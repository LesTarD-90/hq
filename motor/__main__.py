"""python -m motor {informe-datos | sellar | abrir-reservado | comprar-y-mantener | intentos}"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys

import numpy as np

from . import RAIZ, datos, registro


def cmd_informe_datos(_):
    cfg = datos.leer_config()
    base = RAIZ / cfg["base"]
    sha = datos.sha256(base)
    print(f"base: {base}  sha256 {'OK' if sha == cfg['sha256'] else 'DISTINTO: ' + sha}")
    print(f"tramo reservado desde {cfg['corte_reservado']} (no se carga sin apertura)")
    for e in cfg.get("exclusiones") or []:
        print(f"exclusión: {e['simbolo']} {e.get('marco', '')} antes de {e['antes_de']}: {' '.join(str(e['motivo']).split())}")
    for lc in cfg.get("limites_conocidos") or []:
        print(f"límite conocido: {lc['simbolo']}: {' '.join(str(lc['nota']).split())}")
    for s in ("SPY", "QQQ", "IWM", "EFA", "XLF", "XLK", "XLV"):
        b1 = datos.cargar(s, "1Day")
        linea = f"{s} 1Day: {len(b1)} barras {b1.inicio[0][:10]} → {b1.inicio[-1][:10]}"
        try:
            b5 = datos.cargar(s, "5Min", ajustar=False)
        except ValueError:
            print(linea)
            continue
        aj = datos.ajuste_dividendos(b5, datos.cargar(s, "1Day"), cfg["ajuste_5min"])
        print(f"{linea}; 5Min: {len(b5)} barras; escalones de dividendo por año: {datos.escalones_por_anio(aj)}")
    return 0


def cmd_sellar(a):
    con = registro.abrir()
    print(registro.sellar(con, a.familia, a.texto, a.autor))
    return 0


def cmd_abrir_reservado(a):
    """Solo Lestard, en una terminal: pide escribir el id de la hipótesis para confirmar."""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("abrir-reservado solo se usa en una terminal interactiva (es un comando de Lestard)")
        return 2
    quien = os.environ.get("SUDO_USER") or getpass.getuser()
    print(f"Vas a abrir el tramo reservado para {a.hipotesis}, una sola corrida. Quedará registrado ({quien}).")
    if input(f"Escribe {a.hipotesis} para confirmar: ").strip() != a.hipotesis:
        print("cancelado")
        return 1
    con = registro.abrir()
    print(f"apertura {registro.abrir_reservado(con, a.hipotesis, quien, a.motivo)}")
    return 0


def cmd_comprar_y_mantener(a):
    from . import corrida
    con = registro.abrir()
    hid = registro.sellar(con, "referencia", f"Comprar y mantener {a.simbolo} {a.marco} en el tramo de trabajo "
                          "(control del motor: el total encadenado debe ser precio final / inicial - 1)", "motor")
    registro.marcar_referencia(con, "referencia", "comprar y mantener: la vara con la que se compara toda estrategia")
    b = datos.cargar(a.simbolo, a.marco)
    r = corrida.ejecutar(hid, RAIZ / "motor" / "estrategias" / "comprar_y_mantener.py", b, [{}],
                         tramo="trabajo", con=con, walk_forward=False)
    if r["estado"] != "ok":
        print(json.dumps(r, indent=1, default=str))
        return 1
    c = r["corridas"][0]
    esperado = b.c[-1] / b.c[0] - 1         # invertido desde el cierre de la barra 0 hasta el final
    print(f"{hid} corrida {c['corrida_id']} ({c['estado']}): total bruto {c['total_bruto']:+.6%}, "
          f"precio {b.inicio[0][:10]}→{b.inicio[-1][:10]}: {esperado:+.6%}, "
          f"diferencia {abs(c['total_bruto'] - esperado):.2e}")
    s = c["resumen"]
    print(f"   anual {s['anual_compuesto']['valor']:+.2%} IC95 {np.round(s['anual_compuesto']['ic95'], 4)}; "
          f"Sharpe {s['sharpe']['valor']:.3f} IC95 {np.round(s['sharpe']['ic95'], 3)}; "
          f"caída máx {s['caida_maxima']['valor']:.2%}; caja {r.get('caja')}")
    return 0


def cmd_intentos(a):
    print(registro.intentos(registro.abrir(), a.conjunto))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m motor")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("informe-datos").set_defaults(f=cmd_informe_datos)
    s = sub.add_parser("sellar")
    s.add_argument("--familia", required=True)
    s.add_argument("--texto", required=True)
    s.add_argument("--autor", required=True)
    s.set_defaults(f=cmd_sellar)
    ar = sub.add_parser("abrir-reservado", help="solo Lestard, en una terminal")
    ar.add_argument("hipotesis")
    ar.add_argument("--motivo", required=True)
    ar.set_defaults(f=cmd_abrir_reservado)
    c = sub.add_parser("comprar-y-mantener")
    c.add_argument("simbolo")
    c.add_argument("--marco", default="1Day", choices=datos.MARCOS)
    c.set_defaults(f=cmd_comprar_y_mantener)
    i = sub.add_parser("intentos")
    i.add_argument("conjunto")
    i.set_defaults(f=cmd_intentos)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
