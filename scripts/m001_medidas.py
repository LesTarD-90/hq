"""M001-01 paso 7: medidas descriptivas con las decisiones que devolvió el sandbox (no es otra corrida).

Uso (como hq, en /home/hq/HQ): venv/bin/python scripts/m001_medidas.py 20261201032253-b24f4ae1
No registra nada: lee decisiones.npz del trabajo y recalcula el backtest con config/motor.yaml.
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/hq/HQ")
from motor import backtest, corrida, datos
from motor.costos import ModeloCostos

hecho = Path("/var/lib/hq-caja/hecho") / sys.argv[1]
z = np.load(hecho / "decisiones.npz", allow_pickle=False)
b = datos.cargar("SPY", "5Min")
cfg = corrida.leer_config()
modelo = ModeloCostos.desde_config(cfg["costos"])
sigma, vd = corrida._sigma_y_valor(b, float(cfg["costos"].get("sigma_inicial_diaria", 0.01)))
f = b.fecha
hhmm = np.array([s[11:16] for s in b.inicio])
ult = np.r_[f[1:] != f[:-1], True]
anios = len(np.unique(f)) / 252.0
out = {}
for clave, nombre in (("p0", "A (barras_sin_entrar=0)"), ("p1", "B (barras_sin_entrar=6)")):
    w = np.asarray(z[clave], float)
    res = backtest.correr(b.c, w, modelo, minimo=0.0, maximo=1.0, sigma=sigma, valor_dia=vd)
    entradas = np.flatnonzero(np.diff(np.r_[0.0, w]) > 0)
    salidas = np.flatnonzero(np.diff(np.r_[w, 0.0]) < 0)      # última barra con decisión 1
    # F3-07: si la última decisión de la serie es 1, esa operación sigue abierta al final de los datos:
    # no se cuenta como cerrada (el backtest cobra su liquidación, pero no es una salida de la regla).
    abierta_al_final = bool(len(w) and w[-1] == 1)
    if abierta_al_final:
        entradas, salidas = entradas[:-1], salidas[:-1]
    # Operación: decisiones 1 en k_e..k_s; índices de retorno k_e..k_s mantienen 1; el costo de salida cae
    # en la barra k_s+1 (índice de retorno k_s). neto[j] corresponde a la barra j+1.
    rets, dur = [], []
    for ke, ks in zip(entradas, salidas):
        tramo = res.neto[ke:min(ks + 2, len(res.neto))]   # incluye el costo de salida (índice ks+1)
        rets.append(float(np.prod(1 + tramo) - 1)); dur.append(int(ks - ke + 1))
    rets = np.array(rets)
    gan, per = rets[rets > 0], rets[rets <= 0]
    por_dia = {}
    for k in entradas:
        por_dia[f[k]] = por_dia.get(f[k], 0) + 1
    noche = [str(f[k]) + " " + hhmm[k] for k in np.flatnonzero(ult & (w == 1))]
    out[nombre] = {
        "operaciones": int(len(rets)),
        "entradas_por_anio": len(entradas) / anios,
        "pct_dias_con_mas_de_3_entradas": 100.0 * sum(1 for v in por_dia.values() if v > 3) / len(np.unique(f)),
        "max_entradas_en_un_dia": max(por_dia.values()) if por_dia else 0,
        "duracion_media_barras": float(np.mean(dur)) if dur else 0.0,
        "pct_tiempo_invertido": 100.0 * float(np.mean(res.posicion)),
        "acierto_pct": 100.0 * len(gan) / len(rets) if len(rets) else None,
        "factor_beneficio": float(gan.sum() / -per.sum()) if per.sum() < 0 else None,
        "ganancia_media_pct": 100.0 * float(gan.mean()) if len(gan) else None,
        "perdida_media_pct": 100.0 * float(per.mean()) if len(per) else None,
        "retorno_medio_por_operacion_pb": 1e4 * float(rets.mean()) if len(rets) else None,
        "bruto_medio_por_operacion_pb": 1e4 * float(np.mean([np.prod(1 + res.bruto[ke:min(ks + 1, len(res.bruto))]) - 1
                                                        for ke, ks in zip(entradas, salidas)])),
        "costo_total_pct_del_capital": 100.0 * float(res.costos.sum()),
        "posicion_abierta_de_noche": noche,
        "operacion_abierta_al_final": abierta_al_final,
    }
print(json.dumps(out, indent=1, ensure_ascii=False))
