---
modulo: 24
titulo: "Honest Backtests"
nivel: intermediate
parte: "Part 6: Evidence from Data"
url: "https://www.quantfinancetogo.com/course/part-6/module-24-honest-backtests"
prioridad: A
para: [motor, estrategias, ejecucion]
requiere: [1, 9, 19, 20]
archivos: [backtest_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 24 — Honest Backtests

## Idea central
Un backtest repite una regla sobre datos pasados como si se hubiera operado entonces, y hay muchas
formas de que mienta. Un backtest honesto cumple tres cosas: en cada día usa solo lo que se sabía ese
día, incluye a las empresas que después desaparecieron y paga todos los costos. Además, la regla se
elige en una parte del pasado y se juzga en otra que no participó en la elección. Cuantas más reglas
se prueban sobre el mismo pasado, más le debe la mejor a la suerte. El módulo lo demuestra con
mercados simulados sin ninguna ventaja, donde igual aparecen "ganadoras".

## Fórmulas

$$R_t = w_t\, r_t - c\,\lvert w_t - w_{t-1}\rvert, \qquad 1 + R_{total} = \prod_t (1 + R_t)$$

- $R_t$: retorno de la estrategia el día $t$.
- $w_t$: posición mantenida durante el día $t$ (1 = en el mercado, 0 = en efectivo). **Solo puede usar datos hasta el cierre de $t-1$.**
- $r_t$: retorno del mercado del cierre de $t-1$ al cierre de $t$.
- $c$: costo por unidad de cambio de posición.

$$\rho = \frac{1}{\sqrt{N}}, \qquad P(\text{acierto}) = \frac{1}{2} + \frac{\arcsin \rho}{\pi}, \qquad E[\text{ganancia diaria}] = \frac{\rho\,\sigma}{\sqrt{2\pi}}$$

- $N$: días que suma la señal (20 en el ejemplo).
- $\rho$: correlación entre el retorno de hoy y una señal que, por error, incluye el retorno de hoy.
- $\sigma$: desviación estándar de un retorno diario.
- Mide cuánto "regala" mirar un día del futuro en un mercado sin ventaja.

$$w_t(P_0,\dots,P_{t-1}) = w_t(P_0,\dots,P_n)$$

- Prueba de truncamiento: la posición del día $t$ no debe cambiar si se borran todos los precios desde $t$.

$$E[W] = P(\text{sobrevive})\,E[W \mid \text{sobrevive}] + P(\text{eliminada})\,E[W \mid \text{eliminada}]$$

- $W$: valor final de una acción. Quitar las eliminadas sube la media.

$$SR_{mejor\ de\ m} \approx \frac{\Phi^{-1}\!\left(0.5^{1/m}\right)}{\sqrt{\text{años}}}$$

- $m$: número de reglas probadas, todas sin ventaja.
- $\Phi^{-1}$: cuantil de la normal estándar.
- Sharpe (mediana) que alcanza la mejor regla solo por suerte.

$$c^{*} = \frac{\sum_t w_t\, r_t}{\sum_t \lvert w_t - w_{t-1}\rvert}$$

- $c^{*}$: costo por cambio que se come toda la ganancia antes de costos (costo de equilibrio).

Walk-forward: el bloque $j$ elige la regla con los días $[b_j - T,\ b_j)$ y la opera en $[b_j,\ b_j + S)$; luego $b_{j+1} = b_j + S$.

- $T$: días de la ventana de elección. $S$: días de la ventana de operación.

## Reglas prácticas
- Regla del tiempo: una decisión tomada con el cierre de hoy opera desde mañana. La señal se desplaza un día antes de multiplicarla por el retorno.
- Correr la prueba de truncamiento sobre muchos días para cada regla nueva: detecta el error de mirar el futuro, que suele estar en una sola línea de código.
- Usar el universo tal como era en cada fecha, con las empresas quitadas o quebradas.
- Los datos fundamentales y macro cuentan desde su fecha de publicación, no desde el periodo que describen. Las series revisadas no sirven tal cual.
- Elegir en una parte y juzgar en otra. El periodo final fuera de muestra se mira una sola vez: cada ajuste después de mirar lo convierte en datos dentro de muestra.
- Walk-forward como estándar (en el ejemplo, elegir con 2 años y operar 6 meses): todos los días operados quedan fuera de muestra.
- Cobrar un costo por cada cambio de posición y reportar el costo de equilibrio. Las reglas rápidas lo tienen muy bajo.
- Anotar cuántas reglas se probaron: el número entra en la evaluación.
- Lo que rinde un predictor publicado suele encogerse fuera de la muestra original y más aún después de publicarse.

## Errores comunes
- **Operar con el mismo cierre que generó la señal.** En el ejemplo, una regla de 20 días pasa de −37 % a +497 % solo por ese día de más, con 58 % de días ganadores. Se detecta con la prueba de truncamiento y con una tasa de acierto sospechosa.
- **Indicadores que incluyen el cierre del día operado.** Dos medias móviles mal alineadas pasan de −7 % a +26 %.
- **Probar solo con las acciones que existen hoy.** Las sobrevivientes rinden +18 % donde el total rinde −3 %.
- **Reportar la mejor de muchas pruebas como si fuera la única.** La mejor de 498 reglas gana 10.6 % en muestra y pierde 28.4 % fuera; su rango cae de 1 a 460. La correlación entre el rango en muestra y fuera de muestra fue de −0.15.
- **Elegir con todos los datos y llamarlo prueba.** En mercados sin ventaja muestra un Sharpe de +0.57; el walk-forward, +0.04.
- **Mirar el periodo fuera de muestra una y otra vez.**
- **Omitir costos.** Una regla con Sharpe +0.29 antes de costos queda en −0.09 con 0.05 % por cambio.
- **Usar un dato en la fecha que describe y no en la que se conoció.**

## Qué cambia en HQ
- `motor/`: el motor recibe posiciones y aplica él mismo el desfase de un día; una estrategia no puede saltárselo. La fórmula de $R_t$ con costos es el núcleo del backtester.
- `motor/` (prueba obligatoria): **prueba de truncamiento automática** para cada estrategia antes de aceptar su resultado. Si la posición cambia al cortar los datos, la hipótesis se rechaza como "mira el futuro".
- `motor/`: walk-forward como modo por defecto; el resultado "elegido con todo el historial" se muestra solo como referencia y marcado como optimista.
- `motor/`: reportar siempre costo de equilibrio, número de cambios por año y Sharpe antes y después de costos.
- `registro.db`: cada hipótesis registra cuántas variantes se probaron ($m$). Ese número alimenta la fórmula de la mejor de $m$ y, después, el Sharpe deflactado del módulo 58.
- `consejo/`: la crítica adversarial revisa primero estos puntos (alineación temporal, universo, costos, número de intentos).
- Datos (fase 3): los ETF de `lab_velas.db` no tienen sesgo de supervivencia relevante; si se pasa a acciones individuales, hace falta un universo histórico con las eliminadas.
- Control de calidad del propio motor: correrlo sobre mercados simulados sin ventaja debe dar Sharpe walk-forward cercano a cero.

## Funciones del código del curso que se reutilizan
- `backtest_basic.py` — el cálculo de $R_t$ con costos en pocas líneas. Referencia para el test unitario del núcleo.
- `example.py:rule_returns` — retornos de muchas reglas (subida o caída en los últimos 2 a 250 días) sobre un mercado. Sirve como banco de reglas sin ventaja para probar el motor.
- `example.py:walk_forward` — walk-forward con ventanas de 504 y 126 días. Se reescribe en la fase 3 con ventanas configurables.
- `example.py:sharpe` y `example.py:growth` — métricas base; se unifican con las del módulo 9.
- `project_starter.py:truncation_test` — la prueba de truncamiento. Se reutiliza casi tal cual como prueba obligatoria.
- `project_starter.py:positions_buggy` y `project_starter.py:positions_fixed` — el mismo cruce de medias con y sin el error. Caso de prueba: el motor debe marcar la primera.
- `solution_2.py:removal_day` y `solution_2.py:final_wealth` — simulación de sesgo de supervivencia. Solo referencia.
- `solution_3.py:best_of` — Sharpe de la mejor de $m$ estrategias en pasado y futuro. Referencia para calibrar el umbral por número de intentos.
- `solution_4.py:windows` y `solution_4.py:walk_forward` — generador de ventanas y walk-forward genérico. Base del modo por defecto.
- `solution_5.py:backtest` — un backtest con interruptores para cada trampa (mirar el futuro, solo sobrevivientes, costo). Útil para tests de regresión.

## Preguntas abiertas
- Tamaños de ventana $T$ y $S$ para diario y para 5 minutos: el curso muestra que elegir con más años ayuda cuando hay tendencia real (+0.17, +0.22 y +0.36 con 1, 2 y 4 años).
- ¿Qué costo por cambio usar para ETF líquidos y para fraccionadas a mercado? Se define con el módulo 60.
- Cómo contar los intentos cuando el consejo genera variantes de una misma idea (¿una hipótesis o varias?). Conecta con los módulos 20 y 58.
- En intradía la regla del tiempo cambia: la señal de una vela opera en la siguiente, y hay que modelar el hueco de apertura.
