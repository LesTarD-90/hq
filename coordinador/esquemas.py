"""Validación de lo que devuelve cada IA (F4-01). Es código, no IA: si algo no cumple, no pasa.

El formato de salida de cada papel lo fija este módulo (`FORMATOS`) y se agrega al final de cada
prompt; los prompts de Claude (coordinador/prompts/) dicen el papel, no el formato.
"""

from __future__ import annotations

import ast
import json
import re
from datetime import datetime

MARCOS = ("1Day", "5Min")
INVARIANTES = {
    "plana_al_cierre": "posición 0 en la última barra de cada sesión (la que termina en cierre_min)",
    "binaria": "solo posiciones 0 o 1",
    "max_entradas_por_sesion": "como mucho n entradas (paso de 0 a más de 0) por sesión; lleva 'n'",
}
IMPORTS_PERMITIDOS = {"numpy", "math", "statistics", "collections", "itertools", "functools", "bisect",
                      "datetime", "dataclasses", "typing"}
NOMBRES_PROHIBIDOS = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars",
                      "getattr", "setattr", "delattr", "input", "breakpoint", "memoryview"}
RESUMEN_CAMPOS = ("veredicto", "motivos", "sharpe_neto", "sharpe_walk_forward", "dsr", "p_mejor",
                  "anual_compuesto", "caida_maxima", "total_neto", "costo_equilibrio_pb",
                  "intentos_en_conjunto", "pbo", "variantes", "instrumento", "marco", "desde", "hasta")
AFECTA = ("afecta al resultado", "no afecta")


class FueraDeEsquema(ValueError):
    """La respuesta de la IA no cumple el formato. El texto se le devuelve en la vuelta."""


# ------------------------------------------------------------------ formatos de salida

FORMATOS = {
    "fichas": """FORMATO DE SALIDA (obligatorio). Tres bloques, en este orden, cada uno empezando con su línea:
=== FUENTE ===
(la ficha de la fuente en markdown, con sus 4 partes)
=== HIPOTESIS ===
(la hipótesis en markdown, con las secciones del ejemplo)
=== SPEC ===
(un único objeto JSON, sin nada más, con estas claves)
{"titulo": "...", "tipo": "ventaja", "instrumentos": ["SPY"], "marco": "1Day" | "5Min",
 "indicadores": [{"nombre": "...", "parametros": {...}}],          (0 a 3)
 "reglas": {"entrada": ["..."], "salida": ["..."], "precisiones": ["..."]},
 "variantes": [{"param": valor, ...}],                              (1 a 3, distintas; valores número, texto o booleano)
 "posicion": {"minimo": 0, "maximo": 1},                            (solo largos: minimo 0, maximo <= 1)
 "invariantes": [{"tipo": "plana_al_cierre"} | {"tipo": "binaria"} | {"tipo": "max_entradas_por_sesion", "n": 3}],
 "stop": false,                                                     (true solo si la regla lleva un stop de pérdida)
 "cambios": ["qué cambiaste frente al texto de la idea y por qué", ...],   (lista vacía si nada)
 "horizonte": "...", "expectativa": "...", "no_se_puede": null}
Si la idea no se puede escribir dentro de los límites, pon el motivo en "no_se_puede" y deja el resto lo más completo que puedas.""",
    "ambiguedades": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"ambiguedades": [{"regla": "...", "pregunta": "...", "lecturas": ["...", "..."]}],
 "mira_el_futuro": [{"regla": "...", "por_que": "..."}],
 "avisos": ["..."]}
