---
modulo: 20
titulo: "Luck or Skill"
nivel: intermediate
parte: "Part 6: Evidence from Data"
url: "https://www.quantfinancetogo.com/course/part-6/module-20-luck-or-skill"
prioridad: A
para: [motor, estrategias]
requiere: [3, 7, 9, 19]
archivos: [t_stat_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 20 — Luck or Skill

## Idea central
Una estrategia que ganó dinero puede tener ventaja real o simple suerte. Una prueba estadística dice
con qué frecuencia la suerte sola produciría un resultado así, partiendo de la hipótesis aburrida de
que el retorno medio verdadero es cero. El estadístico t cuenta a cuántos errores estándar de cero
quedó la media, y el valor p es la proporción de corridas sin ventaja que llegarían al menos tan
lejos. Dos lecciones duras: con pocos años, una ventaja real muchas veces no pasa la prueba; y al
probar muchas estrategias, unas cuantas pasan por azar, así que hay que corregir por el número de
pruebas.

## Fórmulas

$$t = \frac{\bar r}{s/\sqrt{n}}$$

- $\bar r$: retorno medio diario. $s$: desviación estándar de los días (con $n-1$). $n$: número de días.
- Sin ventaja y con días independientes, $t$ se comporta como un sorteo de la normal estándar.

$$p = P(\lvert Z\rvert \ge \lvert t\rvert) = 2\,\bigl(1 - \Phi(\lvert t\rvert)\bigr) = \operatorname{erfc}\!\left(\frac{\lvert t\rvert}{\sqrt 2}\right)$$

- $p$: valor p de dos lados. $Z$: sorteo normal estándar. $\Phi$: función de distribución normal.

$$P(p \le \alpha \mid \mu = 0) = \alpha$$

- $\alpha$: nivel de la prueba (5 % equivale a $\lvert t\rvert \ge 1.96$). $\mu$: media verdadera. Es la tasa de falsas alarmas.

$$t = SR \cdot \sqrt{\text{años}}$$

- $SR$: Sharpe anual medido (sin tasa libre de riesgo). La fórmula más útil del módulo.

$$\text{potencia} \approx \Phi\!\left(SR\sqrt{\text{años}} - 1.96\right) + \Phi\!\left(-SR\sqrt{\text{años}} - 1.96\right), \qquad \text{años}_{80\,\%} = \left(\frac{1.96 + 0.8416}{SR}\right)^{2}$$

- Potencia: probabilidad de que una ventaja real pase la prueba. $SR$ aquí es el Sharpe **verdadero**.

$$P(\text{al menos una falsa alarma}) = 1 - (1-\alpha)^{m}, \qquad E[\text{falsas alarmas}] = m\,\alpha$$

- $m$: número de pruebas independientes sin ventaja.

$$\text{Bonferroni: } p_j \le \frac{\alpha}{m} \qquad\qquad \text{Holm: } p_{(i)} \le \frac{\alpha}{m - i + 1}\ \text{ en orden, hasta el primer fallo}$$

- $p_{(i)}$: el $i$-ésimo valor p más pequeño. Ambas mantienen en $\alpha$ la probabilidad de alguna falsa alarma.

$$k = \max\left\{ i : p_{(i)} \le \frac{i\,q}{m} \right\}, \qquad FDR \le \frac{q\,m_0}{m}$$

- Benjamini-Hochberg: se rechazan los $k$ valores p más pequeños.
- $q$: proporción de descubrimientos falsos que se tolera. $m_0$: número de estrategias sin ventaja. $FDR$: proporción esperada de pases por suerte entre todos los pases.

## Reglas prácticas
- Regla de bolsillo: $t = SR \times \sqrt{\text{años}}$. Un Sharpe medido de 1 necesita 4 años para llegar a $t = 2$; uno de 0.5 necesita 16.
- Años para detectar una ventaja real con 80 % de probabilidad: 31 años con Sharpe 0.5; 7.8 con Sharpe 1; 2 con Sharpe 2.
- Con cinco años, un Sharpe verdadero de 1 falla la prueba en cerca del 39 % de las corridas. No pasar no demuestra que no haya ventaja.
- El valor p no es la probabilidad de que la estrategia no tenga ventaja, ni mide el tamaño de la ventaja: mezcla tamaño con cantidad de datos.
- Al probar $m$ ideas al 5 %, esperar $0.05\,m$ pases por suerte. Con 200 ideas, alguna pasa casi con certeza.
- Elegir la corrección según el objetivo: Bonferroni u Holm cuando un solo pase falso es inaceptable (pasar a dinero real); Benjamini-Hochberg cuando se filtra una lista para seguir investigando.
- En el ejemplo del curso (180 sin ventaja y 20 con Sharpe 1.5), Bonferroni encuentra el 38 % de las reales sin dejar pasar casi ninguna falsa; Benjamini-Hochberg encuentra el 67 % con 4.6 % de pases falsos.
- Con muchos factores ya probados en la literatura, la vara razonable para una idea nueva es $t \approx 3$, no 2.
- Guardar un periodo final que se mira una sola vez, y reportar cuántas variantes se probaron.

## Errores comunes
- **Leer el valor p como la probabilidad de que no haya ventaja.** Se calcula suponiendo que no la hay.
- **Leer un valor p grande como prueba de que no hay ventaja.** Suele ser falta de datos.
- **Leer un valor p pequeño como una ventaja grande.** Una ventaja diminuta medida mucho tiempo también da p pequeño.
- **Reportar solo la mejor de muchas pruebas.** Entre 200 sin ventaja la mejor llegó a $\lvert t\rvert = 3.03$; entre 10 000, a 4.08.
- **Probar muchas ideas al 5 % cada una** sin corregir.
- **Usar Bonferroni cuando lo que importa es no perder ventajas reales** (o al revés).
- **Tratar días dependientes como independientes.** El error estándar queda chico y $t$ inflado; hay que usar el bootstrap por bloques del módulo 19.
- **Cambiar la prueba después de ver los datos** (el lado, el periodo o la regla): los valores p quedan demasiado pequeños.

## Qué cambia en HQ
- `motor/` (métricas): todo backtest reporta $t$, valor p, años de datos y la potencia para el Sharpe que la hipótesis dice tener. Si la potencia es baja, el veredicto correcto es "más datos", no "no pasa".
- `motor/` (veredicto): con ~11 años de datos diarios, $t = 2$ exige un Sharpe medido de 0.6 y $t = 3$ uno de 0.9. Esto fija expectativas realistas para las reglas del veredicto.
- `registro.db` + `motor/`: al cerrar un lote nocturno, aplicar Benjamini-Hochberg sobre todas las hipótesis del lote para decidir cuáles siguen investigándose, y Holm para las que se propongan a paper. El $m$ sale del registro.
- `consejo/`: las hipótesis declaran por adelantado el lado (largo o corto), el periodo y la regla. La ficha de hipótesis se sella antes del backtest para que no se pueda cambiar la prueba después.
- `motor/`: si los retornos de la estrategia tienen autocorrelación, el error estándar se calcula con bootstrap por bloques (módulo 19) y no con $s/\sqrt{n}$.
- Reportes al usuario: nunca mostrar un valor p sin el número de pruebas del lote al lado.

## Funciones del código del curso que se reutilizan
- `t_stat_basic.py` — el cálculo de $t$ con los números del ejemplo. Test de referencia (debe dar 1.50).
- `example.py:t_stat` y `example.py:p_value` — estadístico t y valor p de dos lados con `erfc`. Se reutilizan tal cual.
- `example.py:holm` y `example.py:bh` — correcciones de Holm y Benjamini-Hochberg sobre un vector de valores p. Se reutilizan; añadir tests con casos de borde (empates, ningún rechazo).
- `solution_3.py:bonferroni`, `solution_3.py:holm` y `solution_3.py:benjamini_hochberg` — las tres correcciones en versión didáctica. Sirven como test cruzado de las de `example.py`.
- `example.py:fast_t` — simula estadísticos t de muchas estrategias con media dada. Para calibrar el veredicto con simulación.
- `solution_4.py:rejections` — cuenta rechazos reales y por suerte bajo cada regla. Base de un banco de pruebas del veredicto.
- `project_starter.py:t_stats` y `project_starter.py:sharpe` — t y Sharpe por columnas para muchas estrategias a la vez. Útil para lotes.

## Preguntas abiertas
- ¿Qué valor de $q$ usar en el filtro del lote nocturno (5 %, 10 %)? Depende de cuánto cueste investigar un falso positivo.
- Las hipótesis de un mismo lote no son independientes (mismos datos, ideas parecidas). Benjamini-Hochberg supone independencia; el módulo 58 da la variante BHY que vale con cualquier dependencia.
- Prueba de un lado o de dos: para una estrategia que solo se operaría si gana, el módulo 58 usa un lado. Fijar la convención del motor.
- Cómo combinar esta corrección por lote con el Sharpe deflactado, que corrige por el total histórico de intentos.
