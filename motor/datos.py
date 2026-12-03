"""Capa de carga de datos de mercado: tramo reservado, exclusiones y ajuste de las barras de 5 min.

Todo pasa por aquí: ninguna estrategia lee la base. Sin una apertura registrada (`motor.registro`),
`cargar` no devuelve ninguna barra del tramo reservado, ni siquiera para calcular el ajuste.
"""

from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

import numpy as np
import yaml

from . import CONFIG, RAIZ

MARCOS = ("1Day", "5Min")


class TramoReservado(PermissionError):
    pass


def leer_config(ruta: Path = CONFIG / "datos.yaml") -> dict:
    c = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    c["corte_reservado"] = str(c["corte_reservado"])
    for e in c.get("exclusiones") or []:
        e["antes_de"] = str(e["antes_de"])
    return c


@dataclass(frozen=True)
class Barras:
    """Barras de un símbolo y un marco, en orden. `inicio` en hora de Nueva York (texto ISO)."""
    simbolo: str
    marco: str
    inicio: np.ndarray          # str, comienzo de cada barra
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    ajustado: bool = False
    reservado_incluido: bool = False
    notas: tuple = field(default=())
    cierre_min: np.ndarray | None = None   # minuto del cierre programado de la sesión de cada barra (F3-07)
    fuente: str = "lab_velas"                 # F3-10: base de origen (config/datos.yaml)

    def __len__(self) -> int:
        return len(self.c)

    @property
    def fecha(self) -> np.ndarray:
        return np.array([s[:10] for s in self.inicio])

    def hasta(self, n: int) -> "Barras":
        """Las primeras n barras (para la prueba de truncamiento)."""
        return replace(self, inicio=self.inicio[:n], o=self.o[:n], h=self.h[:n], l=self.l[:n],
                       c=self.c[:n], v=self.v[:n],
                       cierre_min=None if self.cierre_min is None else self.cierre_min[:n])

    def a_npz(self) -> dict:
        out = {"inicio": self.inicio.astype("U25"), "o": self.o, "h": self.h, "l": self.l,
               "c": self.c, "v": self.v}
        if self.cierre_min is not None:
            out["cierre_min"] = np.asarray(self.cierre_min, dtype=np.int16)
        return out


def sesiones(barras) -> np.ndarray:
    """Número de sesión (0, 1, …) de cada barra. En diario cada barra es una sesión; en intradía, las
    barras del mismo día. Solo mira la fecha de cada barra y de las anteriores."""
    n = len(barras)
    if barras.marco == "1Day":
        return np.arange(n)
    f = np.array([s[:10] for s in barras.inicio])
    return np.r_[0, np.cumsum(f[1:] != f[:-1])].astype(int) if n else np.zeros(0, int)


# ------------------------------------------------------------------ calendario de sesiones (F3-07)

def leer_calendario(ruta: Path = CONFIG / "calendario.yaml") -> dict:
    c = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    c["desde"], c["hasta"] = str(c["desde"]), str(c["hasta"])
    c["cierres_anticipados"] = {str(k): v for k, v in (c.get("cierres_anticipados") or {}).items()}
    return c


def cierre_programado(fechas, cal: dict | None = None) -> np.ndarray:
    """Minuto del cierre programado (desde medianoche, Nueva York) de cada fecha AAAA-MM-DD."""
    cal = cal or leer_calendario()
    fechas = [str(f) for f in fechas]
    if fechas and (min(fechas) < cal["desde"] or max(fechas) > cal["hasta"]):
        raise ValueError(f"calendario: fechas fuera de [{cal['desde']}, {cal['hasta']}]; amplíe "
                         "config/calendario.yaml antes de cargar")
    anticipados = set(cal["cierres_anticipados"])
    return np.array([cal["cierre_anticipado_min"] if f in anticipados else cal["cierre_normal_min"]
                     for f in fechas], dtype=np.int16)


