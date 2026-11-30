---
modulo: 16
titulo: "Monte Carlo Simulation"
nivel: beginner
parte: "Part 5: Bets, Simulation and Bad Days"
url: "https://www.quantfinancetogo.com/course/part-5/module-16-monte-carlo-simulation"
prioridad: A
para: [motor, riesgo, largo_plazo]
requiere: [1, 3, 6, 7, 8, 10]
archivos: [monte_carlo_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 16 — Monte Carlo Simulation

## Idea central
Una simulación de Monte Carlo recorre miles de futuros posibles bajo unos supuestos (retorno medio,
volatilidad, forma de los retornos) y lee de todos los caminos qué es típico, cuán malo es un caso
malo y qué tan probable es una pérdida. Cada número que sale es una **estimación con error**, y ese
error solo baja con la raíz del número de caminos. El módulo enseña a medir ese error, a repetir una
corrida exactamente con una semilla, y a comprobar la simulación contra un caso con respuesta exacta.
El límite de fondo: la respuesta nunca es mejor que los supuestos.

## Fórmulas

$$W_T = W_0\,\exp\!\left(\sum_{t=1}^{T} Y_t\right), \qquad Y_t \sim N(g,\ \sigma^{2}), \qquad g = \mu - \frac{\sigma^{2}}{2}$$

- $W_0$, $W_T$: valor inicial y tras $T$ periodos. $Y_t$: retorno log del periodo $t$.
- $\mu$: retorno medio compuesto en continuo. $\sigma$: volatilidad. $g$: crecimiento medio del logaritmo.

$$\hat\theta_M = \frac{1}{M}\sum_{m=1}^{M} X_m, \qquad SE = \frac{s}{\sqrt M}, \qquad \hat\theta_M \pm 1.96\,SE$$

- $X_m$: número leído del camino $m$. $M$: número de caminos. $s$: desviación estándar de los $X_m$.

$$x_u = W_0\,\exp\!\left(gT + z_u\,\sigma\sqrt T\right), \qquad P(W_T < W_0) = \Phi\!\left(-\frac{g\sqrt T}{\sigma}\right), \qquad E[W_T] = W_0\,e^{\mu T}$$

- Respuestas exactas del modelo log-normal: percentil $u$ (con $z_u$ el cuantil normal), probabilidad de pérdida y media. Sirven para comprobar el simulador.

$$SE(\hat p_M) = \sqrt{\frac{p\,(1-p)}{M}}, \qquad \frac{SE}{p} \approx \frac{1}{\sqrt{M\,p}}$$

- $p$: probabilidad verdadera del evento. Los eventos raros necesitan muchos más caminos.

$$SE(\hat x_u) \approx \frac{\sqrt{u\,(1-u)/M}}{f(x_u)}$$

- Error de un percentil. $f$: densidad de los resultados en ese punto.

$$\left|\frac{\hat\theta_M - \theta}{SE}\right| > 1.96 \quad \text{en una de cada veinte corridas}$$

$$\mathrm{Var}\!\left(\frac{X(Z) + X(-Z)}{2}\right) = \frac{\sigma_X^{2}}{2}\,(1 + \rho)$$

- Pares antitéticos: cada sorteo $Z$ se usa junto con su espejo $-Z$. $\rho$: correlación entre las dos mitades; el error baja por $\sqrt{1+\rho}$ cuando $\rho$ es negativa.

## Reglas prácticas
- Todo resultado simulado se reporta con su error estándar o intervalo, la semilla y el número de caminos.
- Cuatro veces más caminos reducen el error a la mitad; cien veces más, a la décima parte.
- Fijar la semilla **antes** de correr. Elegirla después de ver resultados convierte la suerte en un resultado falso.
- Dos corridas con la misma semilla no son independientes: la segunda no añade información.
- Reportar la mediana y los percentiles 10 y 90, no la media: con resultados asimétricos, el 71 % de los caminos del ejemplo termina por debajo de la media.
- Para una probabilidad de 1 % con 10 000 caminos el error es ~10 % de su tamaño; el número de caminos debe crecer como $1/p$.
- Con resultados muy asimétricos y pocos caminos, el intervalo del 95 % cubre menos de lo prometido (89.9 % con 100 caminos en el ejemplo).
- Validar el simulador contra un caso con solución exacta antes de usarlo en casos sin ella.
- Comprobar el error con corridas independientes: la distancia a la verdad en errores estándar debe portarse como una normal.
- Los pares antitéticos ayudan con resultados que se mueven de forma monótona con los sorteos (un valor final) y casi nada con probabilidades de eventos raros. Cada par cuenta como un solo valor.

## Errores comunes
- **Reportar una estimación sin su error.**
- **Esperar que más caminos arreglen el modelo.** El error estándar mide solo la suerte de los sorteos; un millón de caminos normales responde con mucha precisión a la pregunta equivocada si los retornos reales tienen colas gruesas (módulo 17).
- **Elegir la semilla después de ver los resultados.** Cinco semillas ya dan medianas de $58 702 a $62 463.
- **Tratar dos corridas con la misma semilla como independientes.**
- **Leer la media como el resultado típico.**
- **Fiarse de un intervalo del 95 % con pocos caminos de un resultado asimétrico.**
- **Usar pocos caminos para un evento raro.**
- **Contar un par antitético como dos caminos independientes.**

## Qué cambia en HQ
- `motor/` (simulación): un único módulo de simulación con semilla explícita, número de caminos y error estándar en cada salida. La semilla de cada corrida se guarda en `registro.db` junto al resultado, para poder repetirla.
- `motor/`: test de validación permanente — el simulador debe reproducir las respuestas exactas del modelo log-normal (mediana, percentiles 10 y 90, probabilidad de pérdida) dentro de 2 a 3 errores estándar.
- `motor/`: la simulación de una estrategia no sortea de la normal. Remuestrea los retornos reales de la estrategia por bloques (módulos 17 y 19) para conservar colas gruesas y rachas. El Monte Carlo normal queda solo como caso de prueba.
- `motor/` (métricas): la distribución de la caída máxima de una hipótesis sale de simular muchos caminos; se reportan mediana y percentil 95 con su error, no solo la caída histórica, que es un único camino.
- `motor/`: para probabilidades pequeñas (tocar un nivel de pérdida), fijar el número de caminos según la precisión pedida ($M \approx 1/(p \cdot \text{error relativo}^2)$).
- `sandbox/`: las simulaciones largas respetan los límites de tiempo y memoria; el número de caminos es parámetro, no constante.
- `consejo/`: una hipótesis no puede "probar varias semillas"; la semilla la pone el motor.

## Funciones del código del curso que se reutilizan
- `monte_carlo_basic.py` — una simulación mínima con media, mediana y probabilidad de pérdida. Test de referencia.
- `example.py` — el programa completo de la lección (caminos, error estándar, intervalos, semillas y pares antitéticos). No define funciones: sirve como guion del test de validación.
- `solution_1.py:share_and_se` — proporción de un evento y su error estándar a partir de indicadores 0/1. Se reutiliza tal cual.
- `solution_3.py:exact_percentile` y `solution_3.py:exact_loss` — percentil y probabilidad de pérdida exactos del modelo log-normal. Se reutilizan como valores de referencia del test.
- `solution_4.py:interval` — intervalo del 95 % de una media simulada. Se reutiliza.
- `solution_2.py:median_of_run` — mediana de una corrida con un generador dado. Para comprobar el error entre corridas independientes.
- `solution_5.py:plain` y `solution_5.py:antithetic` — estimación simple y con pares antitéticos de una función de los sorteos. Se reutiliza si hace falta reducir varianza (el módulo 50 lo amplía).
- `project_starter.py:horizon_report` — reporte de resultados a un horizonte (mediana, percentiles, probabilidad de pérdida). Punto de partida del reporte de simulación.

## Preguntas abiertas
- Largo de bloque del remuestreo para conservar las rachas de volatilidad sin perder variedad de caminos (conecta con los módulos 19 y 36).
- Cuántos caminos por hipótesis caben en el presupuesto de tiempo del sandbox en homelab2.
- Cómo simular varias estrategias a la vez conservando su correlación (remuestrear las mismas fechas para todas).
- El módulo 48 simula carteras a muchos años con rebalanceo y el 50 trata la reducción de varianza: revisar si aportan al motor.
