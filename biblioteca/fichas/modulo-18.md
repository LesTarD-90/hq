---
modulo: 18
titulo: "Value at Risk"
nivel: beginner
parte: "Part 5: Bets, Simulation and Bad Days"
url: "https://www.quantfinancetogo.com/course/part-5/module-18-value-at-risk"
prioridad: A
para: [riesgo, motor, reportes]
requiere: [5, 6, 7, 16, 17]
archivos: [var_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 18 — Value at Risk

## Idea central
El valor en riesgo (VaR) da un solo número para "cuánto puede costar un día malo": una línea que la
pérdida debería superar solo en una fracción pequeña de los días (uno de cada cien al 99 %). No dice
cuánto se pierde cuando se cruza la línea; eso lo mide el déficit esperado (ES), que es la pérdida
media en esos días. Con colas gruesas, el VaR calculado con la curva normal promete menos cruces de los
que ocurren. Un backtest del VaR cuenta los cruces y comprueba si la promesa se cumplió.

## Fórmulas

$$P(L > VaR_c) = 1 - c, \qquad L = -R$$

- $L$: pérdida como fracción del valor (positiva si se pierde). $R$: retorno en el horizonte. $c$: nivel de confianza (0.99).

$$VaR_c^{hist} = L_{(j)} + g\left(L_{(j+1)} - L_{(j)}\right), \qquad j + g = c\,(n-1)$$

- $L_{(j)}$: pérdidas ordenadas de menor a mayor, contando desde 0. $n$: número de días. Es el cuantil por defecto de numpy.

$$VaR_c^{normal} = z_c\,\sigma - \mu, \qquad z_{0.95} = 1.645,\ z_{0.99} = 2.326,\ z_{0.999} = 3.090$$

- $\mu$, $\sigma$: media y desviación estándar del retorno en el horizonte.

$$ES_c = E\left[L \mid L > VaR_c\right], \qquad ES_c^{normal} = \sigma\,\frac{\varphi(z_c)}{1-c} - \mu$$

- $ES_c$: déficit esperado, la media del peor $(1-c)$ de los casos. $\varphi$: densidad normal estándar.
- En el modelo t(3) reescalado del módulo 17: $ES_c = \dfrac{\sigma}{\pi\,(1+q^{2})\,(1-c)}$, con $q$ el VaR exacto en desviaciones estándar (se halla por bisección).

$$SE(VaR^{MC}) \approx \frac{\sqrt{c\,(1-c)/M}}{f(VaR_c)}$$

- $M$: número de pérdidas simuladas. $f$: densidad de las pérdidas en la línea. Alternativa sin densidad: partir los sorteos en lotes y medir la dispersión de sus cuantiles.

$$VaR_c(h\ \text{días}) = \sqrt h \cdot VaR_c(1\ \text{día})$$

- Solo para días independientes y normales, con media 0.

$$LR = -2\ln\frac{(1-p)^{\,n-x}\,p^{\,x}}{(1-s)^{\,n-x}\,s^{\,x}}, \qquad s = \frac{x}{n}, \qquad \text{valor p} = \operatorname{erfc}\!\left(\sqrt{LR/2}\right)$$

- Prueba de Kupiec. $x$: cruces observados en $n$ días. $p = 1 - c$: proporción prometida.

$$ES(A + B) \le ES(A) + ES(B)$$

- El ES nunca castiga una mezcla (subaditividad). El VaR puede hacerlo.

## Reglas prácticas
- El VaR no es el peor caso: en el mercado simulado el VaR al 99 % es 2.7 % y el peor día pierde 21.5 %.
- Con colas gruesas, a niveles altos (desde ~98 %) el VaR normal queda corto: 2.27 % contra 2.69 % al 99 %, y 3.01 % contra 5.91 % al 99.9 %. Por debajo del 95 % ocurre al revés.
- Reportar siempre VaR y ES juntos. En la normal el ES al 99 % es 1.15 veces el VaR; en el modelo de colas gruesas, 1.54 veces.
- Un VaR histórico solo se puede probar con días nuevos: sobre sus propios días tiene exactamente el 1 % de cruces por construcción.
- Una ventana de 250 días para un VaR al 99 % descansa en las 2 o 3 mayores pérdidas y suele quedar baja (341 cruces donde tocaban 250 en el backtest del curso).
- Semáforo para 250 días al 99 %: 0 a 4 cruces verde, 5 a 9 amarillo, 10 o más rojo. Un VaR correcto cae en amarillo el 11 % de los años, así que un solo año prueba poco.
- La regla $\sqrt h$ puede exagerar (días independientes de cola gruesa) o quedarse corta (rachas de volatilidad). Comprobarla por simulación.
- Sumar los VaR de las partes no es una cota segura; con ES sí lo es.
- Cuidar signos y unidades: aquí la pérdida es positiva, y un VaR en % necesita el valor de la cartera para volverse dinero.
- Añadir pruebas de estrés con escenarios que no están en los datos.

## Errores comunes
- **Leer el VaR como el peor caso.**
- **Usar la normal con retornos de colas gruesas.** La línea normal al 99 % se cruza 1.5 veces más de lo prometido; al 99.9 %, casi 7 veces más.
- **Probar un VaR histórico con sus propios días.**
- **Fiarse de una ventana de 250 días para el 99 %.**
- **Escalar con $\sqrt{10}$ sin comprobar.**
- **Juzgar un VaR por un solo año.** Cinco cruces en 250 días dan un valor p de 0.16.
- **Sumar los VaR de las partes como cota superior.** Dos préstamos con VaR 0 cada uno tienen VaR 100 juntos.
- **Mezclar signos y unidades.**

## Qué cambia en HQ
- `motor/` (métricas): cada backtest reporta VaR y ES históricos de un día al 95 % y al 99 %, en porcentaje y en dólares del capital de la hipótesis, con su error por bootstrap (módulo 19). Nunca el VaR normal solo.
- `motor/`: comparar el VaR histórico con el normal como diagnóstico de colas; la diferencia a 99 % es una medida directa de cuánto engaña la normal en esa estrategia.
- `motor/`: prueba de Kupiec y conteo de cruces del VaR en walk-forward (VaR calculado con datos hasta ayer, probado con hoy).
- Reportes: "día malo típico" (VaR 95 %), "día muy malo" (ES 99 %) y "peor día visto", los tres juntos.

## Funciones del código del curso que se reutilizan
- `var_basic.py` — VaR normal de una cartera con los números del ejemplo. Test de referencia.
- `solution_1.py:var_hist` y `solution_1.py:es_hist` — VaR y ES históricos de una lista de pérdidas. Se reutilizan tal cual.
- `solution_4.py:var_es` — VaR y ES como media del peor $(1-c)$, la forma segura cuando las pérdidas toman pocos valores. Es la que debe usar el motor.
- `solution_2.py:mc_var` — VaR por Monte Carlo con error por lotes. Se reutiliza para las simulaciones.
- `example.py:kupiec` y `solution_3.py:kupiec` — prueba de Kupiec. Se reutiliza.
- `solution_3.py:zone` — semáforo verde, amarillo o rojo por número de cruces. Se reutiliza en reportes.
- `example.py:t3_var` y `example.py:t3_es` — VaR y ES exactos del modelo t(3). Referencia para tests del motor con datos simulados de cola gruesa.
- `project_starter.py:var_es` y `project_starter.py:kupiec_p` — versión compacta de ambas. Punto de partida del bloque de riesgo del reporte.

## Preguntas abiertas
- Horizonte del ES para el límite por división: ¿un día, una semana o la duración típica de una operación?
- Cuántos años de historia usar para el VaR histórico de los ETF (más años estabilizan el cuantil pero mezclan regímenes).
- VaR condicionado a la volatilidad reciente (histórico filtrado) para que el límite reaccione: depende del módulo 36.
- El módulo 56 (probar modelos de riesgo y estrés) amplía el backtest del VaR.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El límite de pérdida diaria por división se expresa como ES, no como VaR, porque el ES sí se puede repartir entre posiciones sin subestimar el total. La regla del negocio de caída máxima del 10 % por división se contrasta con el ES a varios días obtenido por simulación, no con $\sqrt h$.
- El VaR mide días normales-malos; el daño de un hueco extremo lo acotan el tope por posición y el efectivo mínimo, no el VaR.
