"""python -m biblioteca {indexar | buscar | estado | verificar}"""

import argparse
import json
import sys

from . import FICHAS, INDICE, LOTE_A, PARA_VALIDOS, TOTAL_MODULOS, codigo, fichas, ruta_curso


def _rangos(nums) -> str:
    nums = sorted(nums)
    if not nums:
        return "ninguno"
    partes, ini = [], nums[0]
    for a, b in zip(nums, nums[1:] + [None]):
        if b != a + 1:
            partes.append(str(ini) if ini == a else f"{ini}-{a}")
            ini = b
    return ", ".join(partes)


def cmd_indexar(_):
    from .indice import indexar
    r = indexar()
    print(f"índice: {INDICE}")
    print(f"  fichas {r['fichas']} ({r['secciones']} secciones), archivos .py {r['archivos']}, "
          f"funciones {r['funciones']}")
    for e in r["errores"]:
        print(f"  ficha con error (no indexada): {e}")
    return 1 if r["errores"] else 0


def cmd_buscar(a):
    from .indice import buscar
    filas = buscar(a.texto, para=a.para, prioridad=a.prioridad, limite=a.n)
    if not filas:
        print("sin resultados")
        return 1
    for f in filas:
        if f["tipo"] == "ficha":
            donde = f"{f['ruta']}  § {f['seccion']}"
        elif f["tipo"] == "funcion":
            donde = f"{f['ruta']}:{f['linea']}  def {f['seccion']}"
        else:
            donde = f["ruta"]
        print(f"[{f['tipo']}] módulo {int(f['modulo']):02d}  {donde}")
        print(f"    {' '.join(f['fragmento'].split())}")
    return 0


def estado() -> dict:
    lista, errores = fichas.todas(FICHAS)
    con_ficha = sorted(f.modulo for f in lista)
    con_codigo = sorted(codigo.modulos_con_codigo(ruta_curso()))
    avisos = [a for f in lista for a in fichas.comprobar(f, ruta_curso())]
    return {
        "fichas": con_ficha, "fichas_con_error": errores, "codigo": con_codigo,
        "avisos_referencias": avisos,
        "lote_a_sin_ficha": [m for m in LOTE_A if m not in con_ficha],
        "lote_a_sin_codigo": [m for m in LOTE_A if m not in con_codigo],
        "indice": INDICE.exists(),
    }


def cmd_estado(a):
    e = estado()
    if a.json:
        print(json.dumps(e, ensure_ascii=False))
        return 0
    print(f"Módulos con ficha:  {len(e['fichas'])} de {TOTAL_MODULOS}  ({_rangos(e['fichas'])})")
    print(f"Módulos con código: {len(e['codigo'])} de {TOTAL_MODULOS}  ({_rangos(e['codigo'])})")
    print(f"Lote A ({len(LOTE_A)}): faltan fichas de {_rangos(e['lote_a_sin_ficha'])}")
    if e["lote_a_sin_codigo"]:
        print(f"Lote A sin código: {_rangos(e['lote_a_sin_codigo'])}")
    for err in e["fichas_con_error"]:
        print(f"Ficha con error: {err}")
    if e["fichas"]:
        print(f"Referencias al código: {len(e['avisos_referencias'])} avisos")
    for av in e["avisos_referencias"]:
        print(f"  aviso: {av}")
    print(f"Índice: {'sí' if e['indice'] else 'no (python -m biblioteca indexar)'}")
    return 0


def cmd_verificar(a):
    from .verificar import verificar
    mods = [int(x) for x in a.modulos.split(",")] if a.modulos else None
    r = verificar(hilos=a.hilos, seg=a.segundos, exigir_aislamiento=not a.sin_aislamiento, modulos=mods)
    print(f"corrida {r['corrida']}: {r['total']} archivos de {len(r['modulos'])} módulos, "
          f"red aislada: {'sí' if r['red_aislada'] else 'NO'}")
    for f in r["fallos"]:
        print(f"  FALLA {f['archivo']}: {f['fallo']}")
    if r["anterior"]:
        print(f"  comparada con {r['anterior']}: {len(r['distintos'])} salidas distintas")
        for d in r["distintos"]:
            print(f"  DISTINTA {d}")
    else:
        print("  sin corrida anterior para comparar")
    avisos = sum(1 for f in r["archivos"] if f["aviso_stderr"])
    if avisos:
        print(f"  {avisos} archivos escribieron en stderr sin fallar (ver *.err)")
    ok = not r["fallos"] and not r["distintos"]
    print("OK" if ok else "CON PROBLEMAS")
    return 0 if ok else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m biblioteca")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("indexar", help="reconstruye el índice desde cero").set_defaults(f=cmd_indexar)
    b = sub.add_parser("buscar", help="busca en fichas y código")
    b.add_argument("texto")
    b.add_argument("--para", choices=PARA_VALIDOS)
    b.add_argument("--prioridad", choices=["A", "B", "C", "a", "b", "c"])
    b.add_argument("-n", type=int, default=10)
    b.set_defaults(f=cmd_buscar)
    e = sub.add_parser("estado", help="fichas, código y lo que falta del lote A")
    e.add_argument("--json", action="store_true")
    e.set_defaults(f=cmd_estado)
    v = sub.add_parser("verificar", help="corre el código del curso sin red y compara salidas")
    v.add_argument("--hilos", type=int, default=4)
    v.add_argument("--segundos", type=int, default=120)
    v.add_argument("--modulos", help="lista separada por comas, por ejemplo 1,8,58")
    v.add_argument("--sin-aislamiento", action="store_true",
                   help="solo para pruebas en la Mac: corre aunque haya red (el audit hook sigue)")
    v.set_defaults(f=cmd_verificar)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
