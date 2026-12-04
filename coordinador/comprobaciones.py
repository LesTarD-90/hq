"""Comprobaciones del código escrito por una IA (F4-01, ajustes 1-3 de Claude).

Todo código de IA corre solo dentro de `hq-caja` (el `ejecutor`). Lo que vuelve son números; las
comparaciones se hacen aquí, con código de HQ, y siempre sobre datos simulados:
1. Casos: barras inventadas por otra llamada (paso 4a) y posiciones esperadas. Ningún test escrito por
   una IA se ejecuta: los casos son datos.
2. Comprobaciones propias: largo, sin NaN, entre 0 y 1, pureza (la misma variante dos veces en el
   mismo trabajo da lo mismo), truncamiento, e invariantes de la lista cerrada de `esquemas`.
3. Reglas de operación del negocio (3, 5, 8 y 9) que la hipótesis no cumple tal como se probó.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from motor import corrida, datos, simulacion

from . import esquemas

TOL = 1e-9


def barras_de_caso(caso: dict, marco: str) -> tuple[datos.Barras, list]:
    """Barras armadas por HQ desde el formato del caso, y [(índice, esperado, etiqueta)] de sus esperados.
    En 1Day (por tramos) no hay feriados ni medias jornadas: cierre_min = 960 en todas."""
    # El caso ya pasó por esquemas.casos con los topes de la config; aquí solo se arma.
    b = esquemas.armar_diario(caso, 10 ** 6) if marco == "1Day" else esquemas.armar_barras(caso, marco)
    x = datos.Barras("CASO", marco, np.array(b["inicio"]), *(np.asarray(b[k], dtype=float) for k in "ohlcv"),
                     notas=("caso inventado",))
    cierre = np.full(len(x), 960, dtype=np.int16) if marco == "1Day" else datos.cierre_programado(x.fecha)
    return replace(x, cierre_min=cierre, fuente="simulado"), esquemas.esperados(caso, marco, b)


def _correr(ejecutor, trabajo: dict, src: str, barras) -> tuple[dict | None, str | None]:
    try:
        r = ejecutor(trabajo, src, barras)
    except Exception as e:  # noqa: BLE001 — cualquier fallo de la caja vuelve como texto
        return None, f"{type(e).__name__}: {e}"
    if r.get("estado") != "ok" or "decisiones" not in r:
        return None, (r.get("motivo") or r.get("registro") or "la caja no devolvió decisiones")[-1500:]
    return r["decisiones"], None


def correr_casos(src: str, spec: dict, casos: list[dict], ejecutor, avisar_trabajo=None) -> list[dict]:
    """Un trabajo de la caja por caso. Devuelve los fallos (vacío si todo pasa)."""
    fallos = []
    for j, c in enumerate(casos):
        b, esperados = barras_de_caso(c, spec["marco"])
        t = {"parametros": [spec["variantes"][c["variante"]]], "cortes": [], "limite_segundos": 300,
             "simbolo": "CASO", "marco": spec["marco"]}
        dec, err = _correr(ejecutor, t, src, b)
        if avisar_trabajo:
            avisar_trabajo(f"caso {j}")
        if err:
            fallos.append({"caso": j, "nombre": c["nombre"], "regla": c["regla"], "error": err})
            continue
        d = dec["p0"]
        for k, e, etiqueta in esperados:
            obtenido = float(d[k])
            if not np.isfinite(obtenido) or abs(obtenido - e["posicion"]) > TOL:
                fallos.append({"caso": j, "nombre": c["nombre"], "regla": c["regla"], **etiqueta,
                               "inicio": str(b.inicio[k]), "esperado": e["posicion"], "obtenido": obtenido})
    return fallos


def comprobar_simulado(src: str, spec: dict, ejecutor, cfg: dict) -> dict:
    """Todas las variantes, dos veces cada una, con cortes de truncamiento, sobre barras simuladas."""
    sim = cfg["simulado"]
    marco = spec["marco"]
    b = simulacion.barras_simuladas(marco, int(sim[f"sesiones_{marco}"]), int(sim["semilla"]))
    k = len(spec["variantes"])
    cortes = corrida.cortes_truncamiento(len(b), int(sim["cortes_truncamiento"]), int(sim["semilla"]))
    t = {"parametros": spec["variantes"] * 2, "cortes": cortes, "limite_segundos": 900, "simbolo": "SIM",
         "marco": marco}
    dec, err = _correr(ejecutor, t, src, b)
    if err:
        return {"fallos": [{"comprobacion": "caja", "error": err}], "decisiones": None, "barras": b}
    fallos = []
    n = len(b)
    for i in range(k):
        d = np.asarray(dec[f"p{i}"], dtype=float)
        v = f"variante {i}"
        if d.shape != (n,):
            fallos.append({"comprobacion": "largo", "variante": i, "error": f"{d.shape} en vez de ({n},)"})
            continue
        if not np.all(np.isfinite(d)):
            fallos.append({"comprobacion": "sin_nan", "variante": i,
                           "error": f"{int(np.sum(~np.isfinite(d)))} valores NaN o infinitos"})
        fuera = np.flatnonzero((d < 0) | (d > spec["posicion"]["maximo"] + TOL))
        if len(fuera):
            fallos.append({"comprobacion": "rango", "variante": i,
                           "error": f"{len(fuera)} posiciones fuera de [0, {spec['posicion']['maximo']}]; "
                                    f"primera en la barra {int(fuera[0])} ({b.inicio[fuera[0]]}): {d[fuera[0]]}"})
        if not np.array_equal(d, np.asarray(dec[f"p{i + k}"], dtype=float), equal_nan=True):
            fallos.append({"comprobacion": "pureza", "variante": i,
                           "error": "dos llamadas iguales dieron posiciones distintas"})
        malos = [c for c in cortes if c < n and not np.array_equal(dec.get(f"corte_{i}_{c}"), d[:c], equal_nan=True)]
        if malos:
            fallos.append({"comprobacion": "truncamiento", "variante": i,
                           "error": f"mira el futuro: con las primeras {malos[0]} barras decide distinto"})
        for f in invariantes(d, b, spec):
            fallos.append({"comprobacion": "invariante", "variante": i, **f, "nombre": v})
    return {"fallos": fallos, "decisiones": {i: np.asarray(dec[f"p{i}"], dtype=float) for i in range(k)}, "barras": b}


def _ultimas_de_sesion(b) -> np.ndarray:
    """Barras de 5 min cuyo fin coincide con el cierre programado de su sesión."""
    if b.marco != "5Min":
        return np.zeros(len(b), bool)
    minuto = np.array([int(s[11:13]) * 60 + int(s[14:16]) for s in b.inicio])
    return minuto + 5 == np.asarray(b.cierre_min)


def _entradas_por_sesion(d, b) -> np.ndarray:
    ses = datos.sesiones(b)
    previo = np.r_[0.0, d[:-1]]
    entradas = (d > TOL) & (previo <= TOL)
    return np.bincount(ses, weights=entradas.astype(float), minlength=int(ses[-1]) + 1 if len(ses) else 0)


def invariantes(d: np.ndarray, b, spec: dict) -> list[dict]:
    out = []
    for inv in spec.get("invariantes") or []:
        if inv["tipo"] == "plana_al_cierre":
            if b.marco != "5Min":
                continue
            malas = np.flatnonzero(_ultimas_de_sesion(b) & (np.abs(d) > TOL))
            if len(malas):
                out.append({"invariante": "plana_al_cierre",
                            "error": f"{len(malas)} sesiones terminan con posición; primera {b.inicio[malas[0]]}"})
        elif inv["tipo"] == "binaria":
            malas = np.flatnonzero((np.abs(d) > TOL) & (np.abs(d - 1) > TOL))
            if len(malas):
                out.append({"invariante": "binaria", "error": f"{len(malas)} posiciones que no son 0 ni 1"})
        elif inv["tipo"] == "max_entradas_por_sesion":
            e = _entradas_por_sesion(d, b)
            if len(e) and e.max() > inv["n"]:
                out.append({"invariante": "max_entradas_por_sesion",
                            "error": f"hasta {int(e.max())} entradas en una sesión (máximo {inv['n']})"})
    return out


def reglas_operacion(spec: dict, decisiones: dict | None, b) -> list[dict]:
    """Qué reglas del negocio no cumple la hipótesis tal como se probó (crítica de Codex, punto 8).
    Se mide con las posiciones sobre datos simulados: dependen de las reglas, no de los precios."""
    out = [{"regla": 3, "que": "1 % de riesgo por operación y tamaño según volatilidad",
            "estado": "no comprobado", "por_que": "el tamaño de posición entra en la fase 5"}]
    maximo = spec["posicion"]["maximo"]
    out.append({"regla": 5, "que": "efectivo mínimo de 10 %",
                "estado": "no cumple" if maximo > 0.9 else "cumple",
                "por_que": f"la posición máxima es {maximo:g}"})
    out.append({"regla": 8, "que": "toda orden lleva un stop",
                "estado": "cumple" if spec.get("stop") else "no cumple",
                "por_que": "la regla declara un stop" if spec.get("stop") else "la regla no lleva stop de pérdida"})
    if decisiones and b is not None and b.marco == "5Min":
        mx = max(int(_entradas_por_sesion(d, b).max()) for d in decisiones.values())
        out.append({"regla": 9, "que": "máximo 3 operaciones intradía por día",
                    "estado": "no cumple" if mx > 3 else "cumple", "por_que": f"hasta {mx} entradas en una sesión simulada"})
        cortas = np.isin(b.fecha, list(datos.leer_calendario()["cierres_anticipados"]))
        opera = any(np.any(np.abs(d[cortas]) > TOL) for d in decisiones.values())
        out.append({"regla": 9, "que": "no operar en medias jornadas",
                    "estado": "no cumple" if opera else "cumple",
                    "por_que": "toma posición en medias jornadas" if opera else "no opera en medias jornadas"})
    out.append({"regla": 9, "que": "pausa de 30 min tras una pérdida; días de Fed, inflación, empleo y resultados",
                "estado": "no comprobado", "por_que": "HQ todavía no tiene ese calendario"})
    return out
