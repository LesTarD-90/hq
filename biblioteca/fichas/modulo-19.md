---
modulo: 19
titulo: "Estimates and Error Bars"
nivel: intermediate
parte: "Part 6: Evidence from Data"
url: "https://www.quantfinancetogo.com/course/part-6/module-19-estimates-and-error-bars"
prioridad: A
para: [motor, reportes, riesgo]
requiere: [6, 7, 9, 17]
archivos: [error_bar_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 19 — Estimates and Error Bars

## Idea central
Todo número medido con datos (un retorno medio, un Sharpe) sale de una sola muestra de días; otra
muestra daría otro número. El error estándar es el tamaño típico de ese desvío, y solo se achica con
la raíz del número de observaciones. La consecuencia central: **el riesgo se mide bien con pocos años
de datos y el retorno esperado no.** Cinco años de una estrategia con ventaja real todavía dan un
intervalo que incluye el cero. Cuando no hay fórmula, o los días dependen unos de otros, el error se
estima remuestreando los propios datos (bootstrap, y bootstrap por bloques).

## Fórmulas

$$SE(\bar r) = \frac{s}{\sqrt n}, \qquad s = \sqrt{\frac{1}{n-1}\sum_{t=1}^{n}(r_t - \bar r)^2}$$

- $\bar r$: media de los retornos diarios. $s$: desviación estándar medida. $n$: número de días.
- $SE$: error estándar de la media diaria. El de la media **anual** es $252 \times SE$ (no $\sqrt{252}$).

$$\bar r \pm k\cdot SE, \qquad k = 1.645\ (90\,\%),\ 1.960\ (95\,\%),\ 2.576\ (99\,\%)$$

- Intervalo de confianza. Con pocas observaciones se usa el cuantil de la t de Student con $n-1$ grados de libertad (2.093 para 20 días).

$$SD(s) \approx \sigma\sqrt{\frac{\kappa - 1}{4n}} \quad\left(= \frac{\sigma}{\sqrt{2n}}\ \text{en la normal}\right)$$

- $\sigma$: desviación estándar verdadera. $\kappa$: curtosis (3 en la normal, mayor con colas gruesas).

$$SE(d) \approx \sqrt{\frac{1 + d^{2}/2}{n}}, \qquad SE(SR_{anual}) \approx \frac{1}{\sqrt{\text{años}}}$$

- $d = \bar r / s$: Sharpe por día. $SR_{anual} = d\sqrt{252}$.

$$SE_{boot} = SD\left(\hat\theta^{*}_1, \hat\theta^{*}_2, \dots, \hat\theta^{*}_B\right)$$

- $\hat\theta^{*}_b$: el número de interés calculado en la remuestra $b$ (se sortean $n$ días con reposición).
- $B$: número de remuestras (unos miles). Los percentiles 2.5 y 97.5 dan el intervalo de 95 %.

$$r_t = \mu + \rho\,(r_{t-1} - \mu) + e_t, \qquad SD(\bar r) \approx \frac{\sigma}{\sqrt n}\sqrt{\frac{1+\rho}{1-\rho}}$$

- $\rho$: autocorrelación de un día con el anterior. $e_t$: sorpresa nueva e independiente.
- Con $\rho = 0.3$ el error verdadero es 1.36 veces el de la fórmula usual.

Bootstrap por bloques: se sortean días de inicio y se toman los $b$ días siguientes como bloque, hasta juntar $n$ días. Largo de partida: $b \approx n^{1/3}$ (unos 11 días para 1 260).

## Reglas prácticas
- Nunca reportar un Sharpe o un retorno medio sin su intervalo.
- Error del Sharpe anual con datos diarios ≈ $1/\sqrt{\text{años}}$: 0.58 con 3 años, 0.45 con 5, 0.32 con 10. Las colas gruesas casi no lo cambian en datos diarios.
- Más observaciones dentro de los mismos años (pasar de diario a 5 minutos) **no** achican el error del retorno medio anual; solo más años lo hacen. Sí mejoran la medición de la volatilidad.
- La volatilidad de 1 % diario se conoce con ~2 % de error tras cinco años; la media, con ~45 %. Por eso el tamaño de posición por volatilidad es confiable y la estimación de ventaja no.
- Cuatro veces más datos reducen el error a la mitad.
- Si los retornos tienen autocorrelación (precios que se actualizan lento, posiciones que se arman en varios días), usar bootstrap por bloques de 10 a 20 días. Bloques de un día repiten el error de la fórmula; bloques muy largos (100 días) vuelven a fallar y son más ruidosos.
- Para números sin fórmula (VaR, caída máxima, cualquier métrica compuesta), el bootstrap da el error.
- El "95 %" de un intervalo es de método: de muchos intervalos así construidos, el 95 % contiene la verdad.

## Errores comunes
- **Citar un Sharpe sin su barra de error.** Cinco años miden 0.67 con intervalo de −0.21 a 1.55.
- **Leer un intervalo de 95 % como "95 % de probabilidad de que la verdad esté aquí".**
- **Usar 1.96 con un puñado de observaciones.** Con 20 días cubre solo el 93.5 %.
- **Escalar el error de la media diaria con $\sqrt{252}$.** Esa regla es para la volatilidad; la media anual escala con 252.
- **Creer que los datos de alta frecuencia fijan la media.**
- **Tratar días dependientes como independientes.** Con $\rho = 0.3$, la fórmula da 0.029 % donde el error real es 0.038 %.
- **Bootstrap de días sueltos en una serie dependiente.** Llega solo al 74 % del error verdadero.

## Qué cambia en HQ
- `motor/` (métricas): cada métrica de un backtest sale con su intervalo de 95 %: retorno anual, Sharpe, volatilidad, caída máxima y tasa de acierto. Las que no tienen fórmula, por bootstrap.
- `motor/`: medir siempre la autocorrelación de lag 1 de los retornos de la estrategia. Si no es despreciable, cambiar automáticamente a bootstrap por bloques y anotarlo en el resultado.
- `motor/` (veredicto): una regla previa al DSR — si el intervalo del Sharpe incluye el cero, el resultado no puede ser "pasa".
- Expectativas: con los ~11 años de `lab_velas.db`, el error del Sharpe es ~0.30. Una hipótesis con Sharpe verdadero de 0.5 no se puede distinguir de cero. Que haya velas de 5 minutos no cambia esto.
- Reportes a Telegram y resumen semanal: Sharpe siempre como "0.67 (−0.21 a 1.55)".
- Semilla fija y número de remuestras configurables para que los intervalos sean reproducibles.

## Funciones del código del curso que se reutilizan
- `error_bar_basic.py` — error estándar e intervalo de la media con los números del ejemplo. Test de referencia.
- `solution_1.py:mean_se` e `solution_1.py:interval` — error estándar e intervalo de una media. Se reutilizan tal cual.
- `solution_2.py:coverage` — mide qué proporción de intervalos contiene la verdad. Para validar por simulación los intervalos del motor.
- `solution_3.py:sharpe_se` — error estándar del Sharpe anual dados el Sharpe y los años. Se reutiliza.
- `solution_4.py:bootstrap` — bootstrap genérico de una estadística cualquiera. Base de los intervalos sin fórmula.
- `example.py:block_boot` — bootstrap por bloques móviles con estadística, largo de bloque y generador configurables. Núcleo para series dependientes; se reutiliza casi tal cual.
- `solution_5.py:block_se` — error estándar por bloques. Test cruzado de `block_boot`.
- `example.py:ar1` y `solution_5.py:ar1_paths` — generan series con autocorrelación conocida. Banco de pruebas: el motor debe recuperar el error verdadero.
- `project_starter.py:boot` y `project_starter.py:make` — compara errores por fórmula y por bootstrap en días normales y de colas gruesas.

## Preguntas abiertas
- ¿Qué umbral de autocorrelación dispara el bootstrap por bloques? Propuesta: usarlo siempre, porque cuesta poco y evita la decisión.
- Largo de bloque para datos de 5 minutos (la dependencia intradía es más fuerte y hay efecto de hora del día).
- El módulo 58 afina el error del Sharpe con asimetría y curtosis; unificar ambas fórmulas en una sola función.
- El estimador de Newey-West se menciona como alternativa al bootstrap por bloques: ver si el módulo 21 lo desarrolla.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El tamaño de posición se apoya en la volatilidad medida (confiable), no en el retorno esperado (poco confiable). Coincide con la regla 3 del negocio, "capital antes que estrategia".