def comprobar_calendario(b: "Barras", cal: dict | None = None) -> dict:
    """Barras de 5 min: sesiones cuya última barra empieza 5 minutos antes del cierre anticipado y
    no están en el calendario, y fechas del calendario (dentro de lo cargado) que no terminan así.
    Solo mira lo que se cargó: nunca abre el tramo reservado."""
    cal = cal or leer_calendario()
    if b.marco != "5Min" or not len(b):
        return {"sin_calendario": [], "sin_media_jornada": []}
    f = b.fecha
    ultima = np.r_[f[1:] != f[:-1], True]
    m = cal["cierre_anticipado_min"] - 5
    hhmm = f"{m // 60:02d}:{m % 60:02d}"
    cortas = {str(d) for d, s in zip(f[ultima], b.inicio[ultima]) if s[11:16] == hhmm}
    dentro = {d for d in cal["cierres_anticipados"] if f[0] <= d <= f[-1]} & set(f[ultima].tolist())
    return {"sin_calendario": sorted(cortas - dentro), "sin_media_jornada": sorted(dentro - cortas)}


def _conectar(base: Path) -> sqlite3.Connection:
    # immutable=1: la carpeta es de solo lectura y la base no cambia; no crea -wal ni -shm.
    return sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _filas(con, simbolo, marco, desde, hasta_excl):
    q = "SELECT inicio, o, h, l, c, v FROM velas WHERE simbolo=? AND marco=?"
    args = [simbolo, marco]
    if desde:
        q += " AND substr(inicio,1,10) >= ?"
        args.append(desde)
    if hasta_excl:
        q += " AND substr(inicio,1,10) < ?"
        args.append(hasta_excl)
    return con.execute(q + " ORDER BY inicio", args).fetchall()


def base_de(fuente: str, cfg: dict) -> tuple[Path, str]:
    """Ruta y sha256 esperado de la base de una fuente (F3-10). `lab_velas` es la de siempre."""
    if fuente == "lab_velas":
        return RAIZ / cfg["base"], cfg["sha256"]
    f = (cfg.get("fuentes") or {}).get(fuente)
    if not f:
        raise ValueError(f"fuente {fuente!r} no está en config/datos.yaml")
    return RAIZ / f["base"], str(f["sha256"])


