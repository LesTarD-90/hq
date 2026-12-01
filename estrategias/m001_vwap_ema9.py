"""M001 — Cruce alcista de EMA 9 sobre VWAP de sesión, SPY 5 min, solo largos.

Programa `hipotesis/M001-hipotesis.md` (reglas 1-7, "Precisiones" y "Medias jornadas programadas").
Sobre la plantilla del motor (`motor/estrategias/plantilla.py`): `posiciones(barras, params)` es pura;
el valor k es la posición decidida al CIERRE de la barra k con datos hasta k, y el motor la mantiene
durante la barra k+1. Solo numpy y la biblioteca estándar (corre en el sandbox).

Parámetro: `barras_sin_entrar` (variante A = 0, variante B = 6).
"""
import numpy as np

# Cierres anticipados programados de la bolsa de Nueva York en el tramo de trabajo (13:00, última
# barra con inicio 12:55). Copiadas de la hipótesis; un test comprueba que coinciden con el archivo.
MEDIAS_JORNADAS = frozenset({
    "2016-11-25", "2017-11-24", "2018-11-23", "2019-11-29", "2020-11-27", "2021-11-26", "2022-11-25",
    "2023-11-24",                                                    # viernes después de Acción de Gracias
    "2017-07-03", "2018-07-03", "2019-07-03", "2023-07-03", "2024-07-03",   # víspera del 4 de julio
    "2018-12-24", "2019-12-24", "2020-12-24",                                # Nochebuena
})

ALFA = 2.0 / (9 + 1)          # EMA 9: EMA[k] = 0.2·c[k] + 0.8·EMA[k−1]
APERTURA_MIN = 9 * 60 + 30    # 9:30, inicio de la barra 0 por reloj


def _hora(inicio: str) -> tuple[str, int]:
    """(fecha AAAA-MM-DD, minutos desde medianoche) del texto ISO en hora de Nueva York."""
    return inicio[:10], int(inicio[11:13]) * 60 + int(inicio[14:16])


def indicadores(barras):
    """EMA 9 continua (no se reinicia) y VWAP de sesión (NaN si el volumen acumulado es 0).

    Cada valor k usa solo barras hasta k.
    """
    c = np.asarray(barras.c, dtype=float)
    h = np.asarray(barras.h, dtype=float)
    l = np.asarray(barras.l, dtype=float)
    v = np.asarray(barras.v, dtype=float)
    n = len(c)
    ema = np.empty(n)
    vwap = np.full(n, np.nan)
    fecha_prev = None
    suma_pv = suma_v = 0.0
    for k in range(n):
        fecha = barras.inicio[k][:10]
        if fecha != fecha_prev:                      # sesión nueva: el VWAP se reinicia
            suma_pv = suma_v = 0.0
            fecha_prev = fecha
        tp = (h[k] + l[k] + c[k]) / 3.0
        suma_pv += tp * v[k]
        suma_v += v[k]
        if suma_v > 0:
            vwap[k] = suma_pv / suma_v
        ema[k] = c[k] if k == 0 else ALFA * c[k] + (1.0 - ALFA) * ema[k - 1]
    return ema, vwap


def posiciones(barras, params):
    sin_entrar = int(params.get("barras_sin_entrar", 0))
    c = np.asarray(barras.c, dtype=float)
    ema, vwap = indicadores(barras)
    n = len(c)
    w = np.zeros(n)
    pos = 0.0
    k_entrada = -1
    fecha_prev = None
    for k in range(n):
        fecha, minutos = _hora(barras.inicio[k])
        primera = fecha != fecha_prev                # primera barra con datos del día (precisión 4)
        fecha_prev = fecha
        indice_reloj = (minutos - APERTURA_MIN) // 5     # precisión 3: barra i empieza 9:30 + 5·i
        ultima = minutos == (12 * 60 + 55 if fecha in MEDIAS_JORNADAS else 15 * 60 + 55)

        # Regla 1 y precisiones 4 y 5: k−1 de la misma fecha y VWAP definido en k y en k−1.
        cruce = (not primera and not np.isnan(vwap[k]) and not np.isnan(vwap[k - 1])
                 and ema[k] > vwap[k] and ema[k - 1] <= vwap[k - 1])

        if pos == 1.0:
            # Regla 3, desde el cierre de k_entrada+1 (precisión 1). Si sale, un cruce en esta
            # misma barra se pierde (precisión 2); con posición 1 un cruce no hace nada.
            if k > k_entrada and c[k] < ema[k]:
                pos = 0.0
        elif cruce and not ultima and indice_reloj >= sin_entrar:     # regla 2 (y 5)
            pos = 1.0
            k_entrada = k

        if ultima:                                   # regla 4: por reloj, nunca por "no hay siguiente"
            pos = 0.0
        w[k] = pos
    return w