Listas vacías si no hay nada.""",
    "casos": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"casos": [{"nombre": "...", "regla": "entrada:1" | "salida:2" | "precision:1",
            "variante": 0,
            "barras": {"inicio": ["2021-03-01T09:30:00-05:00", ...], "o": [...], "h": [...], "l": [...], "c": [...], "v": [...]},
            "esperado": [{"barra": 12, "posicion": 1}, ...]}]}
"regla" dice qué regla de la spec prueba el caso (tipo:número, contando desde 1). Debe haber al menos un caso
por cada regla de entrada, de salida y de precisión. "variante" es el índice (desde 0) de la variante de la spec.
"inicio" en hora de Nueva York con su desfase; en 5Min, barras de 5 minutos dentro de la sesión (09:30 en adelante);
en 1Day, "AAAA-MM-DDT00:00:00-05:00" (o -04:00 en horario de verano). Solo días hábiles.""",
    "codigo": """Para "última barra de la sesión" o "media jornada" usa barras.cierre_min (ver la plantilla); no
escribas fechas en el código.
FORMATO DE SALIDA (obligatorio): un único bloque ```python con el archivo completo de la estrategia,
y después, si hace falta, una línea "NOTAS:" con texto corto. Nada más.""",
    "critica": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"hallazgos": [{"archivo": "estrategia.py" | "hipotesis.md" | "casos.json" | "informe.json",
                "linea": 12 | null, "que": "...", "por_que": "...",
                "afecta": "afecta al resultado" | "no afecta"}],
 "texto": "resumen corto"}
Una lista vacía de hallazgos es una respuesta válida.""",
    "resumen": """FORMATO DE SALIDA (obligatorio): texto plano, máximo 1500 caracteres. No escribas ninguna cifra:
