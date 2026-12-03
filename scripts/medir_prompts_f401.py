"""F4-01: tamaño del mensaje de cada papel con la idea de la M001, SIN llamar a ninguna IA.

Uso (como hq, en /home/hq/HQ): venv/bin/python scripts/medir_prompts_f401.py
Arma cada mensaje con contexto.armar como lo haría el Coordinador. La spec, los casos y el informe son
de muestra (la spec escrita a mano a partir de M001-hipotesis.md, 8 casos de 40 barras, el informe de la
H0002 del registro, solo leído). Tokens: caracteres / 4 (estimación del plan) y / 2 (cota del router).
"""
import hashlib
import json
import sqlite3
import sys

sys.path.insert(0, "/home/hq/HQ")
from coordinador import contexto, esquemas  # noqa: E402
from coordinador.__main__ import texto_m001  # noqa: E402
from coordinador.pasos import RAIZ, leer_config, reducir  # noqa: E402
from motor import datos  # noqa: E402

cfg = leer_config()
idea = texto_m001()
hip = (RAIZ / "hipotesis" / "M001-hipotesis.md").read_text(encoding="utf-8")
src = (RAIZ / "estrategias" / "m001_vwap_ema9.py").read_text(encoding="utf-8")
spec = {"titulo": "VWAP y EMA 9 en SPY 5 min", "tipo": "ventaja", "instrumentos": ["SPY"], "marco": "5Min",
        "indicadores": [{"nombre": "VWAP de la sesión", "parametros": {}}, {"nombre": "EMA", "parametros": {"barras": 9}}],
        "reglas": {"entrada": ["Cierre cruza al alza el VWAP con la EMA 9 sobre el VWAP."],
                   "salida": ["Cierre bajo la EMA 9.", "Última barra de la sesión: posición 0."],
                   "precisiones": ["La primera barra de la sesión no da señal.", "Medias jornadas: cierre a las 13:00.",
                                   "Una entrada por cruce."]},
        "variantes": [{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}], "posicion": {"minimo": 0, "maximo": 1},
        "invariantes": [{"tipo": "plana_al_cierre"}, {"tipo": "binaria"}], "stop": False,
        "cambios": ["MES pasa a SPY: no hay datos de futuros.", "Se quita el lado corto: HQ solo prueba largos."],
        "horizonte": "intradía", "expectativa": "No pasa: opera mucho y los costos pesan.", "no_se_puede": None}
barras = {"inicio": [f"2021-03-01T{9 + (30 + 5 * i) // 60:02d}:{(30 + 5 * i) % 60:02d}:00-05:00" for i in range(40)],
          "o": [100.25 + 0.25 * i for i in range(40)], "h": [100.75 + 0.25 * i for i in range(40)],
          "l": [99.75 + 0.25 * i for i in range(40)], "c": [100.5 + 0.25 * i for i in range(40)], "v": [150000] * 40}
caso = {"nombre": "cruce al alza con EMA sobre VWAP", "regla": "entrada:1", "variante": 0, "barras": barras,
        "esperado": [{"barra": 11, "posicion": 0}, {"barra": 12, "posicion": 1}, {"barra": 13, "posicion": 1}]}
casos = {"casos": [caso] * 8}
caso_txt = json.dumps(caso)
con = sqlite3.connect(f"file:{RAIZ / 'datos' / 'registro.db'}?mode=ro", uri=True)
inf = {"corridas": [json.loads(r[0]) | {"parametros": json.loads(r[1])} for r in con.execute(
    "SELECT resultado, parametros FROM corridas WHERE hipotesis_id='H0002' AND estado='ok' ORDER BY id")]}
lineas = contexto.con_lineas(src)
fichas_curso = contexto.fichas_del_curso(idea, int(cfg["largos"]["fichas_curso_max"]),
                                         int(cfg["largos"]["fichas_curso_resultados"]))
disp = {m: sorted(s) for m, s in datos.disponibles().items()}
pre = contexto.prefijo()
bloques = {
    "fichas": [("idea", idea), ("simbolos_y_marcos_con_datos", disp), ("fichas_del_curso", fichas_curso or "(ninguna)"),
               ("ejemplo_de_formato", contexto.ejemplo_m001())],
    "ambiguedades": [("hipotesis", hip), ("spec", spec)],
    "casos": [("hipotesis", hip), ("spec", spec)],
    "codigo": [("hipotesis", hip), ("spec", spec), ("casos", casos)],
    "codigo (arreglo)": [("hipotesis", hip), ("spec", spec), ("casos", casos), ("codigo_anterior", src),
                         ("fallos", [{"caso": 0, "regla": "entrada:1", "barra": 12, "esperado": 1, "obtenido": 0}] * 5)],
    "critica_openai": [("hipotesis.md", hip), ("spec", spec), ("estrategia.py (con números de línea)", lineas),
                       ("casos.json", casos), ("informe.json (reducido)", reducir(inf))],
    "resumen": [("informe (reducido)", reducir(inf)), ("en_revision", False), ("hallazgos_que_afectan", [])],
}
plan = {"fichas": 12000, "ambiguedades": 11000, "casos": 11000, "codigo": 13000, "codigo (arreglo)": 13000,
        "critica_openai": 16000, "resumen": 5000}
out = {"prefijo": {"caracteres": len(pre), "tokens_4": len(pre) // 4, "sha256": hashlib.sha256(pre.encode()).hexdigest()[:16]},
       "caso_40_barras": {"caracteres": len(caso_txt), "tokens_3": len(caso_txt) // 3, "ocho_casos_tokens_3": 8 * len(caso_txt) // 3},
       "fichas_curso_caracteres": len(fichas_curso), "papeles": {}}
prefijos = set()
for papel, bl in bloques.items():
    p = contexto.armar(papel.split(" ")[0], bl)
    prefijos.add(hashlib.sha256(contexto.prefijo().encode()).hexdigest())
    total = len(pre) + len(p)
    out["papeles"][papel] = {"variable_caracteres": len(p), "variable_tokens_4": len(p) // 4,
                             "total_tokens_4": total // 4, "cota_router_tokens_2": total // 2 + 50,
                             "plan_tokens": plan[papel], "pasa_del_plan": total // 4 > plan[papel],
                             "max_salida": cfg["papeles"][("critica_openai" if papel.startswith("critica") else papel.split(" ")[0])]["max_salida"]}
out["prefijo_identico_en_todos"] = len(prefijos) == 1
print(json.dumps(out, indent=1, ensure_ascii=False))
assert esquemas.FORMATOS
