---
modulo: 15
titulo: "The Kelly Criterion"
nivel: beginner
parte: "Part 5: Bets, Simulation and Bad Days"
url: "https://www.quantfinancetogo.com/course/part-5/module-15-the-kelly-criterion"
prioridad: A
para: [riesgo, motor]
requiere: [1, 3, 5, 7, 9, 10]
archivos: [kelly_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 15 — The Kelly Criterion

## Idea central
Tener ventaja no basta: hay que decidir qué fracción del dinero arriesgar cada vez. Apostar poco
desaprovecha la ventaja; apostar mucho pierde más por las oscilaciones de lo que gana. El criterio de
Kelly da la fracción que hace crecer más rápido el dinero **típico** (la mediana) a largo plazo. Tres
advertencias pesan más que la fórmula: incluso en la fracción óptima el camino es muy duro; apostar el
doble de Kelly anula el crecimiento; y como la ventaja solo se estima, equivocarse hacia arriba cuesta
mucho más que hacia abajo. Por eso en la práctica se usa una fracción de Kelly.

## Fórmulas

$$\mu = p\,b - q, \qquad q = 1 - p$$

- $p$: probabilidad de ganar. $b$: lo que paga una ganancia por cada dólar arriesgado. $\mu$: ventaja por dólar apostado.

$$W_n = W_0\,(1 + b f)^{k}\,(1 - f)^{\,n-k}$$

- $W_0$, $W_n$: dinero al inicio y tras $n$ apuestas. $f$: fracción del dinero que se apuesta cada vez. $k$: número de ganancias.

$$g(f) = p\,\ln(1 + b f) + q\,\ln(1 - f), \qquad \text{mediana}(W_n) \approx W_0\,e^{\,n\,g(f)}$$

- $g(f)$: crecimiento del logaritmo del dinero por apuesta.

$$f^{*} = p - \frac{q}{b} = \frac{\mu}{b}$$

- $f^{*}$: fracción de Kelly. Con pago uno a uno ($b = 1$) es la propia ventaja, $p - q$. Sin ventaja, $f^{*} = 0$.

$$E[W_n] = W_0\,(1 + f\mu)^{n}$$

- El dinero **medio** crece con cualquier aumento de $f$; por eso engaña: lo sostienen unos pocos caminos que casi nadie vive.

$$g(f) \approx f\mu - \frac{f^{2}}{2}E[R^{2}], \qquad f^{*} \approx \frac{\mu}{E[R^{2}]}, \qquad \frac{g(c f^{*})}{g(f^{*})} \approx 2c - c^{2}$$

- $R$: resultado de apostar un dólar ($+b$ o $-1$). $c$: múltiplo de Kelly que se usa.

$$P\left(\text{caer alguna vez a la fracción } x \text{ del inicio}\right) \approx x^{\,2/c - 1}$$

- Con Kelly completo ($c = 1$) la probabilidad de caer a la mitad es 1/2; con medio Kelly, 1/8.

$$f^{*}_{inv} = \frac{\mu - r_f}{\sigma^{2}}, \qquad g(f^{*}) = r_f + \frac{SR^{2}}{2}$$

- Para una inversión: $\mu$ y $\sigma$ anuales, $r_f$ tasa segura, $SR = (\mu - r_f)/\sigma$. Un $f^{*}$ mayor que 1 significa apalancamiento.

$$SE(\hat p) = \sqrt{\frac{p\,(1-p)}{n}}, \qquad SE(\hat f^{*}) = \left(1 + \frac{1}{b}\right)SE(\hat p)$$

- $\hat p = k/n$: probabilidad de ganar estimada con $n$ apuestas pasadas.

## Reglas prácticas
- Medio Kelly conserva el 75 % del crecimiento con la mitad de la oscilación. 1.5 veces Kelly también conserva el 75 %, pero con caídas mucho peores (79 % de probabilidad de caer a la mitad, contra 12.5 %).
- Dos veces Kelly da crecimiento cero; más allá, el dinero típico se encoge aunque la ventaja sea real.
- A Kelly completo, la probabilidad de caer alguna vez a la fracción $x$ del capital es $x$: 50 % de caer a la mitad, 10 % de caer a una décima parte. En la simulación del curso, todos los jugadores sufrieron una caída mayor al 50 % y la mediana de la peor caída fue 90 %.
- Kelly no pone ningún límite a la caída: las reglas prácticas de tamaño añaden un tope de caída aparte.
- Con ventaja estimada de pocas operaciones, el intervalo de la fracción de Kelly es enorme: con 400 apuestas va de "no apostar" a "el doble de Kelly"; con 1 000, de 3.7 % a 16.3 % (verdadero 10 %).
- Usar la fórmula general $f^{*} = p - q/b$ cuando el pago no es uno a uno.
- $p$, $b$ y la volatilidad deben referirse a la misma apuesta y al mismo periodo.
- Kelly solo tiene sentido para muchas apuestas independientes repetidas, no para una sola.
- Mirar la mediana, no la media: a Kelly, la media de 1 000 jugadores fue $2.27 millones y la mediana $12 245.

## Errores comunes
- **Maximizar el dinero esperado.** Lleva a apostarlo todo, y casi con certeza se pierde todo.
- **Usar $p - q$ con pagos distintos de uno a uno.**
- **Apostar más que Kelly para crecer más.** Pasada la cima, más tamaño es menos crecimiento.
- **Esperar un camino suave en la fracción de Kelly.**
- **Tratar una probabilidad estimada como exacta.**
- **Leer el resultado medio como el típico.**
- **Olvidar la tasa segura** en la versión para inversiones: con 8 % y volatilidad 20 %, Kelly es 2.0 con tasa 0 y 1.25 con tasa 3 %.
- **Aplicar Kelly a una sola apuesta.**

## Qué cambia en HQ
- `motor/` (métricas): para cada hipótesis, reportar tasa de acierto, pago medio (ganancia media sobre pérdida media, en R), ventaja por operación, fracción de Kelly con su intervalo y el múltiplo de Kelly que representa el tamaño usado.
- `motor/` (veredicto): si el extremo bajo del intervalo de Kelly es cero o negativo, la ventaja no está demostrada. Es otra forma de ver lo mismo que el intervalo del Sharpe del módulo 19.
- `motor/`: reportar la mediana de los resultados simulados, nunca la media, y la probabilidad de caer al 90 % y al 50 % del capital con el tamaño propuesto (fórmula $x^{2/c-1}$ como primera aproximación; simulación con colas gruesas como comprobación).
- Las fórmulas suponen apuestas independientes con $p$ y $b$ constantes. Con operaciones correlacionadas o varias posiciones a la vez, Kelly real es menor (hace falta la matriz de covarianzas, módulo 11).

## Funciones del código del curso que se reutilizan
- `kelly_basic.py` — fracción de Kelly y crecimiento de una apuesta simple. Test de referencia.
- `example.py:growth` y `solution_1.py:growth` — crecimiento logarítmico por apuesta para una fracción dada. Se reutiliza (la segunda recibe $p$ y $b$).
- `solution_1.py:best_on_grid` — busca la mejor fracción en una rejilla. Test cruzado de la fórmula cerrada.
- `solution_2.py:ever_below` y `solution_2.py:chance_to_fall` — proporción de caminos que cayeron bajo un nivel, y la fórmula $x^{2/c-1}$. Se reutilizan para el reporte de riesgo de ruina.
- `solution_3.py:estimated_share` y `solution_3.py:end_money` — Kelly estimado con pocas apuestas y dinero final apostando con esa estimación. Base de una simulación del costo del error de estimación.
- `project_starter.py:size_report` — reporte por múltiplo de Kelly (crecimiento, oscilación, probabilidad de caer). Punto de partida del reporte de tamaño.

## Preguntas abiertas
- Cómo estimar $p$ y $b$ de una estrategia con stops y objetivos variables (resultados en R no binarios): usar la versión cuadrática $\mu / E[R^2]$ con los R reales de cada operación.
- Qué múltiplo de Kelly corresponde al 1 % de riesgo por operación para cada estrategia candidata.
- Kelly con varias estrategias simultáneas y correlacionadas (módulos 11 y 47).
- El lastre de volatilidad que explica por qué apostar de más encoge el dinero está en el módulo 10.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- Kelly es un **techo teórico**, no el tamaño. La regla del negocio de 1 % de riesgo por operación se contrasta con la fracción de Kelly estimada de cada estrategia; si el 1 % superara medio Kelly del extremo bajo del intervalo, la estrategia no tiene ventaja suficiente para ese tamaño.
- La caída máxima del 10 % por división implica un múltiplo de Kelly muy pequeño. Con $x = 0.9$ y una probabilidad tolerada del 10 %, $c \approx 0.09$: menos de un décimo de Kelly.
- Sin apalancamiento ni margen (regla 6 del negocio): cualquier $f^{*}_{inv}$ mayor que 1 se recorta a 1.