usa solo estos marcadores donde vaya cada número o dato: """ + ", ".join("{{" + c + "}}" for c in RESUMEN_CAMPOS) + ".",
}


# ------------------------------------------------------------------ utilidades

def extraer_json(texto: str) -> dict:
    t = texto.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", t, re.S)
    candidatos = [t, m.group(1) if m else None, t[t.find("{"): t.rfind("}") + 1] if "{" in t else None]
    for c in candidatos:
        if not c:
            continue
        try:
            v = json.loads(c)
        except ValueError:
            continue
        if isinstance(v, dict):
            return v
    raise FueraDeEsquema("no encontré un objeto JSON válido")


def _texto(v, nombre, maximo=4000, vacio=False) -> str:
    if not isinstance(v, str) or (not vacio and not v.strip()) or len(v) > maximo:
        raise FueraDeEsquema(f"{nombre}: texto de 1 a {maximo} caracteres")
    return v


def _lista(v, nombre, minimo=0, maximo=50) -> list:
    if not isinstance(v, list) or not minimo <= len(v) <= maximo:
        raise FueraDeEsquema(f"{nombre}: lista de {minimo} a {maximo} elementos")
    return v


def _plano(d, nombre) -> dict:
    if not isinstance(d, dict) or not all(isinstance(k, str) and isinstance(v, (int, float, str, bool))
                                          for k, v in d.items()):
        raise FueraDeEsquema(f"{nombre}: dict plano de números, textos o booleanos")
    return d


# ------------------------------------------------------------------ paso 1

def fichas(texto: str, disponibles: dict[str, set], variantes_max: int = 3) -> dict:
    """`disponibles`: {marco: {símbolos}} que existen en los datos."""
    partes = re.split(r"^=== (FUENTE|HIPOTESIS|SPEC) ===\s*$", texto, flags=re.M)
    if len(partes) != 7 or [partes[1], partes[3], partes[5]] != ["FUENTE", "HIPOTESIS", "SPEC"]:
        raise FueraDeEsquema("faltan los tres bloques === FUENTE ===, === HIPOTESIS ===, === SPEC === en ese orden")
    fuente, hipotesis = partes[2].strip(), partes[4].strip()
    _texto(fuente, "FUENTE", 20000)
    _texto(hipotesis, "HIPOTESIS", 30000)
    return {"fuente": fuente, "hipotesis": hipotesis, "spec": spec(extraer_json(partes[6]), disponibles, variantes_max)}


def spec(s: dict, disponibles: dict[str, set], variantes_max: int = 3) -> dict:
    esperadas = {"titulo", "tipo", "instrumentos", "marco", "indicadores", "reglas", "variantes", "posicion",
                 "invariantes", "stop", "cambios", "horizonte", "expectativa", "no_se_puede"}
    if set(s) != esperadas:
        raise FueraDeEsquema(f"spec: claves esperadas {sorted(esperadas)}; sobran {sorted(set(s) - esperadas)}, "
                             f"faltan {sorted(esperadas - set(s))}")
    _texto(s["titulo"], "titulo", 120)
    if s["tipo"] != "ventaja":
        raise FueraDeEsquema("tipo: por ahora solo 'ventaja'")
    if s["no_se_puede"] is not None:
        _texto(s["no_se_puede"], "no_se_puede", 2000)
        return s                          # el resto se valida si se vuelve a intentar
    ins = _lista(s["instrumentos"], "instrumentos", 1, 1)       # v1: un activo (la lista deja la puerta abierta)
    if s["marco"] not in MARCOS:
        raise FueraDeEsquema(f"marco: uno de {MARCOS}")
    for x in ins:
        if x not in disponibles.get(s["marco"], set()):
            raise FueraDeEsquema(f"instrumento {x!r} sin datos en {s['marco']}; hay: "
                                 f"{sorted(disponibles.get(s['marco'], set()))}")
    for i, ind in enumerate(_lista(s["indicadores"], "indicadores", 0, 3)):
        if not isinstance(ind, dict) or set(ind) != {"nombre", "parametros"}:
            raise FueraDeEsquema(f"indicadores[{i}]: {{nombre, parametros}}")
        _texto(ind["nombre"], f"indicadores[{i}].nombre", 80)
        _plano(ind["parametros"], f"indicadores[{i}].parametros")
    r = s["reglas"]
    if not isinstance(r, dict) or set(r) != {"entrada", "salida", "precisiones"}:
        raise FueraDeEsquema("reglas: {entrada, salida, precisiones}")
    for k, mi in (("entrada", 1), ("salida", 1), ("precisiones", 0)):
        for j, t in enumerate(_lista(r[k], f"reglas.{k}", mi, 10)):
            _texto(t, f"reglas.{k}[{j}]", 1000)
    vs = _lista(s["variantes"], "variantes", 1, variantes_max)
    for j, v in enumerate(vs):
        _plano(v, f"variantes[{j}]")
    if len({json.dumps(v, sort_keys=True) for v in vs}) != len(vs):
        raise FueraDeEsquema("variantes repetidas")
    p = s["posicion"]
    if not isinstance(p, dict) or set(p) != {"minimo", "maximo"} or p["minimo"] != 0 \
            or not isinstance(p["maximo"], (int, float)) or not 0 < p["maximo"] <= 1:
        raise FueraDeEsquema("posicion: solo largos, minimo 0 y maximo entre 0 y 1")
    for j, inv in enumerate(_lista(s["invariantes"], "invariantes", 0, 5)):
        if not isinstance(inv, dict) or inv.get("tipo") not in INVARIANTES:
            raise FueraDeEsquema(f"invariantes[{j}]: tipo uno de {sorted(INVARIANTES)}")
        if inv["tipo"] == "max_entradas_por_sesion":
            if set(inv) != {"tipo", "n"} or not isinstance(inv["n"], int) or inv["n"] < 1:
                raise FueraDeEsquema("max_entradas_por_sesion lleva 'n' entero >= 1")
        elif set(inv) != {"tipo"}:
            raise FueraDeEsquema(f"invariantes[{j}]: solo 'tipo'")
    for j, t in enumerate(_lista(s["cambios"], "cambios", 0, 10)):
        _texto(t, f"cambios[{j}]", 500)
    if not isinstance(s["stop"], bool):
        raise FueraDeEsquema("stop: true o false")
    _texto(s["horizonte"], "horizonte", 1000)
    _texto(s["expectativa"], "expectativa", 2000)
    return s


# ------------------------------------------------------------------ paso 2

def ambiguedades(texto: str) -> dict:
    d = extraer_json(texto)
    if set(d) != {"ambiguedades", "mira_el_futuro", "avisos"}:
        raise FueraDeEsquema("claves: ambiguedades, mira_el_futuro, avisos")
    for j, a in enumerate(_lista(d["ambiguedades"], "ambiguedades", 0, 30)):
        if not isinstance(a, dict) or set(a) != {"regla", "pregunta", "lecturas"}:
            raise FueraDeEsquema(f"ambiguedades[{j}]: {{regla, pregunta, lecturas}}")
        _texto(a["regla"], "regla", 1000)
        _texto(a["pregunta"], "pregunta", 1000)
        for t in _lista(a["lecturas"], "lecturas", 2, 4):
            _texto(t, "lectura", 1000)
    for j, a in enumerate(_lista(d["mira_el_futuro"], "mira_el_futuro", 0, 30)):
        if not isinstance(a, dict) or set(a) != {"regla", "por_que"}:
            raise FueraDeEsquema(f"mira_el_futuro[{j}]: {{regla, por_que}}")
    for t in _lista(d["avisos"], "avisos", 0, 30):
        _texto(t, "aviso", 1000)
    return d


# ------------------------------------------------------------------ paso 4a: casos

def casos(texto: str, s: dict, minimo=4, maximo=8, barras_min=10, barras_max=200) -> list[dict]:
    d = extraer_json(texto)
    if set(d) != {"casos"}:
        raise FueraDeEsquema("clave única: casos")
    cs = _lista(d["casos"], "casos", minimo, maximo)
    cubiertas = set()
    for j, c in enumerate(cs):
        n = f"casos[{j}]"
        if not isinstance(c, dict) or set(c) != {"nombre", "regla", "variante", "barras", "esperado"}:
            raise FueraDeEsquema(f"{n}: {{nombre, regla, variante, barras, esperado}}")
        _texto(c["nombre"], f"{n}.nombre", 200)
        m = re.fullmatch(r"(entrada|salida|precision):(\d+)", str(c["regla"]))
        clave = {"precision": "precisiones"}.get(m.group(1), m.group(1)) if m else None
        if not m or not 1 <= int(m.group(2)) <= len(s["reglas"][clave]):
            raise FueraDeEsquema(f"{n}.regla: 'entrada:k', 'salida:k' o 'precision:k' con k de la spec")
        cubiertas.add((clave, int(m.group(2))))
        if not isinstance(c["variante"], int) or not 0 <= c["variante"] < len(s["variantes"]):
            raise FueraDeEsquema(f"{n}.variante: índice de la spec")
        b = c["barras"]
        if not isinstance(b, dict) or set(b) != {"inicio", "o", "h", "l", "c", "v"}:
            raise FueraDeEsquema(f"{n}.barras: {{inicio, o, h, l, c, v}}")
        k = len(_lista(b["inicio"], f"{n}.barras.inicio", barras_min, barras_max))
        for campo in "ohlcv":
            vals = _lista(b[campo], f"{n}.barras.{campo}", k, k)
            if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 for x in vals):
                raise FueraDeEsquema(f"{n}.barras.{campo}: números >= 0")
        for i in range(k):
            o, h, l, cc = b["o"][i], b["h"][i], b["l"][i], b["c"][i]
            if min(o, h, l, cc) <= 0 or h < max(o, cc) or l > min(o, cc):
                raise FueraDeEsquema(f"{n}: barra {i} imposible (precios > 0, h >= o,c y l <= o,c)")
        _inicios(b["inicio"], s["marco"], n)
        for e in _lista(c["esperado"], f"{n}.esperado", 1, barras_max):
            if not isinstance(e, dict) or set(e) != {"barra", "posicion"} or not isinstance(e["barra"], int) \
                    or not 0 <= e["barra"] < k or not isinstance(e["posicion"], (int, float)) \
                    or not 0 <= e["posicion"] <= 1:
                raise FueraDeEsquema(f"{n}.esperado: [{{barra (0..{k - 1}), posicion (0..1)}}]")
    todas = {(k, i + 1) for k in ("entrada", "salida", "precisiones") for i in range(len(s["reglas"][k]))}
    if len(todas) <= maximo and todas - cubiertas:
        faltan = ", ".join(f"{k}:{i}" for k, i in sorted(todas - cubiertas))
        raise FueraDeEsquema(f"faltan casos para: {faltan}")
    return cs


def _inicios(inicio: list, marco: str, n: str) -> None:
    previo = None
    for t in inicio:
        try:
            d = datetime.fromisoformat(t)
        except (TypeError, ValueError):
            raise FueraDeEsquema(f"{n}: inicio {t!r} no es ISO con desfase") from None
        if d.utcoffset() is None or d.weekday() >= 5:
            raise FueraDeEsquema(f"{n}: inicio {t!r} sin desfase o en fin de semana")
        if marco == "1Day" and (d.hour, d.minute) != (0, 0):
            raise FueraDeEsquema(f"{n}: en 1Day el inicio es medianoche de Nueva York")
        if marco == "5Min" and (d.minute % 5 or (d.hour, d.minute) < (9, 30) or (d.hour, d.minute) > (15, 55)):
            raise FueraDeEsquema(f"{n}: en 5Min, barras de 5 minutos entre 09:30 y 15:55")
        if previo and d <= previo:
            raise FueraDeEsquema(f"{n}: inicio debe ir en orden y sin repetir")
        previo = d


# ------------------------------------------------------------------ paso 4b: código

def codigo(texto: str) -> str:
    m = re.findall(r"```python\s*\n(.*?)```", texto, re.S)
    if len(m) != 1:
        raise FueraDeEsquema("hace falta exactamente un bloque ```python")
    src = m[0]
    if len(src) > 20000:
        raise FueraDeEsquema("el archivo pasa de 20 000 caracteres")
    try:
        arbol = ast.parse(src)                # solo se analiza: no se ejecuta fuera de la caja
    except SyntaxError as e:
        raise FueraDeEsquema(f"no es Python válido: línea {e.lineno}: {e.msg}") from None
    funcs = [f for f in arbol.body if isinstance(f, ast.FunctionDef) and f.name == "posiciones"]
    if len(funcs) != 1 or [a.arg for a in funcs[0].args.args] != ["barras", "params"]:
        raise FueraDeEsquema("hace falta una función de nivel superior posiciones(barras, params)")
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            mods = [a.name.split(".")[0] for a in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            mods = [(nodo.module or "").split(".")[0]]
        else:
            mods = []
        for mod in mods:
            if mod not in IMPORTS_PERMITIDOS:
                raise FueraDeEsquema(f"import no permitido: {mod} (solo {sorted(IMPORTS_PERMITIDOS)})")
        if isinstance(nodo, ast.Name) and nodo.id in NOMBRES_PROHIBIDOS:
            raise FueraDeEsquema(f"nombre no permitido: {nodo.id}")
        if isinstance(nodo, ast.Attribute) and nodo.attr.startswith("__"):
            raise FueraDeEsquema(f"atributo no permitido: {nodo.attr}")
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str) and re.search(r"\b(19|20)\d\d-\d\d-\d\d\b", nodo.value):
            raise FueraDeEsquema("el código no lleva fechas propias: para la última barra o las medias jornadas "
                                 "usa barras.cierre_min")
    return src


# ------------------------------------------------------------------ paso 7: crítica

def critica(texto: str) -> dict:
    d = extraer_json(texto)
    if set(d) != {"hallazgos", "texto"}:
        raise FueraDeEsquema("claves: hallazgos, texto")
    _texto(d["texto"], "texto", 4000, vacio=True)
    for j, h in enumerate(_lista(d["hallazgos"], "hallazgos", 0, 40)):
        if not isinstance(h, dict) or set(h) != {"archivo", "linea", "que", "por_que", "afecta"}:
            raise FueraDeEsquema(f"hallazgos[{j}]: {{archivo, linea, que, por_que, afecta}}")
        if h["afecta"] not in AFECTA:
            raise FueraDeEsquema(f"hallazgos[{j}].afecta: uno de {AFECTA}")
        if h["linea"] is not None and not isinstance(h["linea"], int):
            raise FueraDeEsquema(f"hallazgos[{j}].linea: entero o null")
        for k in ("archivo", "que", "por_que"):
            _texto(h[k], f"hallazgos[{j}].{k}", 2000)
    return d


# ------------------------------------------------------------------ paso 8: resumen

def resumen(texto: str) -> str:
    t = texto.strip()
    if not t or len(t) > 1500:
        raise FueraDeEsquema("resumen: de 1 a 1500 caracteres")
    marcadores = re.findall(r"\{\{(\w+)\}\}", t)
    desconocidos = sorted(set(marcadores) - set(RESUMEN_CAMPOS))
    if desconocidos:
        raise FueraDeEsquema(f"marcadores desconocidos: {desconocidos}")
    if re.search(r"\d", re.sub(r"\{\{\w+\}\}", "", t)):
        raise FueraDeEsquema("el resumen no puede llevar cifras: usa los marcadores")
    if "{{veredicto}}" not in t[:200]:
        raise FueraDeEsquema("el resumen empieza por {{veredicto}}")
    return t
