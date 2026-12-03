"""Lector de precios de Schwab (F3-10): OAuth y `pricehistory`, nada más.

Reglas:
- El cliente solo puede usar las tres URL de `PERMITIDAS`. Cualquier otra se rechaza antes de salir
  (y `tests/test_schwab_solo_precios.py` lo vigila). HQ no toca cuentas, posiciones ni órdenes.
- Las llaves (`SCHWAB_APP_KEY`, `SCHWAB_APP_SECRET`) se leen de `secrets/.env` y nunca van al entorno.
- Los tokens viven en `secrets/schwab_tokens.json` (600). Ningún mensaje de error lleva la respuesta
  de `/token`, cabeceras, llaves ni tokens.
- `login` no abre puertos: Lestard pega en la terminal la dirección a la que lo devuelve Schwab.

Uso (como hq, en /home/hq/HQ):
    venv/bin/python -m fuentes.schwab login
    venv/bin/python -m fuentes.schwab estado
    venv/bin/python -m fuentes.schwab descargar [--base RUTA] [SIMBOLO ...]
    venv/bin/python -m fuentes.schwab revisar  [--base RUTA]
    venv/bin/python -m fuentes.schwab comparar [--base RUTA]
"""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import sqlite3
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from zoneinfo import ZoneInfo

import httpx

RAIZ = Path(__file__).resolve().parent.parent
SECRETOS = RAIZ / "secrets" / ".env"
TOKENS = RAIZ / "secrets" / "schwab_tokens.json"
BASE_DESCARGA = RAIZ / "datos" / "descargas" / "lab_velas_schwab.db"

URL_AUTORIZAR = "https://api.schwabapi.com/v1/oauth/authorize"
URL_TOKEN = "https://api.schwabapi.com/v1/oauth/token"
URL_PRECIOS = "https://api.schwabapi.com/marketdata/v1/pricehistory"
PERMITIDAS = frozenset({URL_AUTORIZAR, URL_TOKEN, URL_PRECIOS})

RETORNO = "https://127.0.0.1:8182"          # confirmada por Lestard (2026-12-02)
VIDA_REFRESH = timedelta(days=7)            # según terceros; Schwab no la alarga al renovar
MARGEN_ACCESO = 60                          # segundos: se renueva el access token antes de que venza
SIMBOLOS = ("SPY", "QQQ", "IXUS", "BIL", "BND", "GLD")
DESDE = "1980-01-01"
NY = ZoneInfo("America/New_York")


class ErrorSchwab(Exception):
    """Fallo de Schwab o del flujo. El texto nunca lleva llaves, tokens ni la respuesta de /token."""


class HayQueEntrar(ErrorSchwab):
    """No hay tokens o el refresh token venció: hace falta `login`."""


# ------------------------------------------------------------------ llaves y tokens

def _llaves(ruta: Path = SECRETOS) -> tuple[str, str]:
    from servicio import secretos
    s = secretos.leer(ruta, obligatorias=("SCHWAB_APP_KEY", "SCHWAB_APP_SECRET"))
    return s["SCHWAB_APP_KEY"], s["SCHWAB_APP_SECRET"]


