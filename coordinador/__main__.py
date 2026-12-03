"""CLI del Coordinador (F4-01). Como hq, en /home/hq/HQ:

    venv/bin/python -m coordinador ideas
    venv/bin/python -m coordinador ensayo --confirmo-gasto      # ensayo general (llama a las API de IA)
    venv/bin/python -m coordinador retomar-ensayo I0001 --tope-extra 0.25 --confirmo-gasto
    venv/bin/python -m coordinador comparar-ensayo I0001         # código de la IA contra el de la M001

El ensayo usa datos simulados y un registro aparte (datos/ensayo/registro.db): no cuenta como intento
ni toca el registro real. Todo código corre en hq-caja, también el de la M001 en la comparación.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

from . import estado
from .pasos import RAIZ, SESIONES_ENSAYO, Coordinador, ia_real, leer_config


def texto_m001() -> str:
    """La idea de la M001 tal como la trajo Lestard: §1 y §2 de su ficha de fuente."""
    t = (RAIZ / "hipotesis" / "M001-fuente.md").read_text(encoding="utf-8")
    partes = re.split(r"(?m)^(?=## )", t)
    return "\n".join(p.strip() for p in partes if p.startswith(("## 1.", "## 2.")))


def _coordinador(avisar=print) -> Coordinador:
    from motor import corrida, registro
    cfg = leer_config()
    (RAIZ / "datos" / "ensayo").mkdir(mode=0o750, exist_ok=True)
    return Coordinador(con=estado.abrir(), reg=registro.abrir(), ia=ia_real(cfg), ejecutor=corrida.ejecutor_caja,
                       avisar=avisar, cfg=cfg, reg_ensayo=registro.abrir(RAIZ / "datos" / "ensayo" / "registro.db"))


def cmd_ideas(a) -> int:
    print(_coordinador().cmd_ideas())
    return 0


def cmd_ensayo(a) -> int:
    if not a.confirmo_gasto:
        print("El ensayo llama a las API de IA (≈ $0.60, como mucho $1.20). Repite con --confirmo-gasto.")
        return 2
    c = _coordinador()
    c.arrancar()
    iid = estado.nueva_idea(c.con, texto_m001(), "lestard", ensayo=True)
    print(f"Ensayo: {iid}")
    i = c.correr_idea(iid, maximo=80)
    print(json.dumps({k: i[k] for k in ("id", "paso", "estado", "hipotesis_id", "gasto_usd", "en_revision", "motivo")},
                     ensure_ascii=False, indent=1))
    return 0 if i["estado"] == "terminada" else 1


def retomar(c: Coordinador, iid: str, tope_extra: float) -> dict:
    """Retoma una idea de ENSAYO detenida ("necesita_lestard" o "fallo_tecnico") desde el paso donde quedó,
    sin repetir los pasos ya pagados. `tope_extra` sube el tope de esa idea (lo aprueba Lestard)."""
    i = estado.idea(c.con, iid)
    if not i or not i["ensayo"] or i["estado"] not in ("necesita_lestard", "fallo_tecnico"):
        raise SystemExit(f"{iid}: solo se retoma una idea de ensayo detenida (está en {i and i['estado']})")
    estado.actualizar(c.con, iid, estado="en_curso", motivo=None, tope_extra_usd=float(tope_extra))
    return c.correr_idea(iid, maximo=80)


def comparar(iid: str, ejecutor=None, carpeta: Path | None = None, sesiones: int = SESIONES_ENSAYO) -> dict:
    """Posiciones del código de la IA y de estrategias/m001_vwap_ema9.py sobre las mismas velas simuladas."""
    from motor import corrida, simulacion
    ejecutor = ejecutor or corrida.ejecutor_caja
    cfg = leer_config()
    d = carpeta or (estado.IDEAS / iid)
    spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    b = simulacion.barras_simuladas("5Min", sesiones, int(cfg["simulado"]["semilla"]) + 1, simbolo="SIM")
    manual = [{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}]
    out = {"barras": len(b), "variantes_ia": spec["variantes"], "variantes_m001": manual, "pares": []}
    r_ia = ejecutor({"parametros": spec["variantes"], "cortes": [], "limite_segundos": 1800, "simbolo": "SIM",
                     "marco": "5Min"}, (d / "estrategia.py").read_text(encoding="utf-8"), b)
    r_m = ejecutor({"parametros": manual, "cortes": [], "limite_segundos": 1800, "simbolo": "SIM", "marco": "5Min"},
                   (RAIZ / "estrategias" / "m001_vwap_ema9.py").read_text(encoding="utf-8"), b)
    if r_ia.get("estado") != "ok" or r_m.get("estado") != "ok":
        return dict(out, error={"ia": r_ia.get("motivo"), "m001": r_m.get("motivo")})
    hora = np.array([s[11:16] for s in b.inicio])
    for i in range(min(len(spec["variantes"]), len(manual))):
        x, y = np.asarray(r_ia["decisiones"][f"p{i}"], float), np.asarray(r_m["decisiones"][f"p{i}"], float)
        dif = np.flatnonzero(np.abs(x - y) > 1e-9)
        por_hora: dict[str, int] = {}
        for h in hora[dif]:
            por_hora[h] = por_hora.get(h, 0) + 1
        out["pares"].append({
            "ia": spec["variantes"][i], "m001": manual[i], "barras_distintas": int(len(dif)),
            "fraccion": float(len(dif) / len(b)), "sesiones_con_diferencias": int(len({b.fecha[k] for k in dif})),
            "barras_con_posicion": {"ia": int(np.sum(x > 0)), "m001": int(np.sum(y > 0))},
            "por_hora": dict(sorted(por_hora.items(), key=lambda kv: -kv[1])[:12]),
            "primeras": [{"inicio": str(b.inicio[k]), "ia": float(x[k]), "m001": float(y[k])} for k in dif[:15]]})
    return out


def cmd_retomar(a) -> int:
    if not a.confirmo_gasto:
        print("Retomar llama a las API de IA. Repite con --confirmo-gasto.")
        return 2
    i = retomar(_coordinador(), a.idea, a.tope_extra)
    print(json.dumps({k: i[k] for k in ("id", "paso", "estado", "hipotesis_id", "gasto_usd", "en_revision", "motivo")},
                     ensure_ascii=False, indent=1))
    return 0 if i["estado"] == "terminada" else 1


def cmd_comparar(a) -> int:
    print(json.dumps(comparar(a.idea), ensure_ascii=False, indent=1, default=float))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m coordinador")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ideas").set_defaults(f=cmd_ideas)
    e = sub.add_parser("ensayo")
    e.add_argument("--confirmo-gasto", action="store_true")
    e.set_defaults(f=cmd_ensayo)
    r = sub.add_parser("retomar-ensayo")
    r.add_argument("idea")
    r.add_argument("--tope-extra", type=float, required=True, help="dólares sobre el tope por idea")
    r.add_argument("--confirmo-gasto", action="store_true")
    r.set_defaults(f=cmd_retomar)
    c = sub.add_parser("comparar-ensayo")
    c.add_argument("idea")
    c.set_defaults(f=cmd_comparar)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
