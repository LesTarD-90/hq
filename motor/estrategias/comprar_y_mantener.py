"""Comprar y mantener: posición 1 desde el cierre de la primera barra."""
import numpy as np


def posiciones(barras, params):
    return np.ones(len(barras.c))
