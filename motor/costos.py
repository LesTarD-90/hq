"""Modelo de costos como pieza aparte (fichas 24 y 60). Los parámetros salen de config/motor.yaml.

costo por unidad de capital operada = medio spread + Y·σ·sqrt(Q/V) + comisión + cargos de venta
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ModeloCostos:
    medio_spread: float = 0.0001          # fracción (1 pb)
    y_impacto: float = 1.0                # constante Y de la regla de la raíz
    comision: float = 0.0                 # fracción del valor operado
    cargos_venta: float = 0.0             # fracción del valor vendido (SEC, FINRA)
    capital: float = 10_000.0             # dólares (para el impacto y la capacidad)

    @classmethod
    def desde_config(cls, cfg: dict) -> "ModeloCostos":
        return cls(**{k: float(v) for k, v in cfg.items() if k in cls.__dataclass_fields__})

    def por_unidad(self, cambio, sigma=0.0, valor_dia=np.inf) -> np.ndarray:
        """Costo, en fracción del capital, de cambiar la posición en `cambio` (con signo).

        sigma: volatilidad diaria del activo. valor_dia: dólares negociados en un día.
        """
        d = np.asarray(cambio, dtype=float)
        a = np.abs(d)
        participacion = np.where(np.isfinite(valor_dia), a * self.capital / np.maximum(valor_dia, 1e-12), 0.0)
        unidad = self.medio_spread + self.y_impacto * np.asarray(sigma) * np.sqrt(participacion) + self.comision
        venta = np.where(d < 0, self.cargos_venta, 0.0)
        return a * (unidad + venta)


def costo_orden(precio: float, medio_tick: float, sigma: float, acciones: float, volumen: float,
                y: float = 1.0) -> dict:
    """Costo de una orden por la regla de la raíz, en fracción y en dólares (ficha 60)."""
    medio = medio_tick / precio
    impacto = y * sigma * (acciones / volumen) ** 0.5
    total = medio + impacto
    return {"medio_spread": medio, "impacto": impacto, "total": total, "dolares": total * acciones * precio}
