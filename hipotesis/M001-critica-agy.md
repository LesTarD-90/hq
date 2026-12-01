# M001 — Crítica de Antigravity (agy), paso 8 del camino

Recibida el 2026-11-30 23:12. La pidió Lestard, en solo lectura. Texto tal como lo entregó agy.
No cambia el veredicto de la H0002. La valoración de Claude está en `bitacora/PARA_CODE.md`.

---

Revisión en solo lectura de los archivos 1 a 5 del paso 8 de M001.

  Resumen previo: la estrategia estrategias/m001_vwap_ema9.py implementa fielmente las reglas 1–7 y
  precisiones 1–5 de hipotesis/M001-hipotesis.md sobre el tramo de trabajo sin mirar el futuro, y
  ninguno de los hallazgos revierte el veredicto "no pasa" para M001. Sin embargo, hay errores
  concretos en la configuración del walk-forward, en el motor (costos, lookahead en _sigma_y_valor,
  conteo de intentos en lotes y cálculo de métricas), en los tests y en la lectura del informe.
  ──────
  1. Walk-forward mal configurado y sin impacto de mercado

  1. Ventanas de 5 minutos a la mitad de lo declarado (1 año / 3 meses en vez de 2 años / 6 meses)
      • config/motor.yaml:17-18 y bitacora/BITACORA.md:50
      • En motor.yaml línea 17, 1Day usa eleccion: 504 (2 años) y operacion: 126 (6 meses). En la
      línea 18, 5Min pone eleccion: 19656, operacion: 4914 con el comentario # lo mismo en barras de 5
      min (78 por día). Pero 19 656/78 = 252 días (1 año, no 2; 2 años serían 39 312) y 4 914/78 = 63
      días (3 meses, no 6; 6 meses serían 9 828).
      • La bitácora repite el error en la línea 50 ("elige en 2 años, opera en los 6 meses siguientes;
      32 bloques"): 32 bloques de 6 meses requerirían 16 años fuera de muestra en una serie de 8.9
      años. Los 32 bloques y 154 629 barras salen precisamente de elegir en 1 año y operar cada 3
      meses.
  2. El walk-forward omite los costos de impacto de mercado
      • motor/corrida.py:138-140 y motor/backtest.py:116-118
      • En motor/corrida.py:114-115, el backtest de cada variante pasa sigma=sigma,
      valor_dia=valor_dia, pero la llamada a backtest.walk_forward en las líneas 138–140 omite ambos
      argumentos (quedan en sigma=0.0, valor_dia=inf). Además, incluso si se pasaran por **kw,
      motor/backtest.py:118 recalcula el cambio de posición en el borde de cada bloque con modelo.
      por_unidad(real) sin sigma ni valor_dia.
      • Resultado: el walk-forward se evaluó con costos menores que A y B (y sobre un tramo más corto,
      saltando el primer año), lo que ayuda a explicar que en bitacora/BITACORA.md:26 y L50 reporte
      Sharpe −1.28 y −5.0 %/año, mejor que ambas variantes individuales (−1.36 / −5.36 % y −1.33 / −5.
      10 %).

  ──────
  2. Algo que mira el futuro (en el motor de costos)

  3. _sigma_y_valor inicializa la varianza EWMA usando retornos futuros
      • motor/corrida.py:148-155
      • La línea 152 hace var = np.var(r[1:21]) if len(r) > 21 else 1e-4 y usa esa var desde i = 0,
      mirando hasta 20 barras hacia el futuro pese al docstring (EWMA, solo pasado). No afecta a las
      decisiones de la estrategia (ni salta en la prueba de truncamiento), pero introduce fuga de
      futuro en el costo de impacto de las primeras barras.
      • En la misma función (L155-L162), para barras de 5 min se aplica el decaimiento diario 0.94 / 
      0.06 barra a barra (vida media ~55 min en vez de ~11 días) incluyendo saltos overnight que luego
      se escalan por √78, y se aproxima valor_dia como media móvil de 20 barras (100 min) de c * v *
      78, sensible al perfil intradía de volumen.

  ──────
  3. Reglas del motor, veredicto y estrategia con errores o defectos latentes

  4. El veredicto evalúa costo_equilibrio contra un costo por unidad incompleto
      • motor/corrida.py:128, motor/veredicto.py:41-42, L57-L58 y bitacora/BITACORA.md:47
      • corrida.py línea 128 pasa costo_unidad=modelo.medio_spread + modelo.comision (1.00 pb),
      ignorando cargos_venta (0.278 pb sobre ventas = 0.139 pb/unidad en operaciones completas,
      config/motor.yaml:13) y el impacto de mercado (~0.05 pb/unidad), que sí se cobran en backtest.
      correr (motor/costos.py:32-35).
      • El costo real estimado del motor en M001 fue ~1.19 pb por unidad operada (2.38 pb por
      operación de 2 unidades, como figura en bitacora/BITACORA.md:24 y L71), no 1 pb como dice la
      tabla de la línea 47. Con una estrategia cuyo equilibrio cayera entre 1.00 y 1.19 pb, perdería
      dinero neto pero veredicto.py línea 57 no dispararía "pierde con los costos estimados".
  5. En corridas de varias variantes en lote, N y sd_sharpes del DSR dependen del orden de la lista
      • motor/corrida.py:90-91 y L111-L131
      • Todas las variantes del lote se insertan primero como en_curso, pero registro.intentos y
      registro.sharpes_por_periodo solo cuentan corridas cerradas (ok/rechazada), y cada corrida se
      cierra al final de su iteración (línea 129).
      • Por eso la variante A (i=0, corrida 2) se evaluó con n_intentos = 1 y sd_sharpes = None (en
      motor/veredicto.py:28-30, vara = 0 y Y_min = 0: DSR degenera en PSR contra 0), mientras que la
      variante B (i=1, corrida 3) se evaluó con n_intentos = 2 y sd_sharpes = std([SR_A, SR_B]).
      Invertir [A, B] cambiaría N y vara_dsr de cada variante; en un lote simultáneo de K variantes,
      todas deberían evaluarse con la N total del lote.
  6. Decisión en la última barra w[-1] descartada sin costo de cierre
      • motor/backtest.py:56-58 y scripts/m001_medidas.py:33
      • mantenida = w[:-1] ignora por completo w[-1]. Si una posición estaba abierta en la penúltima
      barra (w[-2] = 1) y se cierra al final de la última barra (w[-1] = 0, por ejemplo por regla 4 el
      2024-11-27 15:55), cambio no registra la venta y no cobra el costo de salida. En m001_medidas.py
      línea 33, min(ks + 2, len(res.neto)) hereda la omisión silenciosamente.
  7. Lista fija MEDIAS_JORNADAS incompleta si se corriera en el tramo reservado
      • estrategias/m001_vwap_ema9.py:14-19
      • Solo incluye los 16 cierres anticipados hasta el 2024-11-27 (tramo de trabajo). Aunque
      coincide con hipotesis/M001-hipotesis.md:87-95 para trabajo, es un defecto latente: si la
      estrategia hubiera pasado al tramo reservado (desde 2024-11-28), la regla 4 habría fallado en
      todas las medias jornadas posteriores (2024-11-29, 2024-12-24, 2025-07-03, etc.).

  ──────
  4. Medidas mal calculadas o sesgadas

  8. El acierto del informe del motor ignora posicion, incluye barras planas de costo de salida y está
  mal descrito en la bitácora
      • motor/metricas.py:76, L85, motor/corrida.py:172 y bitacora/BITACORA.md:52
      • metricas.resumen declara el parámetro posicion=None pero nunca lo usa (y corrida.py no lo
      pasa); en su lugar calcula mean(x[x != 0] > 0).
      • Como el costo de salida cae en la barra ks + 1 con posicion == 0 y bruto == 0, ahí neto = -
      costo_salida < 0, por lo que x != 0 incluye las ~2 674 barras planas de salida como barras
      perdedoras (~13 % extra en el denominador) y excluye barras invertidas con retorno cero.
      • bitacora/BITACORA.md:52 lo describe erróneamente como "el porcentaje de barras con retorno
      positivo (43 %)" (sobre todas las barras sería ~5 %; tampoco es el de barras invertidas).
  9. costo_total_pct_del_capital suma tasas sobre capital variable y no es "% del capital pagado"
      • scripts/m001_medidas.py:55 y bitacora/BITACORA.md:64
      • 100.0 * float(res.costos.sum()) suma aritméticamente las tasas de costo de cada barra (63.7
      puntos porcentuales acumulados = 2 674 × 2.382 pb). Pero el backtest es compuesto y el capital
      cae hasta 0.613 (−38.7 %); el total efectivamente pagado en dólares como % del capital inicial
      es ∑ capitalₜ · costoₜ < 63.7 % (y la erosión compuesta entre riqueza final bruta 1.158 y neta
      0.613 es 54.5 % del capital inicial, o 47.1 % relativo, coherente con 1 - e^{-0.637}).
      Etiquetarlo como "63.7 % del capital" / "suma de lo pagado" mezcla un cálculo sin reinversión
      con el resto de la tabla compuesta.
      • Menor en el mismo script: el comentario de scripts/m001_medidas.py:29-30 dice que el costo de
      salida cae en el "índice de retorno k_s", contradiciendo la línea 33 (ks + 1, que sí es el
      índice correcto usado por el código).
  10. Bootstrap de bloques menor a una sesión en datos de 5 min y error estándar de alfa sin
  corrección
      • motor/metricas.py:63, L300 y L310
      • round(n ** (1/3)) con n = 174 285 produce bloques de 56 barras (~4.7 horas, menos de un día de
      78 barras), rompiendo la estructura intradía y los regímenes de volatilidad multidiaria en todos
      los IC 95 % (sharpe, anual_compuesto, frente_a_referencia, caida_y_exposicion).
      • En la línea 310, se_alfa = np.std(resid - alfa, ddof=2) / math.sqrt(n) omite el término de
      apalancamiento OLS √(1 + x̄²/sₓ²) (numéricamente pequeño en 5 min) y asume residuos i.i.d. (sin
      corrección HAC), pese a que el 88.5 % de la serie es cero y el resto tiene agrupamiento de
      volatilidad; el t del alfa (−4.77 y −4.65 en bitacora/BITACORA.md:46) depende de ese supuesto.

  ──────
  5. Tests que no prueban lo que dicen o dejan reglas sin cubrir

  11. test_d pasa con una estrategia que siempre devuelve ceros
      • tests/test_m001.py:117-126
      • test_d_la_ultima_barra_de_cada_sesion_es_cero comprueba w[ult] == 0 en mercados aleatorios
      pero nunca verifica que hubiera posición abierta antes de ult (ni que w haya valido 1 alguna
      vez). El cierre forzado sí queda cubierto determinísticamente por test_j, pero test_d por sí
      solo no demuestra que la regla 4 haya actuado.
  12. Reglas de la hipótesis sin cobertura específica y un test que no cumple su propia premisa
      • tests/test_m001.py:80-82: test_a_sin_cruce_no_hay_entrada no comprueba su precondición (a
      diferencia de lo prometido en el docstring L3-L4) y plano(D3, 99.0) ni siquiera genera un cruce
      bajista intradía (en la barra 0 de D3, EMA = 99.8 > VWAP = 99.0 y decae asintóticamente desde
      arriba).
      • Faltan pruebas explícitas en tests/test_m001.py para:
	  • Regla 2 (not ultima): un cruce alcista nuevo exactamente en la última barra (15:55 o
	  12:55) estando fuera (pos == 0).
	  • Regla 5 (reentrada): que tras salir por regla 3, un segundo cruce alcista vuelva a abrir
	  posición.
          • Regla 6 (cruce bajista estando fuera): que un cruce bajista real con pos == 0 no abra
	  cortos (solo se ejerce incidentalmente un cruce bajista estando largo en la barra 12 de
	  test_m).
      • Menor en tests/test_m001.py:283-286: test_solo_numpy_y_biblioteca_estandar usa un regex
      ^\s*(?:import|from)\s+(\w+) que solo captura el primer módulo en un import numpy, os, y exige <=
      {"numpy"} (no permite biblioteca estándar pese al nombre del test).

  ──────
  6. Conclusiones en la lectura del resultado que los números no sostienen

  13. Usa P(mejor) = 0 (calculado con los costos del motor) para concluir sobre el escenario con costo
  real de SPY / sin costos
      • bitacora/BITACORA.md:24 y L69
      • La línea 24 afirma: "Con el costo real de SPY, que es más bajo que el que usa el motor,
      seguiría sin ganarle a tener el fondo: la probabilidad de ser mejor fue 0."
      • Ese P(mejor) = 0.00 proviene de frente_a_referencia aplicado a res.neto con los costos de
      motor.yaml (Sharpe neto −1.36 vs 0.88, z ≈ -5.6). Nunca se calculó P(mejor) ni para la serie
      bruta (Sharpe +0.44 vs 0.88, donde con 8.9 años el error estándar de la diferencia de Sharpe es
      ≈ 0.48 y P(mejor) estaría en torno a ~15–20 %, no 0 %) ni con el spread real de SPY.
      • En la línea 69 ocurre lo mismo al afirmar sin calcularlo que "sin costos el Sharpe (0.44)
      queda muy por debajo del de tener SPY (0.88), así que el criterio de comparación con el fondo
      tampoco cambiaría": con Sharpe bruto 0.44 es razonable que no alcance >= 0.75 ("pasa"), pero no
      está demostrado por los números publicados que dé 0 ni qué valor exacto tendría frente al umbral
      < 0.40 de "no pasa".
  14. Aritmética incompleta e inconsistente en el argumento de "3× el costo real"
      • bitacora/BITACORA.md:69
      • Dice: "el real de SPY es de 0.1 a 0.3 pb... el criterio de 'aguanta 3 veces el costo' pediría
      un equilibrio de al menos 0.3 a 0.9 pb, y aquí es de 0.29 a 0.30."
      • Dos problemas: primero, bajo esa misma cuenta, el límite inferior es 0.30 pb y la variante B
      obtuvo exactamente 0.30 pb, por lo que esa cifra por sí sola no descarta a B en el extremo de 0.
      1 pb; segundo, esa cuenta vuelve a omitir cargos_venta (0.139 pb/unidad) e impacto (~0.05
      pb/unidad) presentes en motor.yaml, con los cuales el costo por unidad sería ~0.29–0.49 pb (y 3×
      sería ~0.87–1.47 pb, que sí deja claramente fuera a ambas variantes).
