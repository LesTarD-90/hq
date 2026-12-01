---
modulo: 10
titulo: "Volatility Drag"
nivel: beginner
parte: "Part 3: Risk and Reward"
url: "https://www.quantfinancetogo.com/course/part-3/module-10-volatility-drag"
prioridad: B
para: [motor, reportes, riesgo, largo_plazo]
requiere: [1, 3, 6, 7, 8, 9]
archivos: [drag_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 10 — Volatility Drag

## Idea central
El retorno medio de una inversión puede verse bien mientras el dinero que de verdad se conserva crece
mucho más despacio. El lastre de volatilidad es esa diferencia: subir 50 % y bajar 50 % promedia cero
y deja un 25 % menos. El lastre crece con el **cuadrado** de la volatilidad: el crecimiento que se
conserva es, aproximadamente, el retorno medio menos la mitad de la varianza. El promedio sobre todos
los futuros posibles sigue siendo alto porque unos pocos caminos muy afortunados lo levantan; el
camino típico crece a la tasa menor. Nadie cobra ese lastre: es aritmética de la capitalización.

## Fórmulas

$$(1 + s)(1 - s) = 1 - s^{2}$$

- Subir y bajar la misma proporción $s$ deja siempre por debajo del inicio.

$$g = E\left[\ln(1 + R)\right], \qquad W_n \approx W_0\,e^{\,n\,g}$$

- $g$: tasa de crecimiento (logarítmica) por periodo. $R$: retorno simple del periodo. $W_n$: dinero tras $n$ periodos.

$$g \approx \mu - \frac{\sigma^{2}}{2}$$

- Regla del lastre, con $\mu$ y $\sigma$ anuales construidos desde periodos cortos (diarios).

$$g = \ln(1 + \mu) - \frac{v^{2}}{2}, \qquad v^{2} = \ln\!\left(1 + \frac{\sigma^{2}}{(1 + \mu)^{2}}\right)$$

- Relación exacta para retornos log-normales. $v^{2}$: varianza del retorno log. Usarla cuando los movimientos anuales son grandes.

$$\text{mediana}(W_T) \approx W_0\,e^{\,g\,T}, \qquad E[W_T] = W_0\,e^{\,\mu\,T}$$

- El resultado típico crece a la tasa $g$; el promedio, al retorno medio $\mu$.

$$g(L) \approx r_f + L\,(\mu - r_f) - \frac{L^{2}\sigma^{2}}{2}, \qquad L^{*} = \frac{\mu - r_f}{\sigma^{2}}, \qquad g(L^{*}) = r_f + \frac{SR^{2}}{2}$$

- $L$: apalancamiento, reajustado cada día. $L^{*}$: el que más hace crecer (la fracción de Kelly del módulo 15).

## Reglas prácticas
- Planificar con la tasa de crecimiento compuesta, nunca con el retorno medio.
- Lastre anual de referencia: 0.5 % con volatilidad 10 %; 2 % con 20 %; 4.5 % con 30 %; 12.5 % con 50 %.
- Duplicar la volatilidad cuadruplica el lastre.
- Con datos diarios la regla $\mu - \sigma^2/2$ es muy precisa; con pasos anuales grandes, usar la fórmula exacta (con media 10 % y volatilidad 40 %, la regla da 2.0 % y la exacta 3.3 %).
- Decir siempre si una tasa es logarítmica o simple.
- Más apalancamiento suma retorno en línea recta y lastre al cuadrado: con 8 % y volatilidad 20 %, el doble de exposición crece 8 % al año y el cuádruple, 0 %.
- Los fondos apalancados que se reajustan a diario cargan con este lastre, y en periodos largos su retorno puede alejarse mucho del múltiplo anunciado.
- Diversificar reduce la volatilidad de la mezcla y por tanto su lastre (módulo 12).

## Errores comunes
- **Planificar con el retorno medio.** La inversión agitada del ejemplo promedia +11 % al año y su dinero típico se encoge 1.5 % al año.
- **Esperar que una subida y una bajada del mismo tamaño se cancelen.**
- **Creer que el lastre crece como la volatilidad.** Crece con su cuadrado.
- **Usar la regla con movimientos anuales grandes.**
- **Mezclar crecimiento logarítmico y simple.**
- **Leer el resultado medio como el típico.** En 1 000 décadas simuladas, la inversión agitada termina en promedio en $311 y en la mediana en $89; 533 décadas acaban por debajo del inicio.
- **Suponer que más apalancamiento siempre da más crecimiento.**
- **Tratar el lastre como una comisión.** Las comisiones reales van aparte.

## Qué cambia en HQ
- `motor/` (métricas): junto al retorno anual compuesto, reportar el retorno medio aritmético y la diferencia entre ambos (el lastre medido), comparada con $\sigma^2/2$. Si no cuadran, hay algo raro en los datos (saltos, colas).
- `motor/`: los ETF apalancados o inversos del universo, si se añaden, se evalúan con su propio historial y nunca como "el índice por su múltiplo".
- `motor/` (simulación): reportar mediana y media del valor final, y la proporción de caminos que terminan por debajo del capital inicial.
- `motor/` (métricas): la curva de crecimiento frente a la exposición, $g(L)$, para cada hipótesis, con $L$ limitado a 1 por la regla de Lestard. Sirve para ver cuánto crecimiento se cede al operar con menos exposición.
- Largo plazo: una mezcla menos volátil conserva más crecimiento con el mismo retorno medio; es el argumento cuantitativo de la diversificación para la división de largo plazo.

## Funciones del código del curso que se reutilizan
- `drag_basic.py` — el lastre de subir y bajar la misma proporción. Test de referencia.
- `solution_1.py:average_rate`, `solution_1.py:growth_rate` — retorno medio y tasa de crecimiento de una serie. Se reutilizan como test cruzado.
- `solution_2.py:exact_growth` — crecimiento exacto log-normal dados media y volatilidad. Se reutiliza.
- `solution_3.py:leveraged_growth`, `solution_3.py:growth_rule` — crecimiento con apalancamiento, simulado y por la regla. Base de la curva $g(L)$.
- `project_starter.py:growth_report` — reporte de media, crecimiento y lastre de una serie. Punto de partida del bloque de crecimiento del informe.

## Preguntas abiertas
- Cuánto se aparta el lastre medido de $\sigma^2/2$ en los ETF reales (por colas gruesas y rachas).
- Costo real del apalancamiento (la tasa a la que se pide prestado nunca es la segura); no aplica mientras rija "sin margen".

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El módulo muestra que operar con menos exposición que la óptima cuesta poco crecimiento, y operar con más cuesta mucho. Es otro argumento a favor de tamaños conservadores.
