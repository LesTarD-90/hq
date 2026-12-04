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
# Marcadores del resumen y qué dato pone cada uno (el texto va en FORMATOS["resumen"]).
MARCADORES = {
    "veredicto": "el veredicto: pasa, más datos o no pasa",
    "motivos": "por qué ese veredicto, ya redactado en frases llanas (va como frase propia)",
    "variantes": "cuántas versiones de la regla se probaron y con qué parámetros, ya redactado",
    "intentos_frase": "cuántos intentos van en este conjunto de datos, ya redactado como frase completa con su punto",
    "que_hace": "qué hace la estrategia, en palabras llanas (el texto de que_se_probo; va como frase propia)",
    "entra": "cuándo entra, en palabras llanas (de que_se_probo)",
    "sale": "cuándo sale, en palabras llanas (de que_se_probo)",
    "instrumento": "el instrumento", "marco": "el marco, ya en palabras y con la palabra velas (p. ej. \"velas diarias\")", "desde": "primera fecha", "hasta": "última fecha",
    "anual_compuesto": "rendimiento anual de la estrategia después de costos, con signo",
    "caida_maxima": "peor caída de la estrategia, con signo",
    "total_neto": "resultado total de la estrategia en todo el periodo, después de costos, con signo",
    "anual_referencia": "rendimiento anual de simplemente tener el fondo en el mismo periodo, con signo",
    "caida_referencia": "peor caída de simplemente tener el fondo en el mismo periodo, con signo",
    "sharpe_neto": "Sharpe neto anual", "sharpe_walk_forward": "Sharpe del walk-forward",
    "dsr": "Sharpe deflactado", "p_mejor": "probabilidad de ganarle a tener el fondo",
    "costo_equilibrio_pb": "costo de equilibrio en puntos básicos", "pbo": "PBO (informativo)",
}
RESUMEN_CAMPOS = tuple(MARCADORES)
# Los que se le ofrecen a la IA del resumen (Claude, 2026-12-03 20:40): sin lista de métricas ni las reglas
# de entrada y salida, que Lestard ya leyó. Los demás siguen en el informe completo y en la plantilla.
RESUMEN_OFRECIDOS = ("veredicto", "motivos", "que_hace", "instrumento", "marco", "desde", "hasta",
                     "anual_compuesto", "caida_maxima", "anual_referencia", "caida_referencia", "total_neto",
                     "p_mejor", "variantes", "intentos_frase")
RESUMEN_MAX_RELLENO = 1100
EN_PALABRAS = ("que_hace", "entra", "sale")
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
 "en_palabras": {"que_hace": "...", "entra": "...", "sale": "..."},   (para Lestard: frases llanas de hasta 300
                caracteres cada una, sin símbolos ni nombres de variables; "sale" nombra todas las salidas)
 "horizonte": "...", "expectativa": "...", "no_se_puede": null}
Si la idea no se puede escribir dentro de los límites, pon el motivo en "no_se_puede" y deja el resto lo más completo que puedas.""",
    "ambiguedades": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"ambiguedades": [{"regla": "...", "pregunta": "...", "lecturas": ["...", "..."]}],
 "mira_el_futuro": [{"regla": "...", "por_que": "..."}],
 "avisos": ["..."]}
Listas vacías si no hay nada.""",
    "casos": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"casos": [{"nombre": "...", "regla": "entrada:1" | "salida:2" | "precision:1", "variante": 0,
            "sesiones": [{"fecha": "2021-03-01", "desde": "15:00",
                          "c": [100, 100, 101, ...],
                          "v": 1000,
                          "h": [...], "l": [...],
                          "faltan": [3, 4]}],
            "esperado": [{"sesion": 0, "barra": 12, "posicion": 1}]}]}
Reglas del formato:
- "regla" dice qué regla de la spec prueba el caso (tipo:número, contando desde 1). Debe haber al menos un caso por
  cada regla de entrada, de salida y de precisión. "variante" es el índice (desde 0) de la variante de la spec.
