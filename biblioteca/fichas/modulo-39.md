---
modulo: 39
titulo: "Momentum and the Four Factor Model"
nivel: advanced
parte: "Part 9: Anomalies and Factor Investing"
url: "https://www.quantfinancetogo.com/course/part-9/module-39-momentum-and-the-four-factor-model"
prioridad: A
para: [estrategias, motor, largo_plazo]
requiere: [14, 20, 21, 24, 38]
archivos: [momentum_signal.py, four_factor.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 39 — Momentum and the Four Factor Model

## Idea central
Momentum es el efecto de que lo que rindió bien en el último año tiende a seguir rindiendo algo mejor
por un tiempo. El factor de momentum compra a los ganadores recientes y vende en corto a los
perdedores; añadido a los tres factores del módulo 38 da el modelo de cuatro factores, que separa
"exposición a momentum" de habilidad real. El lado peligroso: después de un mercado en caída, los
perdedores son sobre todo activos de beta alta, así que un rebote brusco hace **estrellarse** al
factor. Su beta frente al mercado cambia de signo según venga el mercado de caer o de subir. El módulo
trabaja con un mercado simulado y no afirma nada sobre las causas en mercados reales.

## Fórmulas

$$S_{i,t} = \sum_{k=2}^{12} r_{i,\,t-k}$$

- $S_{i,t}$: señal de momentum del activo $i$ al inicio del mes $t$. $r_{i,t-k}$: su retorno mensual de hace $k$ meses.
- Suma los meses de $t-12$ a $t-2$: **se salta el mes más reciente** y siempre termina antes del mes que se va a operar.

$$MOM_t = \bar r_{t}^{\,ganadores} - \bar r_{t}^{\,perdedores}$$

- $MOM_t$: retorno del factor en el mes $t$. Los promedios son sobre el décimo superior e inferior según la señal.

$$MOM_t = a + b\,r^{mercado}_t + e_t \qquad \text{(ajustada por separado tras un año en caída y tras un año en subida)}$$

- $b$: beta del factor frente al mercado. En la simulación: −0.22 tras un año en caída y +0.22 tras un año en subida.

$$r^{fondo}_t = \alpha + \beta_{M}\,MKT_t + \beta_{S}\,SMB_t + \beta_{V}\,HML_t + \beta_{W}\,MOM_t + \varepsilon_t$$

- Regresión de cuatro factores sobre retornos mensuales por encima del efectivo. $MKT$, $SMB$, $HML$: mercado, tamaño y valor (módulo 38). $\alpha$: lo que las cuatro exposiciones no explican.

## Reglas prácticas
- La señal debe terminar antes del periodo que ordena (módulo 24). Usar el retorno que se quiere predecir da un backtest perfecto e inútil.
- La convención 12-2 (doce meses, saltando el último) evita mezclar momentum con la reversión de muy corto plazo.
- El premio es pequeño y aparece solo en promedio, sobre muchos activos y muchos meses: un mes de un activo es casi todo ruido.
- Un premio estable no es un premio seguro: en la simulación, los 30 peores meses de 600 suman −176 %, frente a +280 % del total.
- Vigilar la beta del lado de momentum a lo largo del tiempo: se vuelve negativa tras un mercado en caída, y ahí está el riesgo de rebote.
- Más activos promedian el ruido propio de cada uno, pero no quitan los desplomes: esos vienen de la exposición al mercado de los dos lados.
- Antes de llamar "alfa" a una idea de selección, comprobarla contra los cuatro factores: puede ser momentum disfrazado. El fondo de ganadores del ejemplo muestra alfa con $t = 2.7$ sobre tres factores y cero sobre cuatro.
- Una cartera de momentum se reordena cada mes y cambia muchos componentes: los costos de operación pesan (módulo 60).

## Errores comunes
- **Tomar un premio estable por uno seguro.**
- **Suponer una sola beta para momentum.** Un número para todos los meses esconde el riesgo del rebote.
- **Llamar alfa a la exposición a momentum.**
- **Ordenar con datos del mismo mes del retorno.**
- **Esperar que más activos eliminen los desplomes.**

## Qué cambia en HQ
- `motor/` (plantillas): una plantilla de señal de momentum con ventana y salto configurables, y con el desfase temporal aplicado por el motor (la prueba de truncamiento del módulo 24 lo verifica).
- `motor/` (métricas): toda hipótesis reporta su beta frente a SPY en dos regímenes, tras 12 meses de mercado en caída y tras 12 meses en subida, además de la beta global. Una beta que cambia de signo se marca.
- `motor/` (métricas): reportar qué parte del resultado total viene de los peores y de los mejores meses, y el retorno de la estrategia en los meses en que el mercado rebota tras una caída.
- `motor/` (veredicto): antes de aceptar una ventaja como nueva, hacer la regresión contra una referencia sencilla de momentum (y de mercado). Si el alfa desaparece, la hipótesis es "momentum conocido", no un hallazgo.
- `consejo/`: las ideas del usuario de "rupturas" y la rotación de ETF por momentum de TAAIT Mercados son versiones largas (sin la pata corta) de este factor. Se formulan con la convención de la señal por escrito y con el filtro de tendencia como parte de la hipótesis, no como ajuste posterior.
- Datos: con 7 ETF en `lab_velas.db` no se puede formar deciles; la versión viable es rotación entre pocos ETF, con un error estadístico mucho mayor que el del ejemplo de 500 acciones. El motor debe reportarlo.
- Costos: la rotación mensual se evalúa con su número de cambios por año y su costo de equilibrio.

## Funciones del código del curso que se reutilizan
- `momentum_signal.py` — cálculo de la señal 12-2 para seis activos de ejemplo. No define funciones: sirve como test de referencia de la plantilla de señal.
- `four_factor.py` — la regresión de cuatro factores con números de ejemplo. Test de referencia.
- `example.py:ols` — mínimos cuadrados con varias variables (coeficientes y estadísticos t). Se unifica con el del módulo 21 y se usa para la regresión contra factores.
- `solution_1.py:market` — simula un mercado de acciones con deriva propia que cambia despacio. Banco de pruebas: el motor debe encontrar el momentum que se puso ahí.
- `solution_1.py:wml` — retorno de ganadores menos perdedores para una fracción dada (décimo, quinto…). Se reutiliza como referencia.
- `solution_2.py:momentum` — simulación larga del factor. Para medir la variabilidad del premio entre muestras.
- `solution_2.py:windows` — ventanas móviles de una serie. Utilidad general.

## Preguntas abiertas
- ¿Hay momentum medible, después de costos y fuera de muestra, en la rotación entre los ETF del universo? Es una de las primeras hipótesis candidatas para el consejo.
- Momentum en series de tiempo (cada activo contra su propio pasado, con filtro de tendencia) frente a momentum relativo (ordenar activos): el módulo cubre el relativo.
- Cómo medir el riesgo de rebote sin pata corta: una cartera solo larga de ganadores sufre menos el desplome del factor, pero hereda la caída del mercado.
- Los módulos 40 y 41 (calidad, baja volatilidad y el "zoológico de factores") suben la vara para cualquier factor nuevo: revisar su criterio de $t > 3$.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El riesgo de una estrategia de momentum se concentra en pocos meses de rebote del mercado. Un límite de caída calculado con meses normales lo subestima.
