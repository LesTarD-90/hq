"""Plantilla de estrategia de HQ. Copia este archivo y cambia solo `posiciones`.

Reglas (las vigila el motor, no la buena voluntad):
- `posiciones(barras, params)` es una función pura: mismos datos y parámetros, mismo resultado.
- Devuelve un array de largo len(barras). El valor k es la posición decidida al CIERRE de la barra k
  (puede usar datos hasta k). El motor la mantiene durante la barra k+1: el desfase lo pone él.
- Posición entre 0 (efectivo) y 1 (todo invertido). Fuera de eso se recorta.
- Corre en el sandbox: sin red, sin archivos, solo numpy y la biblioteca estándar.
- Si mira el futuro, la prueba de truncamiento la rechaza.

`barras` tiene: inicio (texto ISO, hora de Nueva York), o, h, l, c, v (arrays), fecha y cierre_min.
- cierre_min[k]: minuto (desde medianoche, Nueva York) del cierre programado de la sesión de la barra k
  (960 = 16:00; 780 = 13:00 en media jornada). En 5 min, la última barra de la sesión es la que cumple
  minuto_de_inicio + 5 == cierre_min. Para "la última barra de la sesión" o "las medias jornadas" se usa
  siempre cierre_min: una estrategia no lleva su propia lista de fechas (F4-01).
"""
import numpy as np


def posiciones(barras, params):
    n = int(params.get("dias", 20))
    c = np.asarray(barras.c, dtype=float)
    w = np.zeros(len(c))
    if len(c) > n:
        media = np.convolve(c, np.ones(n) / n, mode="valid")    # media de c[k-n+1..k]
        w[n - 1:] = (c[n - 1:] > media).astype(float)
    return w
