---
modulo: 35
titulo: "Mean Reversion and Pairs"
nivel: advanced
parte: "Part 8: Models and Signals"
url: "https://www.quantfinancetogo.com/course/part-8/module-35-mean-reversion-and-pairs"
prioridad: A
para: [estrategias, motor]
requiere: [20, 21, 23, 24, 29, 30]
archivos: [half_life_ou_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 35 — Mean Reversion and Pairs

## Idea central
La reversión a la media describe una serie (típicamente la diferencia entre los precios log de dos
activos parecidos) que es atraída de vuelta hacia un nivel estable. El modelo más simple dice que
cada día se cierra una fracción fija de la brecha y encima llega un empujón al azar; visto una vez al
día es un AR(1), así que se ajusta con una regresión. El problema es que un paseo aleatorio sin
ninguna atracción puede parecer una serie así durante meses. Por eso hay pruebas específicas
(Dickey-Fuller, Engle-Granger) con sus propios valores críticos, y por eso un año de datos rara vez
demuestra una atracción lenta. Cuando el vínculo se rompe, la regla sigue esperando un regreso que no
llega.

## Fórmulas

$$dX_t = \kappa\,(\mu - X_t)\,dt + \sigma\,dW_t$$

- Proceso de Ornstein-Uhlenbeck. $X_t$: la serie (el spread). $\mu$: su media. $\kappa$: velocidad de la atracción por día. $\sigma$: tamaño de los empujones. $dW_t$: paso de un movimiento browniano.

$$E[X_t] = \mu + (x_0 - \mu)\,e^{-\kappa t}, \qquad \mathrm{Var}(X_t) = \frac{\sigma^{2}}{2\kappa}\left(1 - e^{-2\kappa t}\right), \qquad t_{1/2} = \frac{\ln 2}{\kappa}$$

- $x_0$: valor inicial. $t_{1/2}$: vida media, el tiempo en que se cierra la mitad de la brecha esperada. La desviación estándar de largo plazo es $\sqrt{\sigma^2/(2\kappa)}$.

$$X_{t+h} = \mu + \phi\,(X_t - \mu) + \varepsilon, \qquad \phi = e^{-\kappa h}, \qquad \mathrm{Var}(\varepsilon) = \frac{\sigma^{2}}{2\kappa}\left(1 - \phi^{2}\right)$$

- Paso exacto cada $h$ días: es un AR(1) con pendiente $\phi$. El paso de Euler usa $\phi \approx 1 - \kappa h$, válido solo si $\kappa h$ es pequeño.

$$\hat\kappa = -\ln\hat\phi, \qquad \hat\mu = \frac{\hat c}{1 - \hat\phi}, \qquad E[\hat\phi] \approx \phi - \frac{1 + 3\phi}{n}$$

- Ajuste por regresión de $X_{t+1}$ sobre $X_t$ con constante $\hat c$. El último término es el sesgo de Kendall: en muestras cortas la pendiente sale baja y la vida media ajustada, demasiado corta.

$$\Delta x_t = a + \gamma\,x_{t-1} + \sum_{j=1}^{p}\delta_j\,\Delta x_{t-j} + e_t, \qquad H_0: \gamma = 0$$

- Prueba de Dickey-Fuller (aumentada). $\gamma = \phi - 1$: cero en un paseo aleatorio, negativa si hay atracción. Su estadístico t **no** sigue la normal: los valores críticos salen de paseos aleatorios simulados (5 % ≈ −2.86 con 250 días).

$$a_t = \alpha + \beta\,b_t + u_t$$

- Engle-Granger. $a_t$, $b_t$: precios log de los dos activos. $\beta$: razón de cobertura. $u_t$: el spread, al que se le aplica Dickey-Fuller con valores críticos más exigentes (5 % ≈ −3.36 con 504 días).

$$z_t = \frac{u_t - \bar u}{s_u}, \qquad R_t = \frac{pos_{t-1}\,(u_t - u_{t-1})}{1 + \lvert\beta\rvert} - f\,\lvert pos_t - pos_{t-1}\rvert$$

- $z_t$: spread en desviaciones estándar ($\bar u$, $s_u$ del tramo de ajuste). $pos$: +1 largo del spread, −1 corto. $f$: comisión por unidad operada.

## Reglas prácticas
- Un día de ruido es mayor que un día de atracción: la reversión se ve en semanas, no en días sueltos.
- Para probar atracción, usar los valores críticos de Dickey-Fuller (o de Engle-Granger si el spread sale de una regresión), nunca los de la normal. Con −1.645 se "encuentra" atracción en el 46 % de los paseos aleatorios.
- El estadístico t de la razón de cobertura no prueba nada: dos paseos independientes dan $\lvert t\rvert > 1.96$ el 89 % de las veces (regresión espuria).
- Potencia de la prueba con un año de datos: detecta una vida media de 10 días en el 71 % de los casos, de 15 días en el 37.5 %, de 30 días en el 14 %. Con dos años, la de 15 días sube al 93.5 %.
- La vida media ajustada con poca historia sale corta (mediana de 11.5 días para una verdadera de 15 con 250 días). Corregir con el sesgo de Kendall.
- Simular con pasos exactos (AR(1)), no con pasos de Euler largos.
- Entrar más tarde (z más alto) gana más por operación y opera menos; en el ejemplo, el mejor Sharpe está en entradas a ±1 a ±1.5, pero son números de un spread que nunca se rompe: el mejor caso posible.
- Ajustar la razón de cobertura, la media y la desviación en un tramo y operar en el siguiente (módulo 24). Aun así, dos años de operación son una muestra chica: Sharpe 1.44 en dos años da $t \approx 2$.
- Las razones de cobertura derivan: se reajustan en ventanas móviles o con el filtro de Kalman (módulo 44).
- Los stops de nivel y de tiempo limitan el daño cuando el vínculo se rompe, pero no aportan ventaja.
- Una posición corta exige pedir prestada la acción, con costo propio y riesgo de que la reclamen.

## Errores comunes
- **Probar la atracción con las líneas de la normal.**
- **Leer un t grande de la razón de cobertura como prueba de vínculo.**
- **Usar los valores críticos de Dickey-Fuller simple sobre el spread de un par ajustado.**
- **Fiarse de una vida media ajustada con un año.**
- **Simular con pasos de Euler largos.** Con pasos de 20 días, $\phi$ sale 0.08 en vez de 0.40.
- **Elegir pares con una prueba y reportar esos mismos años.** En el ejercicio 4, pares sin vínculo que pasaron la prueba rindieron +15.8 % anual en los años de la prueba y −6 % en los dos siguientes.
- **Seguir esperando al spread cuando el vínculo se rompió.** Sin atracción, el percentil 5 de dos años de la regla es −16 %.
- **Usar una prueba móvil como alarma de ruptura.** La prueba encuentra la atracción real solo en una fracción de las ventanas, casi igual que después de la ruptura.

## Qué cambia en HQ
- `motor/` (pruebas): añadir Dickey-Fuller y Engle-Granger con valores críticos generados por simulación propia (semilla fija, guardados con el resultado) para el largo exacto de la muestra. Una hipótesis de reversión que no pase esta prueba fuera de muestra no llega al veredicto.
- `motor/`: toda hipótesis de reversión reporta vida media con corrección de sesgo, su intervalo por simulación, y la potencia de la prueba para esa vida media y ese largo de datos. Potencia baja → "más datos".
- `motor/`: la selección de candidatos (pares, o series que "revierten") cuenta como búsqueda: cada candidato probado es un intento en `registro.db` (módulos 20 y 58). Elegir con una prueba y evaluar en los mismos años se rechaza automáticamente.
- `motor/` (simulación): generador AR(1) de pasos exactos como banco de pruebas, incluyendo el caso "el vínculo se rompe a mitad de camino", para medir cuánto pierde cada regla cuando su supuesto deja de valer.
- `consejo/`: las ideas del usuario de "rebotes" con RSI son hipótesis de reversión de corto plazo sobre **un solo activo**. Se formulan como: ¿la distancia del precio a su media móvil tiene atracción medible (γ < 0) fuera de muestra y después de costos?
- Alcance: el trading de pares necesita una pata corta. Con las reglas actuales del negocio (sin cortos ni margen) solo se pueden estudiar en backtest, o aproximar con rotación entre dos activos largos.

## Funciones del código del curso que se reutilizan
- `half_life_ou_basic.py` — vida media, media y desviación esperadas con los números del ejemplo. Test de referencia.
- `example.py:ou_mean_sd` — media y desviación estándar del proceso en un momento dado. Se reutiliza.
- `example.py:ou_paths` — caminos simulados con pasos exactos. Base del banco de pruebas de reversión.
- `example.py:fit_ar1` y `example.py:ou_from_ar1` — ajuste AR(1) por regresión y conversión a $\kappa$, $\mu$, $\sigma$. Se reutilizan; añadir la corrección de Kendall de `solution_2.py:fit_phi` y `solution_2.py:half_lives`.
- `example.py:df_stats` y `solution_3.py:df_t` — estadístico de Dickey-Fuller. Se reutiliza con valores críticos simulados.
- `example.py:ols` — mínimos cuadrados simple. Se unifica con el del módulo 21.
- `solution_4.py:eg_test` y `solution_4.py:candidates` — prueba de Engle-Granger y búsqueda entre candidatos. Sirve como caso de prueba del conteo de intentos.
- `example.py:positions` — posiciones a partir del z, con nivel de entrada, stop y tope de días. Plantilla de regla de reversión.
- `example.py:run_rule` y `example.py:backtest` — retornos de la regla con comisión, y ajuste en un tramo con operación en el siguiente. Se reescriben sobre el motor de la fase 3.
- `solution_1.py:exact_step` y `solution_1.py:euler_step` — comparación de pasos exactos y de Euler. Solo referencia.

## Preguntas abiertas
- ¿Qué series del universo de ETF muestran atracción medible? Candidatas: distancia a la media móvil, spreads entre ETF de sectores, SPY contra QQQ o IWM.
- Vida media en intradía (5 minutos): la reversión de muy corto plazo existe, pero compite con el costo por operación (módulo 60).
- Cómo modelar la ruptura del vínculo en el veredicto: ¿cuánta pérdida en el escenario "sin atracción" se tolera?
- El filtro de Kalman para razones de cobertura que se mueven está en el módulo 44.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- Las estrategias de reversión ganan poco muchas veces y pierden mucho cuando el supuesto falla. El módulo muestra que los stops acotan esa pérdida sin mejorar el promedio.
- Operar pares exigiría levantar la regla de "sin cortos". Es una decisión de negocio, no técnica.
