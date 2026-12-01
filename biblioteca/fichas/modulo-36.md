---
modulo: 36
titulo: "Volatility Clustering and GARCH"
nivel: advanced
parte: "Part 8: Models and Signals"
url: "https://www.quantfinancetogo.com/course/part-8/module-36-volatility-clustering-and-garch"
prioridad: B
para: [riesgo, motor, estrategias]
requiere: [8, 11, 17, 18, 22, 23]
archivos: [garch_step_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, exercise_4.py, solution_4.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 36 — Volatility Clustering and GARCH

## Idea central
Los movimientos grandes del mercado vienen en grupos: a un día agitado le siguen días agitados, y a
uno tranquilo, tranquilos. El **signo** del retorno de mañana sigue siendo una moneda al aire, pero su
**tamaño** se puede pronosticar. El modelo GARCH(1,1) fija la varianza de mañana con tres partes: un
nivel de largo plazo, una parte del retorno al cuadrado de hoy y una parte de la varianza de hoy.
Después de un golpe, la varianza extra se desvanece poco a poco hacia el nivel de largo plazo. Incluso
con choques normales, los retornos de un modelo así tienen colas gruesas.

## Fórmulas

$$r_t = \sigma_t\,z_t, \qquad \sigma_{t+1}^{2} = \omega + \alpha\,r_t^{2} + \beta\,\sigma_t^{2}$$

- $r_t$: retorno del día $t$ (media ≈ 0). $z_t$: choque de media 0 y varianza 1. $\sigma_t$: desviación estándar del día $t$.
- $\omega \ge 0$, $\alpha \ge 0$, $\beta \ge 0$. Con $\omega = 0$, $\alpha = 1-\lambda$ y $\beta = \lambda$ es el EWMA del módulo 8.

$$\bar\sigma^{2} = \frac{\omega}{1 - \alpha - \beta} \qquad (\alpha + \beta < 1)$$

- Varianza de largo plazo. Con $\alpha + \beta = 1$ (EWMA) no existe: un golpe nunca se desvanece.

$$E_t\!\left[\sigma_{t+h}^{2}\right] - \bar\sigma^{2} = (\alpha+\beta)^{h-1}\left(\sigma_{t+1}^{2} - \bar\sigma^{2}\right), \qquad t_{1/2} = \frac{\ln 0.5}{\ln(\alpha+\beta)}$$

- $\alpha + \beta$: persistencia. $t_{1/2}$: vida media de un golpe de volatilidad (34 días con 0.98).

$$\kappa = \kappa_z\,\frac{1 - (\alpha+\beta)^{2}}{1 - (\alpha+\beta)^{2} - (\kappa_z - 1)\,\alpha^{2}}$$

- Curtosis de los retornos. $\kappa_z$: curtosis del choque (3 si es normal). Mayor que $\kappa_z$ siempre que $\alpha > 0$.

$$\ell = -\frac{1}{2}\sum_{t=1}^{n}\left[\ln\!\left(2\pi\,\sigma_t^{2}\right) + \frac{r_t^{2}}{\sigma_t^{2}}\right]$$

- Log-verosimilitud con choques normales. Los parámetros se eligen para maximizarla.

$$\mathrm{Var}_t\!\left(\sum_{h=1}^{k} r_{t+h}\right) = k\,\bar\sigma^{2} + \left(\sigma_{t+1}^{2} - \bar\sigma^{2}\right)\frac{1 - (\alpha+\beta)^{k}}{1 - (\alpha+\beta)}$$

- Varianza de los próximos $k$ días. La regla de la raíz es el caso particular en que hoy está en el nivel de largo plazo.

$$VaR_{c,\,t+1} = q_c\,\sigma_{t+1}$$

- VaR que sigue a la volatilidad. $q_c$: cuantil del choque (2.326 normal al 99 %; mayor con choques de cola gruesa).

## Reglas prácticas
- Diagnóstico estándar: Ljung-Box sobre los retornos **al cuadrado**. En datos con rachas sale enorme; con volatilidad constante, no.
- La prueba de Ljung-Box simple sobre los retornos rechaza de más cuando hay rachas (11 % en vez de 5 %): no leer eso como memoria en los retornos.
- Ajustar con los retornos en porcentaje, no en decimales, para que los tres parámetros tengan tamaños parecidos.
- Leer la persistencia $\alpha + \beta$, no $\alpha$ y $\beta$ por separado: sus errores se compensan (correlación −0.90) y la suma se mide mucho mejor.
- Diez años dan un ajuste razonable; dos años no: la vida media estimada va de 8 a 89 días para una verdadera de 34.
- En índices amplios la persistencia ajustada suele estar cerca de 1: los golpes se desvanecen en semanas o meses.
- Desde un día agitado, la regla de la raíz exagera la volatilidad de los próximos días; desde uno tranquilo, se queda corta.
- Con choques de cola gruesa, usar una t para el choque: ajusta mucho mejor y da un cuantil de VaR mayor (2.58 frente a 2.33 al 99 %).
- Tras un buen ajuste, los residuos (retorno dividido por su desviación ajustada) ya no tienen memoria en sus cuadrados, pero siguen teniendo colas gruesas.
- Juzgar un VaR por dónde caen sus cruces, no solo por cuántos son: los de una línea constante vienen agrupados (4.8 % de probabilidad el día después de un cruce, frente al 1 % prometido).
- EWMA con 0.94 es la alternativa sin ajuste: reacciona rápido, pero no tiene nivel de largo plazo.
- En acciones, las caídas suben la volatilidad más que las subidas del mismo tamaño; existen variantes del modelo para eso.

## Errores comunes
- **Buscar memoria en los retornos con Ljung-Box simple cuando hay rachas.**
- **Usar la regla de la raíz desde la volatilidad de hoy.**
- **Fiarse de un ajuste con dos años.**
- **Leer $\alpha$ y $\beta$ por separado.**
- **Esperar que la curtosis medida coincida con la del modelo.** La exacta es 11 y diez años miden 6.
- **Usar el cuantil normal con choques de cola gruesa.** La línea se cruza el 1.46 % de los días en vez del 1 %.
- **Ajustar en decimales con pasos del mismo tamaño para todo.**
- **Juzgar un VaR solo por el número de cruces.**

## Qué cambia en HQ
- `motor/` (diagnóstico de datos): Ljung-Box sobre retornos al cuadrado y un GARCH(1,1) ajustado por símbolo, con su persistencia y vida media. Es descripción de los datos; no cuenta como intento de estrategia.
- `motor/` (simulación): los mercados simulados para calibrar y probar ya usan GARCH con t; este módulo es su referencia. El generador sirve también como modelo nulo "con rachas pero sin ventaja".
- `motor/` (métricas): VaR y ES condicionados a la volatilidad del día (histórico filtrado: cada retorno pasado se escala por la razón entre la volatilidad de hoy y la de su día), y la prueba de si los cruces se agrupan.
- `motor/` (pronóstico): pronóstico de volatilidad a $k$ días con la fórmula de la varianza acumulada, para comparar con la regla de la raíz en los informes.
- `motor/` (pruebas): cuando una hipótesis afirma memoria en los retornos, la prueba se hace con errores que toleran rachas (bootstrap por bloques o errores robustos), no con Ljung-Box simple.
- `consejo/`: "filtro de régimen" es una hipótesis como cualquier otra. Un filtro por volatilidad pronosticada debe batir al modelo sin regímenes, y cada umbral probado cuenta como intento.

## Funciones del código del curso que se reutilizan
- `garch_step_basic.py` — un paso de la varianza con los números del ejemplo (día de −4 % → 1.378 %). Test de referencia.
- `example.py:simulate` — simula un GARCH(1,1) con choques normales o t. Referencia para comprobar el generador del motor.
- `example.py:garch_var` — varianzas día a día dados los parámetros. Se reutiliza como test.
- `example.py:ll_bell`, `example.py:ll_t` — log-verosimilitud con choques normales y con t. Referencia.
- `example.py:fit`, `example.py:newton`, `example.py:slopes` — ajuste por máxima verosimilitud con Newton y pasos acotados, sin dependencias externas. Referencia para el ajuste del motor.
- `example.py:acf`, `example.py:ljung_box` — mismas utilidades del módulo 23, aplicadas a los cuadrados.
- `example.py:t_quantile`, `example.py:bell_quantile`, `example.py:t_tail` — cuantiles y colas para el VaR. Se reutilizan.
- `solution_3.py:forecast`, `solution_3.py:horizon_sd` — pronóstico de la varianza y desviación acumulada a $k$ días. Se reutilizan.
- `solution_4.py:shocks_left` — residuos estandarizados tras el ajuste. Para el diagnóstico.

## Preguntas abiertas
- ¿La persistencia de SPY, QQQ e IWM es estable entre periodos o cambia con el régimen? Conecta con el módulo 43.
- Variantes asimétricas (las caídas pesan más): ¿vale la pena la complejidad para ETF de índice?
- En 5 minutos hay un patrón horario de volatilidad (apertura y cierre) que hay que quitar antes de ajustar.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- Un límite de pérdida diaria fijo se cruza en racimos durante las rachas agitadas; uno que escala con la volatilidad pronosticada reparte sus cruces de forma pareja.
- La volatilidad de mañana es de lo poco que se puede pronosticar con datos diarios; el tamaño de posición es donde ese pronóstico se puede usar.
