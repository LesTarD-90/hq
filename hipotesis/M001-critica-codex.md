# M001 — Crítica de Codex (GPT-6.2-Sol), paso 8 del camino

Recibida el 2026-11-30 23:23. La pidió Lestard, en solo lectura, sin que Codex viera la de agy.
Llegó como capturas de pantalla; esto es el resumen que hizo Claude (claude.ai), hallazgo por hallazgo,
con los archivos que citó Codex. No cambia el veredicto de la H0002.

**Conclusión de Codex:** el "no pasa" de A y B se sostiene con los costos configurados. Las huellas de
la hipótesis y de la estrategia coinciden con el sello. En la lógica de señales no encontró ninguna
regla mal programada ni acceso a barras futuras. Recalculó métricas en memoria con las decisiones
guardadas, sin registrar otra corrida.

## Motor y veredicto
1. **El walk-forward omite el impacto de mercado**, en la elección, en la operación y en el borde de
   bloque. Reprodujo −1.28 y −5.02 %; con impacto da −1.35 y −5.31 %. (`motor/corrida.py:114,138`,
   `motor/backtest.py:118`, `motor/costos.py:25`)
2. **La volatilidad inicial del costo de impacto mira el futuro** (`r[1:21]` usada desde el índice 0).
   La prueba de truncamiento no lo ve porque solo compara decisiones. (`motor/corrida.py:113,147`)
3. **El veredicto no recibe el Sharpe del walk-forward.** `corrida.ejecutar` guarda los veredictos
   antes de calcular el walk-forward y nunca se lo pasa a `veredicto.evaluar`, aunque la configuración
   lo pide cuando hubo elección de parámetros. (`config/veredicto.yaml:9`, `motor/corrida.py:125,133`,
   `motor/veredicto.py:25`)

## Medidas y lectura del resultado
4. **El "0" frente a SPY es solo del escenario con los costos configurados** (0 de 2 000 remuestras).
   Con medio spread de 0.1 pb: 26 de 2 000 en A y 35 en B. Sin costos: 273 y 290 (14 %). Todos bajo
   el 40 %, pero decir "0" para el costo menor es incorrecto. Además, el "costo real de SPY" de la
   bitácora es una estimación de `motor.yaml`, no una medición. (`bitacora/BITACORA.md:24,69`)
5. **El costo de equilibrio y su umbral usan definiciones distintas.** Costo observado: 1.191 pb por
   unidad, contra 1 pb en el criterio. Sin redondear: A 0.28812 pb, B 0.30183 pb; con medio spread de
   0.1 pb la B sí superaría el umbral de 0.30000 pb con la fórmula actual, aunque con todos los costos
   su retorno anual seguiría en −0.015 %. (`motor/metricas.py:269`, `motor/corrida.py:126`)
6. **El 43 % de "acierto" del motor excluye las barras de retorno cero.** Sobre todas las barras es
   5.58 % (A) y 5.45 % (B). (`motor/metricas.py:85`, `bitacora/BITACORA.md:52`)
7. **"63.7 % del capital" y "11.5 % del tiempo" están en otras unidades:** suma de tasas, no dólares
   sobre el capital inicial; fracción de intervalos, no de tiempo de reloj. (`scripts/m001_medidas.py`)
8. **"La versión que HQ puede operar" dice de más.** La prueba incumple reglas de operación: la salida
   por EMA no es un stop en el bróker (regla 8) y hubo hasta 6 entradas en un día (regla 9). El
   resultado es de la hipótesis sellada tal como se probó. (`hipotesis/M001-fuente.md:63`)

## Cobertura de las pruebas
9. **El test de causalidad "exhaustivo" solo coteja la última decisión de cada prefijo.**
   (`tests/test_m001.py:258,264`)
10. **Los tests de apertura no cubren el cruce en la primera barra disponible cuando falta la de las
    9:30.** El código sí lo hace bien. (`tests/test_m001.py:129,196`)
11. **El script de medidas da por cerrada una operación si la serie termina con posición abierta**, y
    el motor no cobra esa salida. En la M001 las dos series terminan en cero. (`scripts/m001_medidas.py`,
    `motor/backtest.py:55`)
12. **La ficha de fuente infiere de más:** salir bajo la EMA puede cerrar con ganancia; $382 de
    ganancia media son compatibles con un solo contrato; y 174 operaciones no demuestran filtros
    omitidos sin los datos de la fuente. (`hipotesis/M001-fuente.md:25,32`)
