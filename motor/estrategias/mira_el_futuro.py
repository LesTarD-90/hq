"""Estrategia con el error de alineación de la ficha 24: usa la subida del día siguiente.
Existe solo para comprobar que la prueba de truncamiento la rechaza."""
import numpy as np


def posiciones(barras, params):
    n = int(params.get("dias", 20))
    c = np.asarray(barras.c, dtype=float)
    w = np.zeros(len(c))
    if len(c) > n:
        media = np.convolve(c, np.ones(n) / n, mode="valid")
        sube = (c[n - 1:] > media).astype(float)
        w[n - 2:-1] = sube          # ERROR plantado: la decisión del cierre k+1 se pone en k
    return w
