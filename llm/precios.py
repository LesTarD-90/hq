"""Precios de config/precios.yaml y cálculo de costos."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
PRECIOS_POR_DEFECTO = RAIZ / "config" / "precios.yaml"
MILLON = 1_000_000


@dataclass(frozen=True)
class Uso:
    """Tokens de una llamada, ya separados (ninguno incluye a otro)."""
    entrada: int = 0            # entrada sin caché
    cache_lectura: int = 0
    cache_escritura: int = 0
    salida: int = 0             # incluye razonamiento/thinking
    razonamiento: int | None = None   # parte de `salida` que fue razonamiento (informativo; None = no lo dio)

    @property
    def entrada_total(self) -> int:
        return self.entrada + self.cache_lectura + self.cache_escritura


class ModeloDesconocido(KeyError):
    pass


def leer(ruta: Path | str = PRECIOS_POR_DEFECTO) -> dict:
    return yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))


def precio(precios: dict, proveedor: str, modelo: str) -> dict:
    try:
        return precios["modelos"][proveedor][modelo]
    except KeyError:
        raise ModeloDesconocido(f"{proveedor}/{modelo} no está en precios.yaml") from None


def costo(p: dict, uso: Uso) -> float:
    """Costo en USD con las tarifas normales (no lote)."""
    return (uso.entrada * p["entrada"]
            + uso.cache_lectura * p["cache_lectura"]
            + uso.cache_escritura * p["cache_escritura"]
            + uso.salida * p["salida"]) / MILLON


def costo_maximo(p: dict, tokens_entrada: int, max_salida: int) -> float:
    """Cota superior antes de llamar: toda la entrada al precio más caro (sin caché o escritura
    en caché) y la salida al máximo permitido."""
    peor_entrada = max(p["entrada"], p["cache_escritura"])
    return (tokens_entrada * peor_entrada + max_salida * p["salida"]) / MILLON
