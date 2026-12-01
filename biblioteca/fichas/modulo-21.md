---
modulo: 21
titulo: "Fitting a Line to Returns"
nivel: intermediate
parte: "Part 6: Evidence from Data"
url: "https://www.quantfinancetogo.com/course/part-6/module-21-fitting-a-line-to-returns"
prioridad: B
para: [motor, estrategias, largo_plazo]
requiere: [11, 14, 17, 19, 20]
archivos: [fit_line_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, exercise_5.py, solution_5.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 21 — Fitting a Line to Returns

## Idea central
Ajustar una recta entre dos series de retornos mide cuánto sigue una a la otra: la pendiente es la
beta, la ordenada es el alfa y el R² dice qué parte de las oscilaciones explica la recta. Lo difícil
es saber cuánto fiarse. Las barras de error habituales suponen que los residuos son independientes de
un día a otro y del mismo tamaño en días tranquilos y agitados; cuando eso falla, la recta parece
más segura de lo que es. El módulo da los errores robustos (White y Newey-West) y dos advertencias:
el alfa es muchísimo más difícil de medir que la beta, y una recta entre **precios** encuentra
vínculos que son puro azar.

## Fórmulas

$$y_t = \alpha + \beta\,x_t + \varepsilon_t, \qquad \hat\beta = \frac{\sum_t (x_t - \bar x)(y_t - \bar y)}{\sum_t (x_t - \bar x)^{2}}, \qquad \hat\alpha = \bar y - \hat\beta\,\bar x$$

- $x_t$: retorno del mercado el día $t$. $y_t$: retorno del activo. $\varepsilon_t$: ruido. El sombrero marca un valor estimado.

$$\hat\beta = \frac{\mathrm{Cov}(x, y)}{\mathrm{Var}(x)} = \rho\,\frac{\sigma_y}{\sigma_x}$$

- $\rho$: correlación. Una beta alta puede venir de un vínculo fuerte o de un activo que simplemente oscila más.

$$R^{2} = 1 - \frac{\sum_t e_t^{2}}{\sum_t (y_t - \bar y)^{2}} = \rho^{2} \ \text{(con una sola variable)}$$

- $e_t$: residuo del día $t$.

$$s^{2} = \frac{\sum_t e_t^{2}}{n - 2}, \qquad SE(\hat\beta) = \frac{s}{\sqrt{\sum_t (x_t - \bar x)^{2}}}, \qquad SE(\hat\alpha) \approx \frac{s}{\sqrt n}$$

$$\hat b = (X^{\top}X)^{-1}X^{\top}y$$

- Varias variables: $X$ tiene una columna de unos y una por variable.

$$\text{sesgo de } \hat\beta = \gamma\,\beta_{f \mid x}$$

- Variable omitida: $\gamma$ es su pendiente verdadera y $\beta_{f\mid x}$ su beta frente al mercado. El sesgo no desaparece con más datos.

$$SE_{White}(\hat\beta) = \frac{\sqrt{\sum_t (x_t - \bar x)^{2}\,e_t^{2}}}{\sum_t (x_t - \bar x)^{2}}$$

$$\mathrm{Var}_{NW} = \frac{\sum_t h_t^{2} + 2\sum_{j=1}^{L} w_j \sum_t h_t\,h_{t-j}}{\left(\sum_t (x_t - \bar x)^{2}\right)^{2}}, \qquad h_t = (x_t - \bar x)\,e_t, \quad w_j = 1 - \frac{j}{L+1}$$

- Newey-West con $L$ rezagos. Con $L = 0$ es el error de White.

## Reglas prácticas
- Regresar siempre retornos sobre retornos, nunca precios sobre precios.
- Revisar los residuos antes de creer las barras de error: autocorrelación de un día, correlación de sus cuadrados con el cuadrado de la variable, curtosis, y sensibilidad a quitar o añadir los días más extremos.
- Para una correlación verdadera de cero, la medida con $n$ días cae dentro de $\pm 1.96/\sqrt n$ el 95 % de las veces.
- Si el ruido crece en los días grandes del mercado, usar el error de White: el error simple cubre el 83 % en vez del 95 %.
- Con retornos solapados de $h$ días, usar Newey-West con al menos $h - 1$ rezagos. Regla general: $L = 4\,(n/100)^{2/9}$ (7 para 1 260 días). Aun así se queda algo corto.
- Mejor todavía que corregir: usar retornos que no se solapan.
- El alfa necesita décadas: un alfa verdadero de 0.02 % diario con ruido de 1.2 % diario requiere unos 57 años para llegar a $t = 2$.
- Añadir una variable nunca baja el R² en los mismos datos, así que el R² no dice si la variable pertenece al modelo.
- Un R² de 0.02 puede describir un vínculo real y uno de 0.25 puede ser azar.

## Errores comunes
- **Recta entre niveles de precios.** Con activos sin relación, el 89 % de las rectas "pasa" la prueba, con una mediana de $\lvert t\rvert$ de 10.7. Sobre retornos pasa el 5 %, como debe.
- **Leer un R² alto como prueba de que la beta es correcta, o de ganancias.**
- **Omitir una variable que se mueve con el mercado.** La beta absorbe su efecto (1.48 en vez de 1.2 en el ejemplo).
- **Usar el error simple con ruido que cambia de tamaño o que se arrastra entre días.** Con retornos de 20 días solapados, el error simple es casi cuatro veces menor que el real y sus intervalos cubren el 40 %.
- **Creer que se midió un alfa con pocos años.**
- **Dejar que unos pocos días extremos decidan la pendiente.** Tres días inventados entre 507 mueven la beta casi tres errores estándar.
- **Olvidar que la recta ajustada se ve mejor en sus propios datos que la verdadera.**

## Qué cambia en HQ
- `motor/` (métricas): la regresión de una estrategia contra su referencia (alfa y beta, ya implementada) reporta errores de Newey-West por defecto y los cuatro diagnósticos de residuos. El alfa se muestra siempre con su intervalo, y con los años que harían falta para distinguirlo de cero.
- `motor/`: una función única de mínimos cuadrados con errores simple, White y Newey-West, usada por todas las pruebas que la necesitan (factores del módulo 39, reversión del 35, autocorrelación del 23).
- `motor/` (validación de hipótesis): cualquier hipótesis que se apoye en una regresión declara si usa retornos solapados. Si los usa, Newey-West con $h - 1$ rezagos como mínimo, o se rechaza.
- `motor/`: prohibido por diseño regresar niveles de precios; la plantilla solo entrega retornos a las funciones de regresión.
- `consejo/`: la crítica adversarial pregunta por variables omitidas ("¿esto es solo beta de mercado o de momentum?") y por días influyentes.
- Prueba de robustez estándar: recalcular la pendiente quitando los 5 días más extremos.

## Funciones del código del curso que se reutilizan
- `fit_line_basic.py` — pendiente, ordenada y R² de un ejemplo corto. Test de referencia.
- `example.py:fit_line`, `example.py:r_squared`, `example.py:se_beta` — ajuste, R² y error estándar simple. Test cruzado del motor.
- `solution_3.py:line_with_errors` — recta con errores estándar y estadísticos t. Referencia.
- `solution_4.py:slope_t_r2` — pendiente, t y R² para el experimento de precios contra retornos. Caso de prueba: el motor debe negarse a regresar niveles.
- `solution_5.py:newey_west_se` — error de Newey-West con $L$ rezagos. Referencia para comprobar la implementación del motor.
- `solution_2.py:sse` — suma de cuadrados de los residuos para una pendiente dada. Referencia.
- `project_starter.py:make`, `project_starter.py:fit` — generador de datos con ruido cambiante y ajuste con varios errores. Banco de pruebas.

## Preguntas abiertas
- Número de rezagos por defecto para datos diarios y para 5 minutos.
- ¿Conviene sustituir Newey-West por el bootstrap por bloques que el motor ya tiene, para tener un solo método de error?
- Los modelos de varios factores se usan en los módulos 37 a 41.