def cargar(simbolo: str, marco: str, desde: str | None = None, hasta: str | None = None, *,
           ajustar: bool = True, apertura: int | None = None, config: dict | None = None,
           base: Path | None = None, verificar_apertura=None, fuente: str = "lab_velas") -> Barras:
    """Barras de [desde, hasta] (fechas AAAA-MM-DD, ambas incluidas).

    Sin `apertura`, todo lo que empieza en `corte_reservado` o después queda fuera. Con
    `apertura`, `verificar_apertura(apertura)` (de `motor.registro`) debe confirmarla. El corte vale
    igual para todas las fuentes (F3-10). Una fuente que no es `lab_velas` solo se abre si su sha256
    coincide con el de config/datos.yaml; las exclusiones y límites conocidos son de lab_velas.
    """
    if marco not in MARCOS:
        raise ValueError(f"marco {marco!r}: use {MARCOS}")
    cfg = config or leer_config()
    if fuente != "lab_velas":
        fcfg = cfg["fuentes"][fuente] if fuente in (cfg.get("fuentes") or {}) else None
        if fcfg is None:
            raise ValueError(f"fuente {fuente!r} no está en config/datos.yaml")
        if marco not in fcfg.get("marcos", ("1Day",)):
            raise ValueError(f"{fuente}: sin marco {marco}")
        if base is None:
            base, esperado = base_de(fuente, cfg)
            if sha256(base) != esperado:
                raise ValueError(f"{fuente}: el sha256 de {base.name} no coincide con config/datos.yaml")
    base = base or (RAIZ / cfg["base"])
    corte = cfg["corte_reservado"]
    if apertura is not None:
        if verificar_apertura is None or not verificar_apertura(apertura):
            raise TramoReservado(f"apertura {apertura} no registrada")
        limite = None
    else:
        limite = corte
        if desde and desde >= corte:
            raise TramoReservado(f"{desde} está en el tramo reservado (desde {corte})")
    hasta_excl = None
    if hasta:
        hasta_excl = str(np.datetime64(hasta) + np.timedelta64(1, "D"))
    if limite and (hasta_excl is None or hasta_excl > limite):
        hasta_excl = limite

    notas = []
    for e in cfg.get("exclusiones") or []:
        if e.get("fuente", "lab_velas") == fuente and e["simbolo"] == simbolo and e.get("marco", marco) == marco:
            if desde is None or desde < e["antes_de"]:
                desde = e["antes_de"]
                notas.append(f"excluido antes de {e['antes_de']}: {' '.join(str(e['motivo']).split())}")

    for lc in cfg.get("limites_conocidos") or []:
        if lc.get("fuente", "lab_velas") == fuente and lc["simbolo"] == simbolo:
            notas.append("límite conocido: " + " ".join(str(lc["nota"]).split()))

    con = _conectar(base)
    try:
        filas = _filas(con, simbolo, marco, desde, hasta_excl)
        if not filas:
            raise ValueError(f"sin datos para {simbolo} {marco} en ese rango")
        b = _a_barras(simbolo, marco, filas)
        b = replace(b, reservado_incluido=apertura is not None, notas=tuple(notas), fuente=fuente)
        if marco == "5Min" and ajustar and cfg.get("ajuste_5min", {}).get("activo", True):
            fechas = sorted({s[:10] for s in b.inicio})
            dias = _filas(con, simbolo, "1Day", fechas[0], str(np.datetime64(fechas[-1]) + np.timedelta64(1, "D")))
            aj = ajuste_dividendos(b, _a_barras(simbolo, "1Day", dias), cfg["ajuste_5min"])
            b = aplicar_ajuste(b, aj)
        cal = leer_calendario()
        if fuente != "lab_velas" and (b.fecha[0] < cal["desde"] or b.fecha[-1] > cal["hasta"]):
            # Historia larga de otra fuente: el calendario empieza en 2016 (F3-10).
            return replace(b, notas=b.notas + (f"sin calendario de sesiones fuera de [{cal['desde']}, {cal['hasta']}]",))
        b = replace(b, cierre_min=cierre_programado(b.fecha, cal))
        dif = comprobar_calendario(b, cal)
        if dif["sin_calendario"] or dif["sin_media_jornada"]:
            b = replace(b, notas=b.notas + (f"calendario: no coincide con los datos: {dif}",))
        return b
    finally:
        con.close()


def disponibles(config: dict | None = None, base: Path | None = None) -> dict[str, set]:
    """{marco: {símbolos}} de la base de siempre. Solo lee nombres, ningún precio (F4-01)."""
    cfg = config or leer_config()
    con = _conectar(base or (RAIZ / cfg["base"]))
    try:
        out: dict[str, set] = {}
        for s, m in con.execute("SELECT DISTINCT simbolo, marco FROM velas"):
            out.setdefault(m, set()).add(s)
        return out
    finally:
        con.close()


def _a_barras(simbolo, marco, filas) -> Barras:
    inicio = np.array([f[0] for f in filas])
    m = np.array([f[1:] for f in filas], dtype=float)
    return Barras(simbolo, marco, inicio, m[:, 0], m[:, 1], m[:, 2], m[:, 3], m[:, 4])


# ------------------------------------------------------------------ ajuste de las barras de 5 min

@dataclass
class Ajuste:
    fechas: np.ndarray        # días con barras de 5 min
    log_razon: np.ndarray     # log(diaria ajustada / 5 min sin ajustar), medido cada día
    log_factor: np.ndarray    # el factor escalonado que se aplica cada día
    escalones: list           # [(fecha, cambio de log_factor)]


