---
modulo: 43
titulo: "Hidden Markov Models and Regime Switching"
nivel: advanced
parte: "Part 10: Regimes"
url: "https://www.quantfinancetogo.com/course/part-10/module-43-hidden-markov-models-and-regime-switching"
prioridad: B
para: [estrategias, riesgo, motor]
requiere: [18, 22, 24, 36, 37, 42]
archivos: [spell_length_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 43 — Hidden Markov Models and Regime Switching

## Idea central
Un régimen de mercado (tranquilo o agitado) no se ve directamente y tiende a durar. Un modelo oculto
de Markov lo sigue usando solo los retornos y esa persistencia: el régimen de mañana depende solo del
de hoy, y cada día muestra un retorno sacado de la distribución de su régimen. El **filtro hacia
adelante** actualiza cada día la probabilidad de cada régimen con el retorno nuevo y usa solo el
pasado, así que sirve para decidir en el momento. El **suavizador** usa también los días posteriores:
da la imagen más clara, la de un historiador, y por eso mismo **no se puede usar en un backtest**.

## Fórmulas

$$P = \begin{pmatrix} p_{11} & p_{12} \\ p_{21} & p_{22} \end{pmatrix}, \qquad P(s_{t+k} = j \mid s_t = i) = \left(P^{k}\right)_{ij}$$

- $s_t$: estado del día $t$. $p_{ij}$: probabilidad de pasar del estado $i$ hoy al $j$ mañana. Cada fila suma 1.

$$E[D_i] = \frac{1}{1 - p_{ii}}$$

- $D_i$: duración de una racha en el estado $i$ (100 días con 0.99; 25 días con 0.96). La duración más frecuente es un solo día.

$$w_1 = \frac{p_{21}}{p_{12} + p_{21}}, \qquad \lambda = p_{11} + p_{22} - 1$$

- $w_1$: proporción de largo plazo del estado 1. $\lambda$: ritmo al que la cadena olvida su punto de partida (como $\alpha + \beta$ en GARCH).

$$r_t \mid s_t = j \ \sim\ N(\mu_j,\ \sigma_j^{2})$$

- Cada estado tiene su media y su desviación estándar.

$$a_t(j) = \sum_i \alpha_{t-1}(i)\,p_{ij}, \qquad \alpha_t(j) = \frac{a_t(j)\,\varphi_j(r_t)}{c_t}, \qquad c_t = \sum_j a_t(j)\,\varphi_j(r_t), \qquad \ln L = \sum_t \ln c_t$$

- Filtro hacia adelante: predecir con la matriz y corregir con la densidad $\varphi_j$ del retorno de hoy (regla de Bayes).
- $\alpha_t(j)$: probabilidad del estado $j$ dados los retornos **hasta** el día $t$. $c_t$: factor de escala del día; la suma de sus logaritmos es la log-verosimilitud.

Además: el suavizador (pasada hacia atrás) da la probabilidad de cada estado con **todos** los días; el algoritmo de Viterbi da la secuencia de estados más probable en conjunto; y Baum-Welch ajusta los parámetros alternando ambos pasos (un caso de máxima verosimilitud).

## Reglas prácticas
- Para decidir y para backtests: solo probabilidades **filtradas**. Las suavizadas miran el futuro.
- Guardar cada etiqueta de régimen con la fecha en que se calculó: un modelo reajustado con datos nuevos puede reetiquetar el pasado.
- Escalar el filtro en cada paso (dividir por $c_t$); sin escala, los números se van a cero o a infinito en pocos cientos de días.
- La memoria ayuda mucho: en la simulación, etiquetar cada día por separado acierta el 86.5 %; el filtro, el 95.1 %; el suavizador, el 97.6 %.
- El filtro reacciona con retraso: cruza 0.5 una mediana de un día después del cambio a agitado, y no detecta el 8 % de las rachas agitadas por ser demasiado cortas.
- La duración de las rachas se estima mal con una sola serie: para una verdadera de 100 días, los ajustes van de 78 a 138.
- Al reetiquetar estados hay que permutar filas **y** columnas de la matriz, y también las medias y desviaciones.
- Un punto de partida habitual: dos estados (tranquilo y volátil), a menudo con colas gruesas dentro de cada uno.
- El modelo sin regímenes que hay que batir es GARCH (módulo 36).
- Tras un año, el estado inicial ya no dice nada sobre el estado actual.

## Errores comunes
- **Usar probabilidades suavizadas en un backtest.** En el ejercicio 5, la regla con la suavizada llega a un Sharpe de 1.07 (igual que conocer el estado verdadero) y la regla honesta con la filtrada, a 0.79.
- **Correr el filtro sin escalar.**
- **Leer las etiquetas suavizadas como una trayectoria.** No son la secuencia más probable; para eso está Viterbi.
- **Permutar solo las filas de la matriz al reetiquetar.**
- **Fiarse de la duración de racha de un solo ajuste.**
- **Esperar que el filtro cambie el primer día agitado.**

## Qué cambia en HQ
- `motor/` (prueba de truncamiento): es justo la defensa contra el error principal del módulo. Un filtro de régimen calculado con todos los datos (suavizado, o ajustado con el historial completo) cambia al cortar el futuro y la hipótesis se rechaza. Añadir un caso de prueba con este ejemplo.
- `motor/` (plantillas): plantilla de "filtro de régimen" que recibe solo probabilidades filtradas, con parámetros ajustados en la ventana de entrenamiento del walk-forward y aplicados en la de operación.
- `motor/` (simulación): generador de mercados con dos regímenes ocultos, como segundo banco de pruebas junto al GARCH. Una hipótesis de régimen debe encontrar los regímenes puestos ahí, y no encontrarlos donde no los hay.
- `motor/` (veredicto): una estrategia con filtro de régimen se compara contra la misma estrategia sin filtro y contra un filtro simple de volatilidad (EWMA o GARCH). Si no les gana, el modelo oculto no aporta.
- `registro.db`: guardar con cada etiqueta de régimen su fecha de cálculo y la versión de los parámetros.
- `consejo/`: número de estados, distribución dentro de cada estado y ventana de ajuste son parámetros; cada combinación probada es un intento.

## Funciones del código del curso que se reutilizan
- `spell_length_basic.py` — duración media de una racha. Test de referencia.
- `example.py:stationary` — proporciones de largo plazo de la cadena. Se reutiliza.
- `example.py:simulate` — simula la cadena oculta y sus retornos. Base del generador de regímenes del motor.
- `example.py:forward` — filtro hacia adelante con escala; devuelve probabilidades filtradas y log-verosimilitud. Núcleo; referencia para la implementación propia.
- `example.py:backward`, `example.py:smooth` — pasada hacia atrás y probabilidades suavizadas. Solo para análisis, nunca para operar.
- `example.py:viterbi` — secuencia de estados más probable. Para análisis.
- `example.py:baum_welch` — ajuste de parámetros. Referencia.
- `example.py:spells`, `example.py:delays` — rachas detectadas y retraso del filtro tras un cambio. Se reutilizan como métricas del filtro.
- `solution_2.py:filter_step` — un paso del filtro a mano. Test.
- `solution_5.py:positions_filtered`, `solution_5.py:positions_smoothed` — la misma regla con probabilidad filtrada y suavizada. Caso de prueba: el motor debe rechazar la segunda.

## Preguntas abiertas
- ¿Un filtro de dos estados sobre SPY aporta algo frente a un filtro simple de volatilidad reciente? Es una hipótesis candidata, con su costo en intentos.
- Cada cuánto reajustar los parámetros y con cuánta historia, dado que las rachas duran semanas o meses.
- El módulo 42 (mezclas y agrupamiento) es la base sin memoria; el 44 (filtro de Kalman) es la misma idea para un estado que cambia de forma continua.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- Un límite que dependa del régimen filtrado reacciona en días al inicio de una fase agitada, pero con el retraso y los fallos de detección que mide el módulo.
