---
modulo: 62
titulo: "Alpha Research and Statistical Arbitrage"
nivel: expert
parte: "Part 14: Trading in Practice"
url: "https://www.quantfinancetogo.com/course/part-14/module-62-alpha-research-and-statistical-arbitrage"
prioridad: B
para: [estrategias, motor, ejecucion]
requiere: [11, 14, 19, 21, 24, 35, 37, 41, 57, 58, 60]
archivos: [alpha_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 62 — Alpha Research and Statistical Arbitrage

## Idea central
La investigación de alfa convierte una corazonada en una señal: cada día, cada activo recibe un
puntaje; se mide qué tan bien ese puntaje ordena los retornos del día siguiente (el coeficiente de
información, IC) y se arma una cartera que gana solo con ese orden, neutral al mercado y a los
factores comunes. Un IC diminuto (0.009, que apunta mal el 42 % de los días) da un resultado muy
estable **antes de costos** cuando se ordenan 500 activos cada día. Pero una señal rápida opera
mucho: después del spread y el impacto, la señal de reversión sola no conserva casi nada. Lo que
sobrevive es mezclarla con una señal lenta, operar con suavidad y no pasarse de capital.

## Fórmulas

$$z_{i,t} = \frac{x_{i,t} - \bar x_t}{d_t}$$

- $x_{i,t}$: puntaje crudo del activo $i$ el día $t$. $\bar x_t$, $d_t$: media y desviación estándar de los puntajes de ese día entre todos los activos.

$$IC_t = \mathrm{corr}_i\!\left(z_{i,t},\ e_{i,t+1}\right), \qquad SE\!\left(\overline{IC}\right) = \frac{sd(IC_t)}{\sqrt T}$$

- $e_{i,t+1}$: retorno **residual** del activo al día siguiente (lo que no explican el mercado ni los factores). $T$: número de días. Con IC verdadero pequeño, el de un día se dispersa en torno a $1/\sqrt N$.

$$IR_{año} \approx \frac{\overline{IC}}{sd(IC_t)}\sqrt{252} \approx \overline{IC}\,\sqrt{252\,N}$$

- Ley fundamental de la gestión activa. $IR$: ratio de información anual. $N$: número de activos ordenados cada día (amplitud = $252\,N$ si cada activo es una apuesta nueva cada día).

$$e_{i,t} = r_{i,t} - \hat\beta_i\,R_{m,t} - \hat\gamma_i\,F_t, \qquad x_{i,t} = c_{0,t} + c_{1,t}\,\hat\beta_i + c_{2,t}\,\hat\gamma_i + u_{i,t}, \qquad w_{i,t} \propto u_{i,t}$$

- $\hat\beta_i$, $\hat\gamma_i$: beta y carga en el factor, ajustadas con datos anteriores. Los pesos proporcionales a los residuos $u_{i,t}$ quedan con igual dinero largo y corto, y sin exposición al mercado ni al factor.

## Reglas prácticas
- Reportar una señal nueva con: IC medio, su error, su caída con el horizonte y la rotación de su cartera.
- Medir el IC contra retornos **residuales**: contra retornos completos, los movimientos del mercado tapan lo que la señal predice (0.0048 frente a 0.0087).
- Neutralizar mercado y factores: la misma reversión solo "neutral en dólares" tiene Sharpe 0.71; neutralizada, 3.09.
- Reportar también el IC por rangos, por año y por grupo de activos, para ver si la ventaja vive en un solo periodo o rincón.
- Recortar puntajes extremos (por ejemplo a 3 desviaciones) antes de estandarizar.
- Fijar las elecciones (la ventana de la señal) con datos viejos y mirar los nuevos una sola vez: en el ejemplo, la mejor de seis ventanas se eligió por suerte y era peor que la fijada de antemano.
- La ley fundamental vale antes de costos y con residuos independientes. Los residuos reales comparten factores ocultos, y los límites de peso impiden seguir los puntajes al pie de la letra.
- La velocidad de operación se fija con la vida media de las señales y el costo de operar; las señales rápidas se operan junto con lentas.
- Comprobar la correlación de una señal nueva con las que ya se tienen: una que repite a otra añade poco.
- Medir cada día las exposiciones reales de la cartera, no solo el objetivo neutral.

## Errores comunes
- **Dejar el mercado y los factores dentro de la señal.**
- **Medir el IC contra retornos completos.**
- **Juzgar una señal por unas semanas.** Solo el 58 % de los días tiene IC positivo.
- **Creer la ley fundamental después de costos.** Da 3.10 para la reversión, y su Sharpe después de costos es −0.05 con apenas un millón de dólares por lado.
- **Ponderar las señales por su IC antes de costos.** Pesos iguales conservan un Sharpe de 1.21 frente a 0.78, porque se apoyan más en la señal lenta, que opera menos.
- **Dejar que una cartera operada con lentitud se encoja** sin reescalarla: deja de ser comparable.

## Qué cambia en HQ
- Alcance: el módulo describe carteras largo-corto de cientos de acciones. Con las reglas actuales de Lestard (sin cortos, pocos ETF) **no se puede operar así**. Lo que se aprovecha es el método de investigación.
- `motor/` (métricas de señal): antes de convertir una idea en regla de operar, medir su poder de ordenación: IC medio con su error, proporción de días con IC positivo, caída del IC con el horizonte y rotación implícita. Con 7 ETF el IC diario es ruidosísimo ($1/\sqrt 7 \approx 0.38$), y el motor debe decirlo.
- `motor/` (plantillas): una estrategia se separa en dos piezas evaluables por separado, la **señal** (puntaje) y la **construcción** (cómo el puntaje se vuelve posición y con qué velocidad se opera). Así se ve dónde se pierde la ventaja.
- `motor/` (costos): la lección central coincide con la ficha 60: evaluar primero el costo de equilibrio. Una señal con Sharpe 3 antes de costos puede valer cero.
- `motor/` (veredicto): el conteo de intentos incluye las variantes de ventana de la señal. El ejemplo de las seis ventanas es un caso de prueba pequeño del efecto de selección.
- `consejo/`: la ficha de hipótesis declara horizonte, rotación esperada y con qué señales existentes podría estar correlacionada.
- Largo plazo: si algún día se amplía el universo a acciones, este módulo y los de factores (37 a 41) son el punto de partida.

## Funciones del código del curso que se reutilizan
- `alpha_basic.py` — puntaje estandarizado e IC de un ejemplo pequeño. Test de referencia.
- `example.py:zscore` — estandariza los puntajes de un día entre activos. Se reutiliza.
- `example.py:ic_days` — IC de cada día. Se reutiliza para las métricas de señal.
- `solution_1.py:ranks`, `solution_1.py:ic_days` — IC por rangos. Se reutiliza.
- `example.py:neutral` — neutraliza puntajes frente a betas y cargas por regresión entre activos. Referencia.
- `example.py:book` — construye la cartera largo-corto a partir de los puntajes. Referencia (no aplicable sin cortos).
- `example.py:slower` — posición que se mueve solo una fracción hacia el objetivo cada día. Se reutiliza para reducir rotación.
- `example.py:costs` — costo de las operaciones de la cartera con el modelo del módulo 60. Referencia.
- `example.py:true_ic` — IC verdadero del mercado simulado a partir de sus parámetros. Para validar las métricas de señal.
- `solution_2.py:first_component` — primer componente principal de los residuos (factor oculto). Conecta con el módulo 37.

## Preguntas abiertas
- ¿Qué versión de "ordenar activos" tiene sentido con 7 ETF y solo posiciones largas? Probablemente rotación entre pocos activos, con un error estadístico mucho mayor.
- Ampliar el universo (más ETF de sectores, o acciones) aumenta la amplitud, pero exige datos sin sesgo de supervivencia (ficha 24) y más costo de datos.
- Los módulos 37 (PCA y factores), 41 (zoológico de factores) y 57 (aprendizaje automático) completan este tema.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El arbitraje estadístico tal como lo describe el módulo exige vender en corto y operar muchos activos a la vez. Levantar la regla de "sin cortos" es una decisión de negocio.