def agregar_por_dia(b: Barras) -> dict:
    fechas = b.fecha
    cortes = np.flatnonzero(np.r_[True, fechas[1:] != fechas[:-1]])
    fin = np.r_[cortes[1:], len(fechas)]
    return {
        "fecha": fechas[cortes],
        "o": b.o[cortes],
        "h": np.maximum.reduceat(b.h, cortes),
        "l": np.minimum.reduceat(b.l, cortes),
        "c": b.c[fin - 1],
    }


def ajuste_dividendos(b5: Barras, b1: Barras, cfg: dict) -> Ajuste:
    """Factor de ajuste por día, en escalones (días ex-dividendo).

    Cada día se mide log(diaria/5 min) con la mediana de apertura, máximo, mínimo y cierre, que
    tapa el ruido de las subastas. Un escalón se acepta donde la mediana de los `ventana` días
    siguientes difiere de la de los anteriores en más de `umbral_escalon`, y es el máximo local.
    Entre escalones, el factor es la mediana de la razón medida en ese tramo.
    """
    a = agregar_por_dia(b5)
    d1 = {f: i for i, f in enumerate(b1.fecha)}
    comunes = np.array([f in d1 for f in a["fecha"]])
    if not comunes.all():
        faltan = a["fecha"][~comunes][:5]
        raise ValueError(f"{b5.simbolo}: días de 5 min sin diaria: {list(faltan)}")
    idx = np.array([d1[f] for f in a["fecha"]])
    razones = np.vstack([np.log(getattr(b1, k)[idx] / a[k]) for k in ("o", "h", "l", "c")])
    x = np.median(razones, axis=0)
    w, umbral = int(cfg.get("ventana", 5)), float(cfg.get("umbral_escalon", 0.0008))
    n = len(x)
    salto = np.zeros(n)
    for k in range(1, n):
        antes = x[max(0, k - w):k]
        despues = x[k:min(n, k + w)]
        salto[k] = np.median(despues) - np.median(antes)
    candidatos = [k for k in range(1, n) if abs(salto[k]) > umbral
                  and abs(salto[k]) == np.max(np.abs(salto[max(1, k - w):min(n, k + w + 1)]))]
    # Un escalón por grupo de candidatos vecinos. La mediana deja una meseta de varios días, así
    # que el día exacto es el del mayor salto de un día al siguiente (del mismo signo) en la zona.
    grupos: list[list[int]] = []
    for k in candidatos:
        if grupos and k - grupos[-1][-1] <= w:
            grupos[-1].append(k)
        else:
            grupos.append([k])
    elegidos = []
    for g in grupos:
        signo = np.sign(salto[g[0]])
        zona = range(max(1, g[0] - w), min(n, g[-1] + w + 1))
        k = max(zona, key=lambda j: signo * (x[j] - x[j - 1]))
        if not elegidos or k > elegidos[-1]:
            elegidos.append(k)
    bordes = [0] + elegidos + [n]
    log_factor = np.empty(n)
    for i, j in zip(bordes[:-1], bordes[1:]):
        log_factor[i:j] = np.median(x[i:j])
    escalones = [(a["fecha"][k], float(log_factor[k] - log_factor[k - 1])) for k in elegidos]
    return Ajuste(a["fecha"], x, log_factor, escalones)


def aplicar_ajuste(b: Barras, aj: Ajuste) -> Barras:
    por_fecha = dict(zip(aj.fechas, aj.log_factor))
    f = np.exp(np.array([por_fecha[s[:10]] for s in b.inicio]))
    return replace(b, o=b.o * f, h=b.h * f, l=b.l * f, c=b.c * f, ajustado=True,
                   notas=b.notas + (f"ajuste por dividendos: {len(aj.escalones)} escalones",))


def escalones_por_anio(aj: Ajuste) -> dict[str, int]:
    out: dict[str, int] = {}
    for f, _ in aj.escalones:
        out[f[:4]] = out.get(f[:4], 0) + 1
    return out
