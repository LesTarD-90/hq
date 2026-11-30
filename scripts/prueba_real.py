"""Prueba real del paso 7 (F1-04, punto 4): 2 llamadas mínimas a cada modelo aprobado con el
mismo prefijo fijo (>1 024 tokens) para ver la caché en la segunda. Todo pasa por llm.pedir(),
así que respeta los topes y queda registrado en registro.db.

Uso (como hq, en /home/hq/HQ):  venv/bin/python scripts/prueba_real.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm import gasto, precios, router          # noqa: E402
from servicio import registro, secretos          # noqa: E402

LIMITE_TOTAL_USD = 0.05
MAX_SALIDA = 200
# Opciones para gastar lo mínimo en razonamiento (los tokens de razonamiento se cobran como salida).
EXTRA = {
    "gpt-6-luna": {"reasoning": {"effort": "none"}},
    "gpt-6.2-sol": {"reasoning": {"effort": "low"}},
    "gemini-4-hydrogen": {"thinking_config": {"thinking_level": "low"}},
    "gemini-3.1-flash-lite": {"thinking_config": {"thinking_level": "low"}},
}


def prefijo() -> str:
    """Texto fijo y determinista de unos 2 500 tokens (unos 10 000 caracteres)."""
    lineas = ["Eres un revisor de HQ, un taller de investigación de estrategias de bolsa. "
              "Las IAs proponen y Python decide con backtests. Nunca se mandan órdenes."]
    for i in range(1, 121):
        lineas.append(f"Regla {i:03d}: toda hipótesis {i} se registra con su fecha, sus datos, "
                      f"su número de intento y su resultado, aunque falle; no se borra nada.")
    return "\n".join(lineas)


def main() -> int:
    sec = secretos.leer()
    registro.configurar(secretos.valores_a_ocultar(sec))
    tabla = precios.leer()
    aprobados = [(prov, m) for prov, ms in tabla["modelos"].items()
                 for m, p in ms.items() if p.get("estado") == "aprobado"]
    fijo = prefijo()
    total = 0.0
    print(f"prefijo: {len(fijo)} caracteres")
    print(f"{'modelo':24} n  {'entrada':>7} {'c.lect':>7} {'c.escr':>7} {'salida':>6} {'costo $':>10}")
    for prov, modelo in aprobados:
        for n in (1, 2):
            if total >= LIMITE_TOTAL_USD:
                print("límite de la prueba alcanzado: se detiene")
                return 1
            try:
                r = router.pedir("prueba-real-F1", prov, modelo, "Responde solo: ok", prefijo_fijo=fijo,
                                 max_salida=MAX_SALIDA, extra=EXTRA.get(modelo), sec=sec)
            except Exception as e:
                print(f"{modelo:24} {n}  ERROR {type(e).__name__}: {str(e)[:120]}")
                continue
            u = r.uso
            total += r.costo_usd
            print(f"{modelo:24} {n}  {u.entrada:7d} {u.cache_lectura:7d} {u.cache_escritura:7d} "
                  f"{u.salida:6d} {r.costo_usd:10.6f}   «{r.texto.strip()[:20]}»")
    print(f"TOTAL: ${total:.6f}")
    conn = gasto.abrir()
    try:
        print(gasto.texto_gasto(conn, gasto.leer_presupuesto(), gasto.mes_ny()))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
