---
modulo: 17
titulo: "Fat Tails"
nivel: beginner
parte: "Part 5: Bets, Simulation and Bad Days"
url: "https://www.quantfinancetogo.com/course/part-5/module-17-fat-tails"
prioridad: A
para: [riesgo, motor]
requiere: [3, 7, 8]
archivos: [kurtosis_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 17 — Fat Tails

## Idea central
Los mercados tienen días con movimientos tan grandes que la curva normal los declara prácticamente
imposibles. Dos distribuciones pueden tener la misma volatilidad y colas muy distintas: la de colas
gruesas tiene más días tranquilos, menos días medianos y más días enormes. El riesgo no está repartido
en todos los días, sino concentrado en unos pocos días violentos. La curtosis y el índice de cola miden
cuán pesadas son las colas, pero ambas medidas son ruidosas y dependen de pocos datos extremos.

## Fórmulas

$$\kappa = \frac{E\left[(R-\mu)^4\right]}{\sigma^4}$$

- $\kappa$: curtosis (3 en la normal; el exceso de curtosis es $\kappa - 3$).
- $R$: retorno diario. $\mu$: su media. $\sigma$: su desviación estándar.

$$P(\lvert Z\rvert > k) = \operatorname{erfc}\!\left(\frac{k}{\sqrt 2}\right)$$

- Proporción de días más allá de $k$ desviaciones estándar bajo la normal.

$$P(\lvert X\rvert > k) = 1 - \frac{2}{\pi}\left(\arctan k + \frac{k}{1+k^{2}}\right) \approx \frac{4}{3\pi k^{3}}$$

- $X$: día en desviaciones estándar bajo una t de Student con 3 grados de libertad reescalada a desviación 1 (el modelo de colas gruesas del módulo).

$$P(\lvert X\rvert > x) \approx C\,x^{-\alpha}, \qquad E\lvert X\rvert^{p} < \infty \iff p < \alpha$$

- $\alpha$: índice de cola (la potencia con que cae la cola). $C$: constante. Con $\alpha \le 4$ la curtosis no tiene valor finito; con $\alpha \le 2$, tampoco la varianza. Una t con $\nu$ grados de libertad tiene $\alpha = \nu$.

$$\kappa_t = 3 + \frac{6}{\nu - 4} \quad (\nu > 4)$$

- $\nu$: grados de libertad de la t. Da 9 con $\nu = 5$, 6 con $\nu = 6$ y 4 con $\nu = 10$.

$$SE(\hat\kappa) \approx \sqrt{\frac{24}{n}} \quad \text{(solo para días normales)}$$

$$\hat\alpha_{Hill} = \frac{k}{\sum_{i=1}^{k}\ln\left(a_i / a_{k+1}\right)}, \qquad SE(\hat\alpha) \approx \frac{\hat\alpha}{\sqrt k}$$

- $a_1 \ge a_2 \ge \dots$: tamaños $\lvert R\rvert$ de los días, de mayor a menor. $k$: número de días más grandes que se usan.

$$\kappa_{mezcla} = \frac{3\left(w\,s_1^{4} + (1-w)\,s_2^{4}\right)}{\left(w\,s_1^{2} + (1-w)\,s_2^{2}\right)^{2}} \ge 3$$

- Mezcla de días normales tranquilos (oscilación $s_1$, probabilidad $w$) y agitados ($s_2$). Solo con cambiar el tamaño de la oscilación ya aparecen colas gruesas.

$$\kappa_n - 3 = \frac{\kappa - 3}{n}$$

- $\kappa_n$: curtosis de la suma de $n$ días independientes. Si las fases de calma y agitación duran semanas, los días no son independientes y la curtosis mensual no baja.

## Reglas prácticas
- Nunca juzgar las colas por la volatilidad sola.
- Frecuencias de referencia con 1 % de volatilidad diaria: más allá de 4σ, la normal espera 1.6 días en 100 años y el modelo de colas gruesas 155; más allá de 5σ, 0.01 contra 82.
- Una caída de más de 5σ es "una vez en 13 800 años" para la normal. Si aparece en los datos, el modelo normal es el equivocado, no la mala suerte.
- Al reportar curtosis, decir si es curtosis o exceso de curtosis, el periodo y el número de días. Un solo día extremo puede moverla muchísimo (de 119 a 285 en el ejemplo).
- Para el estimador de Hill, usar una fracción pequeña de los días más grandes (en el ejemplo, 252 de 25 200, el 1 %). Con demasiados días se mete en el centro de la distribución y se sesga.
- Los retornos mensuales reales conservan colas gruesas porque la volatilidad viene en rachas.
- Complementar cualquier modelo con las peores pérdidas históricas y escenarios de estrés: un modelo ajustado a días normales dice poco de los raros.

## Errores comunes
- **Juzgar las colas por la volatilidad.** Dos series con 1 % diario: una tiene 0 días sobre 5 % y la otra 74.
- **Confundir curtosis con exceso de curtosis.** Un "4" impreso puede significar 4 o 7.
- **Fiarse de una sola curtosis medida.** Con índice de cola de 4 o menos, ninguna muestra la fija.
- **Leer "colas gruesas" como más riesgo todos los días.** Hay más días tranquilos (82 % dentro de 1σ contra 68 %); el riesgo está en pocos días.
- **Usar la normal para eventos raros.**
- **Usar demasiados días en el estimador de Hill.**
- **Esperar retornos mensuales con forma normal.**
- **Llamar a un desplome "evento de 20 sigmas" como prueba de mala suerte.** El número depende de la volatilidad supuesta.

## Qué cambia en HQ
- `motor/` (simulación): los Monte Carlo del motor (módulo 16) no sortean de la normal. Usan bootstrap de los retornos reales o una t con pocos grados de libertad; si no, subestiman la peor caída.
- `motor/` (métricas): cada backtest reporta curtosis (indicando que no es exceso), el peor día en desviaciones estándar, el número de días más allá de 3σ y 5σ frente a lo que esperaría la normal, y el índice de cola de Hill con su error.
- `motor/` (veredicto): una estrategia cuyo resultado depende de pocos días extremos se marca. Prueba simple: recalcular el Sharpe quitando los 5 mejores días.

## Funciones del código del curso que se reutilizan
- `kurtosis_basic.py` — curtosis de una lista corta a mano. Test de referencia.
- `example.py:kurtosis` — curtosis muestral (no exceso). Se reutiliza; la misma función sirve al PSR del módulo 58.
- `example.py:hill` y `solution_3.py:hill` — estimador de Hill del índice de cola con los $k$ mayores. Se reutiliza con $k$ como parámetro.
- `example.py:t3_tail` — probabilidad de cola exacta del modelo t(3) reescalado. Referencia para tests.
- `solution_2.py:kurtosis_and_top` — curtosis y peso del día más grande en la suma de cuartas potencias. Se reutiliza para la prueba de "depende de pocos días".
- `solution_4.py:mix_kurtosis` y `solution_4.py:wild_swing` — curtosis de una mezcla de días tranquilos y agitados. Base de un generador de mercados simulados con rachas.
- `project_starter.py:tail_report` — reporte de colas de una serie (curtosis, días extremos, Hill). Punto de partida del bloque de colas del reporte de backtest.

## Preguntas abiertas
- ¿Qué distribución usan las simulaciones del motor: bootstrap por bloques (conserva rachas) o t ajustada? Comparar ambas contra los datos reales de SPY, QQQ e IWM.
- Índice de cola real de los ETF del universo en diario y en 5 minutos.
- Las fases de calma y agitación se modelan en el módulo 36 (GARCH) y el 43 (HMM).
- Cómo traducir el tamaño de hueco esperado en un tope de posición para fraccionadas con stop por software.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El stop y el tope por posición existen porque la volatilidad no cubre los días violentos. Los límites de pérdida diaria no pueden calcularse con la normal.
- Los huecos de apertura son la forma práctica de la cola gruesa. Un stop no garantiza el precio de salida; el tamaño de posición debe aguantar un hueco de varios σ.
- Vender prima es una apuesta contra las colas. El módulo justifica la regla del negocio de operar solo con riesgo definido.