- "sesiones" va en orden de fecha. "fecha" es un día hábil (lunes a viernes, no feriado) entre 2016 y 2027.
- Solo escribes los cierres "c". HQ completa lo demás: la apertura "o" de cada barra es el cierre de la barra
  anterior del caso (la primera barra del caso abre en su propio cierre); "h" y "l", si no los das, son iguales
  al cierre. Si los das, son listas del mismo largo que "c", con h >= max(o, c) y l <= min(o, c).
- "v" es un número para toda la sesión (mayor que cero si un indicador usa el volumen) o una lista del largo de "c".
- En 5Min, "desde" (HH:MM, múltiplo de 5 minutos, 09:30 o después) es el inicio de la primera barra; la barra i
  empieza en desde + 5·i minutos, y la última no puede pasar del cierre programado de ese día (16:00, o 13:00 en
  media jornada). En 1Day no hay "desde": la sesión es una racha de días hábiles consecutivos a partir de
  "fecha", una barra por día, y la sesión siguiente empieza después de esa racha.
- "faltan" (opcional) son índices de barras de esa sesión que se quitan, para probar huecos en los datos.
- En "esperado", "barra" es el índice dentro de la sesión contando también las que faltan (índice de reloj), y no
  puede apuntar a una barra de "faltan". "posicion" es la decidida al cierre de esa barra.
- Por respuesta: de {casos_min} a {casos_max} casos; cada caso, de {barras_min} a {barras_max} barras (contando todas
  sus sesiones, sin las de "faltan"); y como mucho {barras_total} barras entre todos.""",
    "casos_1Day": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"casos": [{"nombre": "...", "regla": "entrada:1" | "salida:2" | "precision:1", "variante": 0,
            "desde": "2019-01-01", "hasta": "2020-04-30",
            "c": [["2019-01-01", 100], ["2020-02-03", 120]],
            "v": 1000,
            "esperado": [{"fecha": "2020-03-02", "posicion": 1}]}]}
Reglas del formato (velas diarias):
- "regla" dice qué regla de la spec prueba el caso (tipo:número, contando desde 1). Debe haber al menos un caso por
  cada regla de entrada, de salida y de precisión. "variante" es el índice (desde 0) de la variante de la spec.
- HQ arma una barra por día de lunes a viernes entre "desde" y "hasta" (los dos incluidos), con fechas de 2016 a
  2027. En los casos NO hay feriados: todo día de lunes a viernes es una sesión, y "la primera sesión del mes" es
  su primer día de lunes a viernes. La última barra de cada día cierra a las 16:00 (cierre_min = 960).
- "c" son tramos [fecha, cierre]: el cierre vale eso desde esa fecha hasta el tramo siguiente. El primer tramo
  empieza en "desde" o antes, los tramos van en orden de fecha, y como mucho hay {tramos_max} por caso.
- La apertura de cada barra es el cierre anterior (la primera abre en su propio cierre); máximo y mínimo son
  iguales al cierre. "v" (opcional; 1000 si no lo das) es un número para todas las barras.
- "esperado" va por fecha: un día de lunes a viernes entre "desde" y "hasta", sin repetir. "posicion" es la
  decidida al cierre de ese día.
- Por respuesta: de {casos_min} a {casos_max} casos; cada caso, de {barras_min} a {barras_max} barras; y como mucho
  {barras_total} barras entre todos.""",
    "codigo": """Para "última barra de la sesión" o "media jornada" usa barras.cierre_min (ver la plantilla); no
escribas fechas en el código.
FORMATO DE SALIDA (obligatorio): un único bloque ```python con el archivo completo de la estrategia,
y después, si hace falta, una línea "NOTAS:" con texto corto. Nada más.""",
    "critica": """FORMATO DE SALIDA (obligatorio): un único objeto JSON, sin nada más:
{"revisado": [{"regla": "entrada:1" | "salida:2" | "precision:3", "linea": 38 | null,
               "coincide": true | false, "caso_que_la_prueba": "nombre del caso" | null}],
 "hallazgos": [{"archivo": "estrategia.py" | "hipotesis.md" | "casos.json" | "informe.json",
                "linea": 12 | null, "que": "...", "por_que": "...",
                "afecta": "afecta al resultado" | "no afecta"}],
 "texto": "resumen corto"}
- "revisado" lleva una entrada por cada regla de entrada, de salida y de precisión de la spec (tipo:número,
  contando desde 1), con la línea de estrategia.py donde se aplica (null si no se aplica en ninguna), si el
  código coincide con la regla, y el nombre exacto del caso de casos.json que la ejercita de verdad (null si
  ninguno).
- Si una regla tiene "coincide": false o "caso_que_la_prueba": null, tiene que haber un hallazgo que lo
  explique y que cite esa regla tal cual (por ejemplo "salida:2") en "que".
- Una lista vacía de hallazgos es una respuesta válida si "revisado" la respalda.""",
    "resumen": """FORMATO DE SALIDA (obligatorio): texto plano, máximo 1500 caracteres, que empieza por {{veredicto}}.
No escribas ninguna cifra: usa solo estos marcadores, cada uno para su dato y nada más:
""" + "\n".join(f"- {{{{{c}}}}}: {MARCADORES[c]}" for c in RESUMEN_OFRECIDOS) + f"""
Ya rellenado, el mensaje no pasa de {RESUMEN_MAX_RELLENO} caracteres.""",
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
                 "invariantes", "stop", "cambios", "horizonte", "expectativa", "no_se_puede", "en_palabras"}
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
        _texto(t, f"cambios[{j}]", 800)          # una contradicción de la idea lleva sus dos lecturas
    if not isinstance(s["stop"], bool):
        raise FueraDeEsquema("stop: true o false")
    _texto(s["horizonte"], "horizonte", 1000)
    _texto(s["expectativa"], "expectativa", 2000)
    p = s["en_palabras"]
    if not isinstance(p, dict) or set(p) != set(EN_PALABRAS):
        raise FueraDeEsquema(f"en_palabras: {{{', '.join(EN_PALABRAS)}}}")
    for k in EN_PALABRAS:
        _texto(p[k], f"en_palabras.{k}", 300)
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

