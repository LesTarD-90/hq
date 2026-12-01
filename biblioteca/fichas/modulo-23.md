---
modulo: 23
titulo: "Memory in Prices"
nivel: intermediate
parte: "Part 6: Evidence from Data"
url: "https://www.quantfinancetogo.com/course/part-6/module-23-memory-in-prices"
prioridad: B
para: [motor, estrategias]
requiere: [1, 6, 20, 21, 22]
archivos: [memory_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 23 — Memory in Prices

## Idea central
Algunas series recuerdan su pasado: lo de hoy dice algo sobre mañana. La autocorrelación mide esa
memoria como la correlación de la serie consigo misma unos días atrás. La estadística habitual supone
series estacionarias (mismas reglas todo el tiempo), y un precio no lo es, porque cada paso se suma a
todos los anteriores; por eso se modelan retornos. Los modelos AR, MA y ARMA describen la memoria, la
prueba de Ljung-Box dice si las autocorrelaciones medidas son más que ruido, y los criterios AIC y BIC
eligen entre modelos. En retornos diarios de acciones la memoria suele ser muy pequeña; la que sí
dura semanas es la de los retornos **al cuadrado** (la volatilidad).

## Fórmulas

$$\hat\rho_k = \frac{\sum_{t=k+1}^{n}(x_t - \bar x)(x_{t-k} - \bar x)}{\sum_{t=1}^{n}(x_t - \bar x)^{2}}, \qquad \text{banda de ruido: } \pm\frac{1.96}{\sqrt n}$$

- $\hat\rho_k$: autocorrelación muestral al rezago $k$. $n$: número de observaciones.

$$\mathrm{Var}(P_t) = t\,\sigma^{2}$$

- $P_t$: precio log tras $t$ días con retornos independientes de desviación $\sigma$. Su varianza crece sin límite: no es estacionario.

$$x_t = c + \phi\,x_{t-1} + \varepsilon_t, \qquad \mu = \frac{c}{1-\phi}, \quad \mathrm{Var}(x) = \frac{\sigma^{2}}{1-\phi^{2}}, \quad \rho_k = \phi^{k}, \quad t_{1/2} = \frac{\ln 0.5}{\ln\phi}$$

- AR(1). $\phi$: parte de ayer que queda hoy ($\lvert\phi\rvert < 1$; con $\phi = 1$ es un paseo aleatorio). $t_{1/2}$: vida media.

$$x_t = \mu + \varepsilon_t + \theta\,\varepsilon_{t-1}, \qquad \rho_1 = \frac{\theta}{1+\theta^{2}}, \quad \rho_k = 0 \ (k \ge 2)$$

- MA(1): solo los días vecinos están ligados.

$$x_t = c + \phi\,x_{t-1} + \varepsilon_t + \theta\,\varepsilon_{t-1}$$

- ARMA(1,1). Se ajusta reconstruyendo los residuos día a día y minimizando la suma de sus cuadrados.

$$Q = n\,(n+2)\sum_{k=1}^{m}\frac{\hat\rho_k^{2}}{n-k} \ \sim\ \chi^{2}_{m}$$

- Ljung-Box con $m$ rezagos. Sobre residuos de un ARMA($p$, $q$), los grados de libertad son $m - p - q$.

$$\hat x_{t+h} = \mu + \phi^{h}(x_t - \mu), \qquad \mathrm{Var}(\text{error}) = \sigma^{2}\,\frac{1-\phi^{2h}}{1-\phi^{2}}$$

- Pronóstico AR(1) a $h$ días y su error, que crece hacia la varianza de la serie.

$$AIC = -2\ln L + 2d, \qquad BIC = -2\ln L + d\,\ln n$$

- $L$: verosimilitud. $d$: número de parámetros ($p + q + 2$ en un ARMA). Gana el menor.

## Reglas prácticas
- Medir la memoria de los retornos, nunca la de los precios: un paseo aleatorio tiene autocorrelación 0.994 a un día sin nada predecible.
- Con muchos rezagos, alguno sale de la banda por azar (uno de cada veinte): probarlos juntos con Ljung-Box.
- Antes de modelar un nivel (un spread) como estacionario, pasarle una prueba de raíz unitaria con sus propios valores críticos (Dickey-Fuller, ficha 35). Con la línea de −1.96, el 31 % de los paseos aleatorios "pasa".
- Una autocorrelación medida a rezagos lejanos tiene mucho error con una sola serie.
- Un modelo con poca memoria se delata porque sus residuos fallan Ljung-Box.
- AIC tiende a elegir modelos de más; BIC acierta más el orden (284 de 300 contra 221 en el ejemplo). Diferencias de 1 punto no distinguen modelos.
- La banda de un pronóstico supone parámetros exactos; con 250 días de historia cubre menos de lo prometido (92 % en vez de 95 %).
- A horizontes largos el pronóstico no dice nada más que la media.
- Los precios de operaciones que saltan entre compra y venta producen autocorrelación negativa a un rezago: es microestructura, no una oportunidad.

## Errores comunes
- **Medir la autocorrelación de precios.**
- **Correlacionar dos niveles de precios.** Dos paseos sin relación muestran correlación mayor que 0.5 en el 42 % de los pares; sus retornos, en el 0 %.
- **Probar la reversión con la línea habitual de −1.96.**
- **Fiarse de cada rezago que sale de la banda.**
- **Añadir rezagos hasta que el ajuste se vea bien.** Sobre ruido puro el error dentro de la muestra baja con cada rezago y fuera de ella sube.
- **Tomar la banda del pronóstico como exacta con poca historia.**

## Qué cambia en HQ
- `motor/` (métricas): autocorrelación de los retornos de cada hipótesis en varios rezagos con su banda, y Ljung-Box conjunto. Ya se mide el rezago 1; se amplía.
- `motor/` (diagnóstico de datos): Ljung-Box sobre retornos y sobre retornos al cuadrado de cada símbolo, en diario y en 5 minutos. Lo primero dice si hay memoria aprovechable; lo segundo confirma las rachas de volatilidad (módulo 36).
- `motor/` (pruebas): una hipótesis que dice "este indicador predice el retorno de mañana" se formula como autocorrelación o regresión con rezago, con su prueba, antes de convertirla en regla de operar.
- `motor/` (plantillas): pronóstico AR(1) con banda como plantilla para series que pasan la prueba de estacionariedad; su error entra en la decisión de entrada.
- `motor/` (selección de modelo): BIC como criterio por defecto, y cada modelo probado cuenta como un intento.
- En 5 minutos, descontar el rebote entre compra y venta antes de leer una autocorrelación negativa como reversión.

## Funciones del código del curso que se reutilizan
- `memory_basic.py` — autocorrelación y vida media de un ejemplo corto. Test de referencia.
- `example.py:acf` — autocorrelación muestral por rezago. Se reescribe vectorizada; la del curso queda como test.
- `example.py:ljung_box`, `example.py:chi2_sf` — estadístico de Ljung-Box y cola de la chi cuadrado sin dependencias externas. Se reutilizan.
- `example.py:arma_sim` — simula un ARMA. Banco de pruebas.
- `example.py:residuals`, `example.py:fit_arma`, `example.py:nelder_mead` — residuos de un ARMA, su ajuste y un minimizador propio. Referencia; el motor puede usar el mismo enfoque para no añadir dependencias.
- `solution_2.py:ar1_theory` — media, varianza y autocorrelaciones teóricas de un AR(1). Test.
- `solution_4.py:band` — banda de pronóstico. Referencia.
- `solution_5.py:fit_ar`, `solution_5.py:criteria` — ajuste de AR($p$) y cálculo de AIC y BIC. Se reutiliza para la selección de orden.
- `project_starter.py:forecast` — pronóstico con banda sobre una serie. Punto de partida de la plantilla.

## Preguntas abiertas
- ¿Hay autocorrelación medible en los retornos de 5 minutos de SPY, QQQ e IWM después de descontar el rebote de compra y venta? Medirlo es diagnóstico de datos, no un intento de estrategia.
- Cuántos rezagos usar en Ljung-Box para diario y para intradía.
- El módulo 22 (máxima verosimilitud) sostiene el ajuste de estos modelos.
