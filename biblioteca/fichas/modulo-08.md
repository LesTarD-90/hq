---
modulo: 8
titulo: "Volatility"
nivel: beginner
parte: "Part 3: Risk and Reward"
url: "https://www.quantfinancetogo.com/course/part-3/module-8-volatility"
prioridad: A
para: [riesgo, motor, reportes]
requiere: [1, 3, 6, 7]
archivos: [volatility_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 08 — Volatility

## Idea central
La volatilidad resume en un número el tamaño de las oscilaciones de una inversión: es la desviación
estándar de sus retornos diarios, llevada a un año con la regla de la raíz cuadrada. Dos inversiones
con el mismo crecimiento medio pueden ser muy distintas: en la simulación del curso, la tranquila
pierde dinero en el 2.7 % de los años y la agitada en el 47 %. La volatilidad cambia en el tiempo, así
que cualquier número medido del pasado es una estimación con ruido y con retraso.

## Fórmulas

$$s = \sqrt{\frac{1}{N-1}\sum_{t=1}^{N}(r_t - \bar r)^2}$$

- $r_t$: retorno log del día $t$. $\bar r$: media de la muestra. $N$: número de días.
- $s$: desviación estándar muestral (volatilidad diaria). Se divide por $N-1$ porque dividir por $N$ da en promedio solo $(N-1)/N$ de la varianza verdadera.

$$\sigma_{año} = \sigma_{día}\,\sqrt{252}$$

- Vale si los días son independientes, con la misma volatilidad, y se usan retornos log. $\sqrt{252} = 15.87$; semanal $\sqrt{52} = 7.21$; mensual $\sqrt{12} = 3.46$.

$$\mathrm{Var}\!\left(\sum_{t=1}^{T} r_t\right) = \sigma^{2}\left(T + 2\sum_{k=1}^{T-1}(T-k)\,\rho_k\right)$$

- $\rho_k$: correlación entre días separados por $k$ días. Con eco positivo la volatilidad anual supera la regla de la raíz; con eco negativo queda por debajo.

$$P(\text{año con pérdida}) \approx \Phi\!\left(-\frac{252\left(\ln(1+\mu_{día}) - \sigma_{día}^{2}/2\right)}{\sigma_{día}\sqrt{252}}\right)$$

- $\mu_{día}$: media de los retornos simples diarios. $\Phi$: distribución normal estándar.

$$SE(s) \approx \frac{\sigma}{\sqrt{2N}}$$

- Error de estimación de la volatilidad con $N$ retornos: 15.8 % de sí misma con 21 días; 4.5 % con 252.

$$\sigma_t^{2} = \lambda\,\sigma_{t-1}^{2} + (1-\lambda)\,r_t^{2}$$

- EWMA. $\lambda$: factor de decaimiento (0.94 es habitual en diario). El peso del día $k$ hacia atrás es $(1-\lambda)\lambda^{k}$; la vida media es $\ln 0.5 / \ln\lambda$ (11.2 días con 0.94).

## Reglas prácticas
- Calcular la volatilidad con retornos log diarios y `ddof=1`. En numpy, `std()` divide por $N$ salvo que se pase `ddof=1`.
- Anualizar con $\sqrt{252}$, nunca con 252 ni con 365 (esto último infla un 20 %).
- La media crece con el número de días; la volatilidad, con su raíz.
- Mostrar más de una ventana (por ejemplo 21 y 63 días, o EWMA): las cortas reaccionan rápido y son ruidosas; las largas son estables y lentas.
- Una estimación de 21 días de 20 % anual tiene un error de unos 3 puntos.
- Toda estimación va con retraso: tras un salto de volatilidad, la ventana de 63 días tarda unas 40 sesiones en reflejarlo; EWMA con 0.94 reacciona parecido a la ventana de 21.
- Un solo número para un periodo que mezcla calma y agitación no describe ninguna de las dos fases.
- En cerca de dos de cada tres años el resultado cae dentro de una volatilidad de su media (si el retorno anual es aproximadamente normal).
- Volatilidad histórica (de retornos pasados) e implícita (de precios de opciones) son cosas distintas.

## Errores comunes
- **Multiplicar la volatilidad diaria por 252.** 1 % diario es 15.87 % anual.
- **Dividir por $N$ en muestras cortas.** Con 5 retornos, la varianza sale en promedio al 80 % de la verdadera.
- **Anualizar con el número de periodos equivocado**, o comparar volatilidades de horizontes distintos sin llevarlas a la misma escala.
- **Aplicar la regla de la raíz a retornos con eco.** Con correlación 0.1 entre días vecinos, la volatilidad anual real queda 9.5 % por encima.
- **Tratar la volatilidad como el riesgo de pérdida.** Cuenta por igual subidas y bajadas y dice poco de los desplomes raros (módulo 17).
- **Confiar demasiado en una ventana corta** u olvidar que toda estimación llega tarde.

## Qué cambia en HQ
- `motor/` (métricas): una sola función de volatilidad para todo el motor, con retornos log, `ddof=1` y la frecuencia como parámetro (252 para diario; para 5 minutos, el número real de barras por año). Test: 1 % diario → 15.87 % anual.
- `motor/`: reportar volatilidad de 21 y 63 días y EWMA, con su error de estimación, además de la del periodo completo.
- `motor/`: medir la autocorrelación de los retornos antes de anualizar; si hay eco, usar la fórmula con $\rho_k$ o el bootstrap por bloques del módulo 19.
- Intradía: la regla de la raíz falla si las barras de 5 minutos tienen eco o patrón horario; medirlo con los datos reales antes de escalar.

## Funciones del código del curso que se reutilizan
- `volatility_basic.py` — volatilidad diaria y anual de una lista corta. Test de referencia.
- `example.py:sample_sd` — desviación estándar con `ddof` configurable. Se reutiliza.
- `example.py:rolling_vol` y `solution_2.py:rolling_vol` — volatilidad en ventana móvil anualizada. Se reescribe vectorizada en la fase 3; la del curso queda como test.
- `solution_1.py:variance_estimates` — compara dividir por $N$ y por $N-1$ en muchas muestras. Solo referencia.
- `solution_3.py:autocorr` — autocorrelación a un lag dado. Se reutiliza (la necesitan también los módulos 19 y 23).
- `solution_3.py:year_factor` — factor de anualización con eco entre días. Se reutiliza cuando la autocorrelación no es despreciable.
- `solution_3.py:simulate` — años simulados con eco conocido. Banco de pruebas.
- `project_starter.py:vol` y `project_starter.py:report` — volatilidad y reporte básico de una serie. Punto de partida del bloque de riesgo del reporte de backtest.

## Preguntas abiertas
- ¿Qué estimador usa el tamaño de posición: EWMA 0.94, ventana de 21 días o ATR (como en TAAIT2)? Compararlos en la fase 3 con los datos reales.
- Barras por año para 5 minutos (78 por sesión × 252) y cómo tratar el hueco de la noche.
- El módulo 36 (GARCH) modela las fases de calma y agitación: candidato a filtro de régimen.
- El término $\sigma^2/2$ que se come el crecimiento se desarrolla en el módulo 10.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El tamaño de posición por volatilidad (regla 2 del negocio) usa una estimación reciente (EWMA o 21 días) y asume su retraso: tras un salto, el tamaño queda grande durante varias sesiones. Un límite duro aparte (stop, tope por posición) cubre ese hueco.
- La volatilidad no reemplaza a las medidas de cola. Se complementa con los módulos 17 y 18.
