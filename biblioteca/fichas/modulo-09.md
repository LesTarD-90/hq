---
modulo: 9
titulo: "The Sharpe Ratio"
nivel: beginner
parte: "Part 3: Risk and Reward"
url: "https://www.quantfinancetogo.com/course/part-3/module-9-the-sharpe-ratio"
prioridad: B
para: [motor, reportes, largo_plazo]
requiere: [1, 3, 6, 8]
archivos: [sharpe_basic.py, sharpe_year.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 09 — The Sharpe Ratio

## Idea central
Un fondo con retorno alto puede simplemente haber tomado mucho más riesgo. El ratio de Sharpe compara
inversiones por el retorno extra que pagan por cada unidad de oscilación: retorno por encima del
efectivo, dividido por la volatilidad. Es la pendiente de la recta que une el efectivo con la
inversión en el plano riesgo-retorno, y por eso no cambia al mezclar la inversión con efectivo: juzga
la inversión, mientras que la fracción invertida fija cuánto riesgo se lleva. Sus dos puntos ciegos:
no ve los desplomes raros, y medido con poca historia dice muy poco.

## Fórmulas

$$SR = \frac{\mu - r_f}{\sigma}$$

- $\mu$: retorno medio. $r_f$: tasa segura del mismo periodo. $\sigma$: volatilidad.

$$\mu_w = r_f + w\,(\mu - r_f), \qquad \sigma_w = w\,\sigma \quad\Longrightarrow\quad SR_w = SR$$

- $w$: fracción del dinero en la inversión (el resto en efectivo; $w > 1$ es apalancamiento a la tasa segura).

$$SR_{año} = SR_{periodo}\,\sqrt{k}$$

- $k$: periodos por año (252 días, 12 meses). Supone periodos independientes.

$$SE(SR_{año}) \approx \sqrt{\frac{1 + SR_{año}^{2}/(2k)}{Y}} \approx \frac{1}{\sqrt{Y}}$$

- $Y$: años de historia. $SE$: error estándar del Sharpe medido.

$$\mu_{mes} = (1 - p)\,g - p\,L$$

- Estrategia que gana $g$ en un mes normal y pierde $L$ en un mes de desplome, que ocurre con probabilidad $p$.

## Reglas prácticas
- Restar siempre la tasa segura, y en la misma frecuencia que los retornos (3 % anual es 3 %/252 por día).
- Anualizar con $\sqrt{252}$ o $\sqrt{12}$, nunca con 252 o 12. Un Sharpe diario de 0.1 es 1.59 anual.
- Para comparar dos inversiones a igual riesgo, mezclar la más volátil con efectivo hasta igualar la volatilidad: gana la de mayor Sharpe.
- Error del Sharpe anual ≈ $1/\sqrt{\text{años}}$: 1.0 con un año, 0.45 con cinco, 0.32 con diez, 0.18 con treinta.
- Distinguir un Sharpe verdadero de 0.5 de cero pide unos 16 años; uno de 1.0, unos 4.
- Si los retornos tienen eco, la raíz sobreestima el Sharpe anual.
- Indicar siempre el periodo del ratio y la longitud de la historia.
- Retornos suavizados o valorados con poca frecuencia parecen más calmados de lo que son e inflan el ratio.
- Existen variantes que cuentan solo las oscilaciones por debajo de un objetivo, porque el Sharpe trata igual ganancias y pérdidas.

## Errores comunes
- **Anualizar el Sharpe con 252.**
- **Mezclar tasas anuales y diarias.**
- **Omitir la tasa segura.** Retorno sobre volatilidad a secas sobreestima el premio por riesgo (0.49 contra 0.36 en el ejemplo).
- **Ordenar por retorno.** 14 % con volatilidad 30 % tiene peor Sharpe que 6 % con volatilidad 6 %.
- **Fiarse de un historial corto.** Con diez años, un 0.5 medido es compatible con 0 y con 1; el 5 % de los historiales de un 0.5 verdadero sale negativo.
- **Suponer que el apalancamiento es gratis.** El Sharpe se mantiene solo si se toma prestado a la tasa segura.
- **Leer un Sharpe alto como seguridad.** Una estrategia que "vende seguros" muestra una mediana de 3.5 en ventanas de tres años sin desplome y 0.16 a largo plazo.
- **Comparar ratios de periodos distintos.**

## Qué cambia en HQ
- `motor/` (métricas): una sola función de Sharpe, con la tasa segura como parámetro explícito en la frecuencia de los datos. Hoy el motor usa tasa cero; hay que decidir la serie de tasa segura y dejarla documentada, porque con tasas del 4-5 % cambia el resultado.
- `motor/`: el Sharpe se reporta siempre con sus años de historia y su intervalo (ya lo hace por bootstrap, ficha 19).
- `motor/` (métricas): prueba de "seguro vendido" — reportar el Sharpe junto con la asimetría, el peor mes y cuántos años lleva sin una pérdida grande. Un Sharpe muy alto con historia corta y asimetría negativa se marca.
- `motor/`: como el Sharpe no cambia al mezclar con efectivo, comparar una estrategia que está parte del tiempo fuera del mercado contra comprar y mantener es justo en Sharpe, pero no en retorno. El informe muestra ambos.
- Reportes: nunca ordenar hipótesis por retorno.

## Funciones del código del curso que se reutilizan
- `sharpe_basic.py:sharpe` — Sharpe de una serie con tasa segura. Test de referencia.
- `sharpe_year.py:se_year` — error estándar del Sharpe anual dados el Sharpe y los años. Test cruzado del motor.
- `solution_1.py:sharpe_per_period` — Sharpe por periodo. Referencia.
- `solution_2.py:yearly_sharpe`, `solution_2.py:se_sharpe` — Sharpe anualizado y su error. Referencia.
- `solution_3.py:windows` — ventanas móviles para ver cómo cambia el Sharpe medido. Sirve para la prueba de "seguro vendido".
- `example.py:measure` — media, volatilidad y Sharpe de una serie simulada. Referencia.
- `project_starter.py:scorecard` — tabla comparativa de varias inversiones. Punto de partida del reporte comparativo.

## Preguntas abiertas
- ¿Qué tasa segura usa el motor (letras del Tesoro a 3 meses, SHY, cero) y de dónde sale la serie?
- Variantes del denominador (Sortino): ¿se reportan como métrica adicional?
- La cartera de mayor Sharpe frente a una tasa segura (cartera tangente) está en el módulo 13.