def _guardar_tokens(datos: dict, ruta: Path = TOKENS) -> None:
    """Escritura atómica con 600 desde el primer byte."""
    fd, tmp = tempfile.mkstemp(dir=ruta.parent, prefix=".schwab_tokens.")
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(datos, f)
        os.replace(tmp, ruta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _leer_tokens(ruta: Path = TOKENS) -> dict:
    if not ruta.is_file():
        raise HayQueEntrar("no hay tokens de Schwab: hace falta `login`")
    if ruta.stat().st_mode & 0o077:
        raise ErrorSchwab(f"permisos abiertos en {ruta.name}; usa 600")
    return json.loads(ruta.read_text(encoding="utf-8"))


def dias_restantes(ruta: Path = TOKENS, ahora: datetime | None = None) -> float | None:
    """Días que le quedan al refresh token (None si no hay login). Solo lee la fecha de emisión."""
    try:
        t = _leer_tokens(ruta)
    except ErrorSchwab:
        return None
    ahora = ahora or datetime.now(timezone.utc)
    emitido = datetime.fromisoformat(t["refresh_emitido_utc"])
    return (emitido + VIDA_REFRESH - ahora).total_seconds() / 86400


# ------------------------------------------------------------------ HTTP con lista blanca

def _comprobar_url(url: str) -> None:
    if url not in PERMITIDAS:
        raise ErrorSchwab("URL no permitida para el cliente de Schwab")


class Cliente:
    def __init__(self, http: httpx.Client | None = None, ruta_tokens: Path = TOKENS,
                 ruta_secretos: Path = SECRETOS, dormir=time.sleep):
        self.http = http or httpx.Client(timeout=30)
        self.ruta_tokens = ruta_tokens
        self.ruta_secretos = ruta_secretos
        self.dormir = dormir

    def _basic(self) -> str:
        k, s = _llaves(self.ruta_secretos)
        return "Basic " + base64.b64encode(f"{k}:{s}".encode()).decode()

    def _post_token(self, datos: dict) -> dict:
        _comprobar_url(URL_TOKEN)
        try:
            r = self.http.post(URL_TOKEN, data=datos, headers={"Authorization": self._basic()})
        except httpx.HTTPError as e:
            raise ErrorSchwab(f"sin respuesta de /token ({type(e).__name__})") from None
        if r.status_code != 200:
            # Sin cuerpo: puede traer detalles de la sesión.
            if datos.get("grant_type") == "refresh_token" and r.status_code in (400, 401):
                raise HayQueEntrar(f"Schwab rechazó la renovación ({r.status_code}): hace falta `login`")
            raise ErrorSchwab(f"/token respondió {r.status_code}")
        try:
            return r.json()
        except ValueError:
            raise ErrorSchwab("/token devolvió algo que no es JSON") from None

    # ---- login
    @staticmethod
    def enlace() -> str:
        k, _ = _llaves()
        return URL_AUTORIZAR + "?" + urlencode({"client_id": k, "redirect_uri": RETORNO})

    @staticmethod
    def codigo_de(direccion: str) -> str:
        """El `code` de la dirección de retorno, decodificado una vez (llega con %40)."""
        direccion = direccion.strip()
        p = urlsplit(direccion)
        if f"{p.scheme}://{p.netloc}" != RETORNO:
            raise ErrorSchwab("la dirección no empieza por la de retorno registrada")
        codigos = parse_qs(p.query).get("code")
        if not codigos or not codigos[0]:
            raise ErrorSchwab("la dirección no trae `code`")
        return codigos[0]

    def entrar(self, direccion: str, ahora: datetime | None = None) -> None:
        t = self._post_token({"grant_type": "authorization_code", "code": self.codigo_de(direccion),
                              "redirect_uri": RETORNO})
        ahora = ahora or datetime.now(timezone.utc)
        self._guardar(t, ahora, refresh_emitido=ahora)

    def _guardar(self, t: dict, ahora: datetime, refresh_emitido: datetime) -> None:
        if not t.get("access_token") or not t.get("refresh_token"):
            raise ErrorSchwab("/token no devolvió los dos tokens")
        _guardar_tokens({
            "access_token": t["access_token"], "refresh_token": t["refresh_token"],
            "access_vence_utc": (ahora + timedelta(seconds=int(t.get("expires_in", 1800)))).isoformat(),
            "refresh_emitido_utc": refresh_emitido.isoformat(),
        }, self.ruta_tokens)

    # ---- acceso
    def _acceso(self) -> str:
        t = _leer_tokens(self.ruta_tokens)
        ahora = datetime.now(timezone.utc)
        if datetime.fromisoformat(t["refresh_emitido_utc"]) + VIDA_REFRESH <= ahora:
            raise HayQueEntrar("el refresh token de Schwab venció: hace falta `login`")
        if datetime.fromisoformat(t["access_vence_utc"]) - timedelta(seconds=MARGEN_ACCESO) > ahora:
            return t["access_token"]
        n = self._post_token({"grant_type": "refresh_token", "refresh_token": t["refresh_token"]})
        n.setdefault("refresh_token", t["refresh_token"])
        self._guardar(n, ahora, refresh_emitido=datetime.fromisoformat(t["refresh_emitido_utc"]))
        return n["access_token"]

    def precios(self, simbolo: str, desde: str = DESDE, hasta: str | None = None) -> dict:
        """Velas diarias de [desde, hasta] (hasta = ayer si falta). Ante 429: 60 s, hasta 3 veces."""
        _comprobar_url(URL_PRECIOS)
        hasta = hasta or str(datetime.now(NY).date() - timedelta(days=1))
        ms = lambda d: int(datetime.fromisoformat(d).replace(tzinfo=NY).timestamp() * 1000)  # noqa: E731
        params = {"symbol": simbolo, "periodType": "year", "frequencyType": "daily", "frequency": 1,
                  "startDate": ms(desde), "endDate": ms(hasta) + 86_399_000,
                  "needExtendedHoursData": "false", "needPreviousClose": "false"}
        for intento in range(4):
            try:
                r = self.http.get(URL_PRECIOS, params=params,
                                  headers={"Authorization": f"Bearer {self._acceso()}", "Accept": "application/json"})
            except httpx.HTTPError as e:
                raise ErrorSchwab(f"sin respuesta de pricehistory ({type(e).__name__})") from None
            if r.status_code == 429 and intento < 3:
                self.dormir(60)
                continue
            if r.status_code == 401:
                raise HayQueEntrar("pricehistory respondió 401: hace falta `login`")
            if r.status_code != 200:
                raise ErrorSchwab(f"pricehistory {simbolo} respondió {r.status_code}: {r.text[:200]}")
            return r.json()
        raise ErrorSchwab(f"pricehistory {simbolo}: 429 cuatro veces seguidas")


# ------------------------------------------------------------------ base de velas

ESQUEMA = """
CREATE TABLE IF NOT EXISTS velas (
    simbolo TEXT NOT NULL, marco TEXT NOT NULL, inicio TEXT NOT NULL,
    o REAL NOT NULL, h REAL NOT NULL, l REAL NOT NULL, c REAL NOT NULL, v REAL NOT NULL,
    PRIMARY KEY (simbolo, marco, inicio)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS descargas (
    simbolo TEXT NOT NULL, marco TEXT NOT NULL, anio INTEGER NOT NULL, completo INTEGER NOT NULL,
    descargado_en TEXT NOT NULL, filas INTEGER NOT NULL,
    PRIMARY KEY (simbolo, marco, anio)
);
CREATE TABLE IF NOT EXISTS respuestas (
    simbolo TEXT PRIMARY KEY, recibida_utc TEXT NOT NULL, velas INTEGER NOT NULL,
    horas_utc TEXT NOT NULL, empty INTEGER, previo TEXT
);
"""


def velas_de(respuesta: dict) -> tuple[list[tuple], dict]:
    """Filas (inicio, o, h, l, c, v) con `inicio` como en lab_velas.db (medianoche de Nueva York) y
    lo observado sobre `datetime` (horas UTC en que llega cada vela), para no suponer la zona."""
    filas, horas = [], {}
    for v in respuesta.get("candles") or []:
        t = datetime.fromtimestamp(v["datetime"] / 1000, timezone.utc)
        horas[t.strftime("%H:%M")] = horas.get(t.strftime("%H:%M"), 0) + 1
        d = t.astimezone(NY).date()
        inicio = datetime(d.year, d.month, d.day, tzinfo=NY).isoformat()
        filas.append((inicio, float(v["open"]), float(v["high"]), float(v["low"]), float(v["close"]),
                      float(v.get("volume") or 0)))
    return filas, horas


def descargar(cliente: Cliente, base: Path = BASE_DESCARGA, simbolos=SIMBOLOS, pausa: float = 2.0,
              dormir=time.sleep) -> dict:
    """Una petición por símbolo y una transacción por símbolo. Salta los que ya están completos."""
    base.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    con = sqlite3.connect(base)
    con.executescript(ESQUEMA)
    hechos, saltados = {}, []
    try:
        for i, s in enumerate(simbolos):
            if con.execute("SELECT 1 FROM respuestas WHERE simbolo=?", (s,)).fetchone():
                saltados.append(s)
                continue
            if i and hechos:
                dormir(pausa)
            r = cliente.precios(s)
            filas, horas = velas_de(r)
            if len({f[0] for f in filas}) != len(filas):
                raise ErrorSchwab(f"{s}: dos velas el mismo día")
            ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
            anio_actual = datetime.now(NY).year
            with con:
                con.executemany("INSERT INTO velas VALUES (?,'1Day',?,?,?,?,?,?)", [(s, *f) for f in filas])
                por_anio: dict[int, int] = {}
                for f in filas:
                    por_anio[int(f[0][:4])] = por_anio.get(int(f[0][:4]), 0) + 1
                con.executemany("INSERT INTO descargas VALUES (?,'1Day',?,?,?,?)",
                                [(s, a, int(a < anio_actual), ahora, n) for a, n in sorted(por_anio.items())])
                con.execute("INSERT INTO respuestas VALUES (?,?,?,?,?,?)",
                            (s, ahora, len(filas), json.dumps(horas, sort_keys=True), r.get("empty"),
                             json.dumps({k: r.get(k) for k in ("previousClose", "previousCloseDate")})))
            hechos[s] = len(filas)
    finally:
        con.close()
    return {"descargados": hechos, "ya_estaban": saltados, "base": str(base)}


# ------------------------------------------------------------------ CLI

def _cmd_login(a) -> int:
    print("1. Abre este enlace en tu navegador, entra en Schwab y aprueba el acceso:\n")
    print("   " + Cliente.enlace() + "\n")
    print("2. Schwab te lleva a una página que no carga (https://127.0.0.1:8182/?code=...). Es normal.")
    print("   Copia la dirección completa de la barra del navegador y pégala aquí (no se verá al pegarla).\n")
    direccion = getpass.getpass("Dirección: ")
    try:
        Cliente().entrar(direccion)
    except ErrorSchwab as e:
        print(f"No se pudo entrar: {e}", file=sys.stderr)
        return 1
    print(f"Listo. Tokens guardados en {TOKENS.relative_to(RAIZ)} (600). "
          f"El acceso vence en {dias_restantes():.1f} días.")
    return 0


def _cmd_estado(a) -> int:
    d = dias_restantes()
    print("Schwab: sin login" if d is None else f"Schwab: al token le quedan {d:.1f} días")
    return 0


def _cmd_descargar(a) -> int:
    try:
        out = descargar(Cliente(), Path(a.base), tuple(a.simbolos) or SIMBOLOS)
    except HayQueEntrar as e:
        print(f"{e}. Lo descargado queda guardado; tras el login, `descargar` sigue con lo que falta.",
              file=sys.stderr)
        return 2
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m fuentes.schwab")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login").set_defaults(f=_cmd_login)
    sub.add_parser("estado").set_defaults(f=_cmd_estado)
    d = sub.add_parser("descargar")
    d.add_argument("simbolos", nargs="*")
    d.add_argument("--base", default=str(BASE_DESCARGA))
    d.set_defaults(f=_cmd_descargar)
    for nombre in ("revisar", "comparar"):
        r = sub.add_parser(nombre)
        r.add_argument("--base", default=None)
        r.set_defaults(f=lambda a, n=nombre: _cmd_analisis(n, a))
    a = p.parse_args(argv)
    return a.f(a)


def _cmd_analisis(nombre: str, a) -> int:
    from . import schwab_revision
    out = getattr(schwab_revision, nombre)(Path(a.base) if a.base else None)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