def _numeros(v, nombre, k=None, minimo=0.0, estricto=False) -> list:
    vals = _lista(v, nombre, k or 1, k or 100000)
    for x in vals:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or x != x or x < minimo \
                or (estricto and x <= minimo):
            raise FueraDeEsquema(f"{nombre}: números {'>' if estricto else '>='} {minimo:g}")
    return [float(x) for x in vals]


def armar_barras(caso: dict, marco: str, cal: dict | None = None) -> dict:
    """Barras completas de un caso de 5 minutos en el formato compacto (F4-01, formato de Claude del
    2026-12-02). Los casos diarios van por tramos: `armar_diario`.

    Valida cada sesión y devuelve {"inicio", "o", "h", "l", "c", "v", "indices"}, donde indices[s][i]
    es la posición en las barras armadas de la barra i (índice de reloj) de la sesión s, o None si
    está en "faltan". Lanza FueraDeEsquema si algo no cuadra."""
    from datetime import date, timedelta
    from zoneinfo import ZoneInfo

    from motor import datos
    if marco != "5Min":
        raise FueraDeEsquema("el formato por sesiones es solo para 5Min; en 1Day los casos van por tramos")
    cal = cal or datos.leer_calendario()
    ny = ZoneInfo("America/New_York")
    ses = _lista(caso.get("sesiones"), "sesiones", 1, 20)
    inicio, h, l, c, v, indices = [], [], [], [], [], []
    ultimo = None                                           # último día usado (para el orden de las sesiones)
    for si, se in enumerate(ses):
        n = f"sesiones[{si}]"
        oblig = {"fecha", "c", "v", "desde"}
        if not isinstance(se, dict) or not oblig <= set(se) or set(se) - oblig - {"h", "l", "faltan"}:
            raise FueraDeEsquema(f"{n}: claves {sorted(oblig)} y opcionales h, l, faltan")
        try:
            d0 = date.fromisoformat(str(se["fecha"]))
        except ValueError:
            raise FueraDeEsquema(f"{n}.fecha: AAAA-MM-DD") from None
        if d0.weekday() >= 5:
            raise FueraDeEsquema(f"{n}.fecha: {d0} cae en fin de semana")
        if ultimo is not None and d0 <= ultimo:
            raise FueraDeEsquema(f"{n}.fecha: las sesiones van en orden y sin repetir días")
        cs = _numeros(se["c"], f"{n}.c", estricto=True)
        k = len(cs)
        vs = [float(se["v"])] * k if isinstance(se["v"], (int, float)) and not isinstance(se["v"], bool) \
            else _numeros(se["v"], f"{n}.v", k)
        if vs[0] < 0 or vs[0] != vs[0]:
            raise FueraDeEsquema(f"{n}.v: número >= 0")
        hs = _numeros(se["h"], f"{n}.h", k, estricto=True) if "h" in se else None
        ls = _numeros(se["l"], f"{n}.l", k, estricto=True) if "l" in se else None
        faltan = se.get("faltan", [])
        if not isinstance(faltan, list) or len(set(map(str, faltan))) != len(faltan) or len(faltan) >= k \
                or not all(isinstance(i, int) and not isinstance(i, bool) and 0 <= i < k for i in faltan):
            raise FueraDeEsquema(f"{n}.faltan: índices distintos entre 0 y {k - 1}, menos que las barras")
        m = re.fullmatch(r"(\d\d):(\d\d)", str(se["desde"]))
        m0 = int(m.group(1)) * 60 + int(m.group(2)) if m else -1
        if not m or m0 % 5 or m0 < 9 * 60 + 30:
            raise FueraDeEsquema(f"{n}.desde: HH:MM, múltiplo de 5 minutos, desde las 09:30")
        try:
            cierre = int(datos.cierre_programado([str(d0)], cal)[0])
        except ValueError:
            raise FueraDeEsquema(f"{n}.fecha: {d0} fuera del calendario de HQ (2016 a 2027)") from None
        if m0 + 5 * k > cierre:
            raise FueraDeEsquema(f"{n}: {k} barras desde las {se['desde']} pasan del cierre programado de "
                                 f"{d0} ({cierre // 60:02d}:{cierre % 60:02d})")
        dias = [d0] * k
        minutos = [m0 + 5 * i for i in range(k)]
        ultimo = dias[-1]
        idx = []
        for i in range(k):
            if i in faltan:
                idx.append(None)
                continue
            o = c[-1] if c else cs[i]
            hi = hs[i] if hs else cs[i]
            lo = ls[i] if ls else cs[i]
            if (hs and hi < max(o, cs[i])) or (ls and lo > min(o, cs[i])):
                raise FueraDeEsquema(f"{n}: barra {i} imposible (h >= max(o, c) y l <= min(o, c), con o = "
                                     f"{o:g}, el cierre anterior)")
            x = dias[i]
            inicio.append(datetime(x.year, x.month, x.day, minutos[i] // 60, minutos[i] % 60, tzinfo=ny).isoformat())
            idx.append(len(c))
            h.append(hi), l.append(lo), c.append(cs[i]), v.append(vs[i])
        indices.append(idx)
    o = [c[0]] + c[:-1] if c else []
    return {"inicio": inicio, "o": o, "h": h, "l": l, "c": c, "v": v, "indices": indices}


DIAS_SEMANA = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def _fecha_caso(v, nombre: str):
    from datetime import date
    try:
        d = date.fromisoformat(str(v))
    except ValueError:
        raise FueraDeEsquema(f"{nombre}: fecha AAAA-MM-DD") from None
    if not 2016 <= d.year <= 2027:
        raise FueraDeEsquema(f"{nombre}: {d} fuera de 2016 a 2027")
    return d


def _de_lunes_a_viernes(d, nombre: str) -> None:
    """Error claro para la vuelta cuando una fecha cae en fin de semana."""
    from datetime import timedelta
    if d.weekday() < 5:
        return
    sig = d + timedelta(days=7 - d.weekday())
    ant = d - timedelta(days=d.weekday() - 4)
    primera = d.replace(day=1)
    while primera.weekday() >= 5:
        primera += timedelta(days=1)
    if sig == primera:
        pista = f"la primera sesión de ese mes es {sig}"
    elif sig.month != d.month:
        pista = f"la última sesión de ese mes es {ant} y la primera del mes siguiente es {sig}"
    else:
        pista = f"la sesión anterior es {ant} y la siguiente es {sig}"
    raise FueraDeEsquema(f"{nombre}: {d} es {DIAS_SEMANA[d.weekday()]}; {pista}")


def armar_diario(caso: dict, tramos_max: int = 12) -> dict:
    """Barras de un caso diario por tramos (formato de Claude del 2026-12-03 21:00).

    Una barra por día de lunes a viernes entre "desde" y "hasta" (en los casos no hay feriados); el
    cierre de cada día es el del último tramo que empezó ese día o antes; o = cierre anterior (la
    primera abre en su cierre), h = l = c; "v" un número para todas. Devuelve {"inicio", "o", "h", "l",
    "c", "v", "fechas"}. Lanza FueraDeEsquema si algo no cuadra."""
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    d0, d1 = _fecha_caso(caso.get("desde"), "desde"), _fecha_caso(caso.get("hasta"), "hasta")
    if d0 >= d1:
        raise FueraDeEsquema(f"desde ({d0}) tiene que ser anterior a hasta ({d1})")
    tramos = []
    for j, t in enumerate(_lista(caso.get("c"), "c", 1, tramos_max)):
        if not isinstance(t, list) or len(t) != 2:
            raise FueraDeEsquema(f"c[{j}]: [fecha, cierre]")
        f = _fecha_caso(t[0], f"c[{j}]")
        x = t[1]
        if isinstance(x, bool) or not isinstance(x, (int, float)) or x != x or x <= 0:
            raise FueraDeEsquema(f"c[{j}]: el cierre es un número > 0")
        if tramos and f <= tramos[-1][0]:
            raise FueraDeEsquema(f"c[{j}]: los tramos van en orden de fecha y sin repetir")
        if f > d1:
            raise FueraDeEsquema(f"c[{j}]: {f} es posterior a hasta ({d1})")
        tramos.append((f, float(x)))
    if tramos[0][0] > d0:
        raise FueraDeEsquema(f"c: el primer tramo ({tramos[0][0]}) tiene que empezar en desde ({d0}) o antes")
    v = caso.get("v", 1000)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v < 0:
        raise FueraDeEsquema("v: un número >= 0 para todas las barras")
    ny = ZoneInfo("America/New_York")
    fechas, c, d, k = [], [], d0, 0
    while d <= d1:
        if d.weekday() < 5:
            while k + 1 < len(tramos) and tramos[k + 1][0] <= d:
                k += 1
            fechas.append(d)
            c.append(tramos[k][1])
        d += timedelta(days=1)
    return {"inicio": [datetime(x.year, x.month, x.day, tzinfo=ny).isoformat() for x in fechas],
            "o": [c[0]] + c[:-1], "h": list(c), "l": list(c), "c": c, "v": [float(v)] * len(c),
            "fechas": [str(x) for x in fechas]}


def esperados(caso: dict, marco: str, b: dict) -> list[tuple[int, dict, dict]]:
    """(índice en las barras armadas, esperado, etiqueta para los fallos) de cada posición esperada."""
    if marco == "1Day":
        pos = {f: i for i, f in enumerate(b["fechas"])}
        return [(pos[str(_fecha_caso(e["fecha"], "fecha"))], e, {"fecha": e["fecha"]}) for e in caso["esperado"]]
    return [(b["indices"][e["sesion"]][e["barra"]], e, {"sesion": e["sesion"], "barra": e["barra"]})
            for e in caso["esperado"]]


def _posicion_ok(e) -> bool:
    return isinstance(e.get("posicion"), (int, float)) and not isinstance(e["posicion"], bool) \
        and 0 <= e["posicion"] <= 1


def casos(texto: str, s: dict, minimo=4, maximo=8, barras_min=10, barras_max=80, barras_total=400,
          cal: dict | None = None, diario: dict | None = None) -> list[dict]:
    """`diario`: topes de los casos en 1Day ({barras_max, barras_total, tramos_max}); en 5Min no se usa."""
    dia = s["marco"] == "1Day"
    if dia:
        diario = diario or {"barras_max": 600, "barras_total": 3000, "tramos_max": 12}
        barras_max, barras_total = int(diario["barras_max"]), int(diario["barras_total"])
    claves = {"nombre", "regla", "variante", "desde", "hasta", "c", "esperado"} if dia \
        else {"nombre", "regla", "variante", "sesiones", "esperado"}
    d = extraer_json(texto)
    if set(d) != {"casos"}:
        raise FueraDeEsquema("clave única: casos")
    cs = _lista(d["casos"], "casos", minimo, maximo)
    cubiertas, total = set(), 0
    for j, c in enumerate(cs):
        n = f"casos[{j}]"
        if not isinstance(c, dict) or not claves <= set(c) or set(c) - claves - ({"v"} if dia else set()):
            raise FueraDeEsquema(f"{n}: claves {{{', '.join(sorted(claves))}}}" + (" y opcional v" if dia else ""))
        _texto(c["nombre"], f"{n}.nombre", 200)
        m = re.fullmatch(r"(entrada|salida|precision):(\d+)", str(c["regla"]))
        clave = {"precision": "precisiones"}.get(m.group(1), m.group(1)) if m else None
        if not m or not 1 <= int(m.group(2)) <= len(s["reglas"][clave]):
            raise FueraDeEsquema(f"{n}.regla: 'entrada:k', 'salida:k' o 'precision:k' con k de la spec")
        cubiertas.add((clave, int(m.group(2))))
        if not isinstance(c["variante"], int) or not 0 <= c["variante"] < len(s["variantes"]):
            raise FueraDeEsquema(f"{n}.variante: índice de la spec")
        try:
            b = armar_diario(c, int(diario["tramos_max"])) if dia else armar_barras(c, s["marco"], cal)
        except FueraDeEsquema as e:
            raise FueraDeEsquema(f"{n}.{e}") from None
        k = len(b["c"])
        if not barras_min <= k <= barras_max:
            raise FueraDeEsquema(f"{n}: {k} barras; cada caso lleva entre {barras_min} y {barras_max}")
        total += k
        if dia:
            vistas = set()
            for e in _lista(c["esperado"], f"{n}.esperado", 1, 100):
                if not isinstance(e, dict) or set(e) != {"fecha", "posicion"} or not _posicion_ok(e):
                    raise FueraDeEsquema(f"{n}.esperado: [{{fecha, posicion (0..1)}}]")
                f = _fecha_caso(e["fecha"], f"{n}.esperado")
                if not _fecha_caso(c["desde"], "desde") <= f <= _fecha_caso(c["hasta"], "hasta"):
                    raise FueraDeEsquema(f"{n}.esperado: {f} fuera de desde..hasta ({c['desde']}..{c['hasta']})")
                _de_lunes_a_viernes(f, f"{n}.esperado")
                if f in vistas:
                    raise FueraDeEsquema(f"{n}.esperado: {f} repetida")
                vistas.add(f)
            continue
        for e in _lista(c["esperado"], f"{n}.esperado", 1, barras_max):
            ok = isinstance(e, dict) and set(e) == {"sesion", "barra", "posicion"} \
                and all(isinstance(e[x], int) and not isinstance(e[x], bool) for x in ("sesion", "barra")) \
                and 0 <= e["sesion"] < len(b["indices"]) and 0 <= e["barra"] < len(b["indices"][e["sesion"]]) \
                and isinstance(e["posicion"], (int, float)) and not isinstance(e["posicion"], bool) \
                and 0 <= e["posicion"] <= 1
            if not ok:
                raise FueraDeEsquema(f"{n}.esperado: [{{sesion, barra (índice de reloj en la sesión), "
                                     "posicion (0..1)}] dentro de rango")
            if b["indices"][e["sesion"]][e["barra"]] is None:
                raise FueraDeEsquema(f"{n}.esperado: la barra {e['barra']} de la sesión {e['sesion']} está en faltan")
    if total > barras_total:
        raise FueraDeEsquema(f"{total} barras entre todos los casos; el máximo es {barras_total}")
    todas = {(k, i + 1) for k in ("entrada", "salida", "precisiones") for i in range(len(s["reglas"][k]))}
    if len(todas) <= maximo and todas - cubiertas:
        faltan = ", ".join(f"{k}:{i}" for k, i in sorted(todas - cubiertas))
        raise FueraDeEsquema(f"faltan casos para: {faltan}")
    return cs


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

def reglas_de(s: dict) -> list[str]:
    """Las reglas de una spec como 'entrada:1', 'salida:2', 'precision:3'."""
    return [f"{t}:{i + 1}" for t, k in (("entrada", "entrada"), ("salida", "salida"), ("precision", "precisiones"))
            for i in range(len(s["reglas"][k]))]


def critica(texto: str, s: dict, nombres_casos: set[str] | list[str]) -> dict:
    d = extraer_json(texto)
    if set(d) != {"revisado", "hallazgos", "texto"}:
        raise FueraDeEsquema("claves: revisado, hallazgos, texto")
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
    reglas, nombres = reglas_de(s), set(nombres_casos)
    vistas = []
    for j, r in enumerate(_lista(d["revisado"], "revisado", 1, 60)):
        n = f"revisado[{j}]"
        if not isinstance(r, dict) or set(r) != {"regla", "linea", "coincide", "caso_que_la_prueba"}:
            raise FueraDeEsquema(f"{n}: {{regla, linea, coincide, caso_que_la_prueba}}")
        if r["regla"] not in reglas:
            raise FueraDeEsquema(f"{n}.regla: una de {reglas}")
        if r["linea"] is not None and (not isinstance(r["linea"], int) or isinstance(r["linea"], bool)):
            raise FueraDeEsquema(f"{n}.linea: entero o null")
        if not isinstance(r["coincide"], bool):
            raise FueraDeEsquema(f"{n}.coincide: true o false")
        if r["caso_que_la_prueba"] is not None and r["caso_que_la_prueba"] not in nombres:
            raise FueraDeEsquema(f"{n}.caso_que_la_prueba: nombre exacto de un caso de casos.json, o null")
        vistas.append(r["regla"])
        if not r["coincide"] or r["caso_que_la_prueba"] is None:
            if not any(re.search(rf"(?<![\w:]){re.escape(r['regla'])}(?!\d)", h["que"]) for h in d["hallazgos"]):
                raise FueraDeEsquema(f"{n}: {r['regla']} no coincide o no tiene caso, y ningún hallazgo la cita en "
                                     "'que'")
    faltan = [x for x in reglas if x not in vistas]
    if faltan or len(vistas) != len(set(vistas)):
        raise FueraDeEsquema(f"revisado: una entrada por regla, sin repetir; faltan {faltan}")
    return d


# ------------------------------------------------------------------ paso 8: resumen

def resumen(texto: str) -> str:
    t = texto.strip()
    if not t or len(t) > 1500:
        raise FueraDeEsquema("resumen: de 1 a 1500 caracteres")
    marcadores = re.findall(r"\{\{(\w+)\}\}", t)
    desconocidos = sorted(set(marcadores) - set(RESUMEN_OFRECIDOS))
    if desconocidos:
        raise FueraDeEsquema(f"marcadores desconocidos: {desconocidos}")
    if re.search(r"\d", re.sub(r"\{\{\w+\}\}", "", t)):
        raise FueraDeEsquema("el resumen no puede llevar cifras: usa los marcadores")
    if "{{veredicto}}" not in t[:200]:
        raise FueraDeEsquema("el resumen empieza por {{veredicto}}")
    return t
