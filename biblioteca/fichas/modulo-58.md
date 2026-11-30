---
modulo: 58
titulo: "Is the Backtest Overfit?"
nivel: expert
parte: "Part 13: Testing in Practice"
url: "https://www.quantfinancetogo.com/course/part-13/module-58-is-the-backtest-overfit"
prioridad: A
para: [motor, estrategias]
requiere: [9, 17, 19, 20, 24, 57]
archivos: [dsr_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 58 — Is the Backtest Overfit?

## Idea central
Quien prueba muchas versiones de una estrategia sobre el mismo pasado encuentra una que se ve bien
solo por suerte. El módulo convierte esa idea en pruebas: una **vara** que sube con el número de
intentos (lo mejor que la suerte entrega en una búsqueda de ese tamaño) y el **Sharpe deflactado**,
que es la confianza de que el resultado medido supera esa vara. Una segunda prueba (PBO) parte la
historia en mitades de muchas formas y mira dónde queda, en la otra mitad, la versión que ganó en
la primera. Todo depende de contar bien los intentos: las pruebas solo ven los que se anotaron.

## Fórmulas
Todos los Sharpe van **por día**, sobre $T$ retornos diarios. Sharpe anual = diario × $\sqrt{252}$.

$$M_N \approx (1-\gamma_e)\,\Phi^{-1}\!\left(1-\frac{1}{N}\right) + \gamma_e\,\Phi^{-1}\!\left(1-\frac{1}{N e}\right), \qquad SR_0 = \sigma_{SR}\, M_N$$

- $M_N$: valor esperado del mayor de $N$ sorteos normales independientes (3.26 para 1 000; 2.53 para 100; 1.57 para 10).
- $N$: número de intentos. $\gamma_e = 0.5772$ (constante de Euler-Mascheroni). $e \approx 2.718$.
- $\Phi^{-1}$: cuantil de la normal estándar.
- $\sigma_{SR}$: desviación estándar de los Sharpe medidos de todos los intentos (≈ $1/\sqrt{T}$ por día).
- $SR_0$: la vara, el mejor Sharpe esperado de $N$ intentos sin ventaja.

$$PSR(SR^{*}) = \Phi\!\left(\frac{(SR - SR^{*})\sqrt{T-1}}{\sqrt{1 - \gamma\, SR + \frac{\kappa-1}{4}\, SR^{2}}}\right), \qquad DSR = PSR(SR_0)$$

- $PSR$: Sharpe probabilístico, la probabilidad de que el Sharpe verdadero supere el umbral $SR^{*}$.
- $SR$: Sharpe medido de la versión elegida. $T$: número de retornos diarios.
- $\gamma$: asimetría de los retornos (0 en la normal). $\kappa$: curtosis (3 en la normal).
- $DSR$: Sharpe deflactado. Por encima de 0.95, el registro supera la vara de su búsqueda con 95 % de confianza.

$$p_{aj} = \min(1,\ N\,p), \qquad SR_{recortado} = \frac{\Phi^{-1}(1 - p_{aj})}{\sqrt{T}}$$

- $p$: valor p de un lado, con $t = SR\sqrt{T}$ y $p = 1 - \Phi(t)$.
- $SR_{recortado}$: el Sharpe que necesitaría un único intento para tener el mismo p corregido (vale 0 si saldría negativo).
- BHY: como Benjamini-Hochberg (módulo 20) con la línea dividida por $c_N = \sum_{j=1}^{N} 1/j$; vale con cualquier dependencia entre pruebas.

$$\omega = \frac{\text{rango}}{N+1}, \qquad \lambda = \ln\frac{\omega}{1-\omega}, \qquad PBO = P(\lambda < 0)$$

- Se corta la historia en $S$ bloques; para cada forma de elegir $S/2$ se toma la mejor versión en esos bloques y se la ordena en los otros.
- $\omega$: rango relativo de la elegida en los otros bloques. $PBO$: proporción de particiones en que cae en la mitad inferior.

$$\mathrm{corr}(L_d, L_{d+g}) = \frac{h-g}{h}$$

- $L_d$: objetivo del día $d$, la suma de los siguientes $h$ retornos. $g$: días entre dos objetivos.
- Justifica la purga: quitar del entrenamiento los $h-1$ días a cada lado de un bloque de prueba, más un embargo después.

$$Y_{min} = \left(\frac{M_N}{SR_{meta}}\right)^{2}, \qquad T_{min} = 1 + \left(1 - \gamma\,SR + \frac{\kappa-1}{4}SR^{2}\right)\left(\frac{1.645}{SR - SR^{*}}\right)^{2}$$

- $Y_{min}$: años mínimos de backtest para que la suerte de $N$ intentos no alcance el Sharpe anual $SR_{meta}$.
- $T_{min}$: días mínimos de registro para un PSR de 95 % contra $SR^{*}$.

## Reglas prácticas
- El ganador de una búsqueda se juzga contra la vara de su búsqueda, nunca contra 0.
- Llevar un registro de **cada** versión corrida desde el primer día, con su configuración y resultado. También cuentan las descartadas y las de proyectos anteriores sobre los mismos datos.
- Escribir la rejilla de búsqueda y la medida de éxito antes de abrir los datos.
- Apartar un tramo final antes de buscar y abrirlo una sola vez, para la versión elegida.
- Reportar siempre: años de datos, número de intentos, asimetría, curtosis y DSR junto al Sharpe.
- Años mínimos de referencia para que la suerte no llegue a Sharpe 1.0: 2.5 años con 10 intentos, 6.4 con 100, 10.6 con 1 000. Para meta 0.5 se multiplican por 4.
- La vara sube despacio: de 100 a 1 000 intentos (y de 1 000 a 10 000) solo unos 0.2 de Sharpe anual con diez años.
- Versiones parecidas cuentan menos que independientes, pero mucho más que "una por familia": 100 familias de 10 versiones con correlación 0.9 equivalen a unos 338 intentos.
- Con datos diarios la asimetría y la curtosis casi no mueven el PSR; con retornos mensuales y pérdidas grandes raras, sí.
- Un PBO sacado de una sola historia tiene mucho error propio: repetirlo en historias remuestreadas o simuladas.
- Estas pruebas responden una pregunta estrecha: si el registro muestra más que suerte. Una estrategia con ventaja real puede no pasar si la historia es corta.

## Errores comunes
- **Probar al ganador contra 0.** El mejor de 1 000 pasa con PSR 0.999 contra 0 y queda en 0.45 (una moneda) contra su vara.
- **Contar solo los intentos que se conservaron.** El mismo registro, declarado como "el mejor de 10", daría DSR 0.94.
- **Contar versiones parecidas como un intento por familia.** Subestima la vara.
- **Creer que sin corrección "51 de 1 000 pasan al 5 %" significa algo.** Es justo lo que da el azar; con Bonferroni, Holm o BHY no pasa ninguna.
- **Confiar en un Sharpe medido alto con poca historia.** Con diez años y 1 000 intentos, el mejor mide el doble de su ventaja real.
- **Validación cruzada sin purga ni embargo** cuando los objetivos abarcan varios días: entrenamiento y prueba comparten información.

## Qué cambia en HQ
- `registro.db`: es la pieza que hace honesto todo lo demás. Cada corrida del motor es un intento con identificador de hipótesis, **familia**, parámetros y resultado, se conserve o no. El contador $N$ sale de ahí, no de lo que alguien recuerde.
- `motor/` (veredicto): el DSR entra en las reglas fijas del veredicto. Propuesta inicial: "pasa" exige DSR ≥ 0.95 con $N$ = intentos registrados sobre esos datos; entre 0.80 y 0.95, "más datos"; por debajo, "no pasa". Los umbrales se fijan antes de correr.
- `motor/`: calcular $\sigma_{SR}$ con la dispersión real de los Sharpe de los intentos registrados, como hace el curso.
- `motor/`: PBO por particiones combinatorias (10 bloques → 252 particiones) como segunda prueba cuando una hipótesis tiene varias variantes.
- `motor/`: reportar $Y_{min}$ para la meta de Sharpe de la hipótesis. Con los ~11 años de `lab_velas.db`, una búsqueda de 1 000 variantes no puede distinguir Sharpe 1.0 de suerte: **el consejo debe proponer pocas hipótesis bien fundadas, no barrer parámetros.**
- `consejo/`: tope de variantes por hipótesis y por noche, decidido de antemano. Cada variante extra sube la vara de todas.
- Ajuste por familias: empezar contando cada variante como un intento (conservador) y medir después el número efectivo.

## Funciones del código del curso que se reutilizan
- `dsr_basic.py` — el cálculo del DSR paso a paso con los números del ejemplo. Test de referencia del motor (debe dar 0.4495).
- `example.py:moments` — media, desviación, asimetría y curtosis de una serie. Se reutiliza.
- `example.py:psr` — Sharpe probabilístico contra un umbral, con asimetría y curtosis. Núcleo del veredicto; se reutiliza casi tal cual.
- `example.py:best_of` y `example.py:best_exact` — mayor esperado de $N$ sorteos, por fórmula y por integral exacta. Se usa la fórmula y la exacta queda como test.
- `example.py:solve_tries` — número efectivo de intentos a partir del mejor esperado. Para el ajuste por familias.
- `example.py:cscv` — particiones combinatorias y PBO. Base de la segunda prueba.
- `solution_1.py:psr` y `solution_1.py:record` — PSR con y sin momentos sobre registros mensuales con pérdidas raras. Caso de prueba para retornos asimétricos (opciones).
- `solution_2.py:pbo` y `solution_2.py:market` — PBO sobre mercados con y sin ventaja; mide el error del propio PBO.
- `project_starter.py:rule_returns` — familia de reglas con parámetros (ventana y banda). Banco de pruebas para el contador de intentos.

## Preguntas abiertas
- ¿Cómo contar intentos entre hipótesis distintas sobre los mismos datos: un $N$ global, uno por familia o uno por conjunto de datos? Lo conservador es global por conjunto de datos.
- Umbral de DSR para "pasa" (0.95 es la costumbre; con poca historia casi nada pasará). Decidirlo junto con el tamaño máximo de búsqueda.
- Purga y embargo solo hacen falta si una estrategia se ajusta a objetivos de varios días (módulo 57). Las reglas fijas no lo necesitan.
- El periodo final apartado: ¿cuántos años de `lab_velas.db` se reservan y quién tiene la llave para abrirlo una vez?
