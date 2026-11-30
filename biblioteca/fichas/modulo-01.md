---
modulo: 1
titulo: "Returns"
nivel: beginner
parte: "Part 1: Money and Time"
url: "https://www.quantfinancetogo.com/course/part-1/module-1-returns"
prioridad: A
para: [motor, reportes]
requiere: []
archivos: [return_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, exercise_3.py, solution_3.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 01 — Returns

## Idea central
Un precio solo no dice cómo le fue a una inversión; hay que medir el cambio como proporción del valor
inicial. Los retornos simples se multiplican a lo largo del tiempo, no se suman, y por eso sumar
porcentajes da un resultado falso. El retorno logarítmico convierte esos productos en sumas. La regla
que ordena todo el módulo: **los retornos log se suman en el tiempo; los retornos simples se suman
entre activos de una cartera.**

## Fórmulas

$$R = \frac{S_1}{S_0} - 1$$

- $R$: retorno simple de un periodo (decimal: 10 % = 0.10).
- $S_0$: precio al inicio del periodo.
- $S_1$: precio al final del periodo.

$$1 + R_{total} = \prod_{t=1}^{n} (1 + R_t)$$

- $R_{total}$: retorno simple de los $n$ periodos juntos.
- $R_t$: retorno simple del periodo $t$.
- $1 + R_t$: factor de crecimiento del periodo $t$.

$$R_{sube} = \frac{1}{1 + R_{baja}} - 1$$

- $R_{baja}$: retorno de la caída (negativo).
- $R_{sube}$: retorno que devuelve el precio a donde estaba.

$$r = \ln(1 + R), \qquad R = e^{r} - 1$$

- $r$: retorno logarítmico (o de capitalización continua).
- $\ln$: logaritmo natural; $e \approx 2.718$.

$$r_{total} = \sum_{t=1}^{n} r_t$$

- $r_t$: retorno log del periodo $t$.

$$r \approx R - \frac{R^2}{2}$$

- Válida para movimientos pequeños; el retorno log siempre queda por debajo del simple.

$$A = \frac{1}{n}\sum_{t=1}^{n} R_t, \qquad G = \left(\prod_{t=1}^{n}(1+R_t)\right)^{1/n} - 1 = e^{\bar r} - 1$$

- $A$: media aritmética de los retornos simples.
- $G$: media geométrica, el retorno fijo que repetido $n$ veces da el crecimiento real.
- $\bar r$: media de los retornos log.

$$R_{año} = (1 + R_{periodo})^{k} - 1, \qquad R_{año} = (1 + R_{total})^{1/T} - 1, \qquad R_{año} = e^{252\,\bar r} - 1$$

- $k$: periodos por año (12 meses, 252 días de mercado).
- $T$: años que cubre $R_{total}$.
- $\bar r$: media diaria de los retornos log.

$$R_p = w_A R_A + w_B R_B, \qquad w_A + w_B = 1$$

- $R_p$: retorno simple de la cartera en un periodo.
- $w_A, w_B$: proporción del dinero en cada activo al inicio del periodo.

## Reglas prácticas
- En código y fórmulas, siempre decimales (0.05), nunca porcentajes (5).
- Para encadenar periodos: multiplicar factores `(1 + R)` o sumar retornos log. Nunca sumar retornos simples.
- Para estadística sobre series de precios (medias, volatilidad, escalar a un año): retornos log diarios.
- Para el retorno de una cartera en un periodo: retornos simples ponderados por los pesos.
- El crecimiento que de verdad se obtuvo es la media geométrica. La aritmética siempre es mayor o igual, y la diferencia crece con la volatilidad (módulo 10).
- Anualizar componiendo. El atajo "media diaria × 252" sobreestima cuando hay oscilaciones.
- Recuperar una caída exige más que la caída: −10 % → +11.1 %; −25 % → +33.3 %; −50 % → +100 %; −75 % → +300 %.
- Usar precios ajustados por splits y dividendos; sin ajuste, un split parece un desplome y falta el dividendo.
- 252 días de mercado por año es una convención, no un dato exacto.
- Un precio construido con retornos log nunca baja de cero.

## Errores comunes
- **Sumar porcentajes en el tiempo.** −50 % y +100 % "suman" +50 %, pero el dinero quedó igual. Se detecta comparando contra `precio_final / precio_inicial − 1`.
- **Medir la recuperación desde el precio equivocado.** La subida parte del precio bajo.
- **Llamar "crecimiento" a la media aritmética.** +100 % y −50 % promedian +25 % y el dinero no creció. Un fondo puede reportar +10 % de media anual y haber perdido.
- **Anualizar multiplicando o dividiendo.** 1 % mensual es 12.68 % anual; +50 % en 3 años es 14.47 % anual.
- **Mezclar retornos log entre activos.** La suma ponderada de logs no es el log de la cartera.
- **Tomar `ln(R)` en vez de `ln(1 + R)`.** Con R negativo da `nan`.
- **Leer un retorno log como porcentaje.** −0.69 es una caída de 50 %; hay que convertir con `e^r − 1`.

## Qué cambia en HQ
- `motor/`: una sola función de retornos para todo el motor. Internamente trabaja con retornos log para encadenar y con retornos simples para ponderar posiciones. Test obligatorio: el total encadenado debe coincidir con `precio_final / precio_inicial − 1`.
- `motor/` (métricas): el rendimiento anual de un backtest se reporta compuesto (geométrico). Si se muestra la media aritmética anualizada, va etiquetada como tal y nunca como "rendimiento".
- Reportes: toda caída máxima se acompaña de la subida necesaria para recuperarla.
- Datos: validar al cargar que los precios están ajustados (un salto diario mayor que un umbral sin noticia de split es una alerta, no un dato).
- Distinguir en el motor entre cartera rebalanceada cada periodo y comprar-y-mantener: dan totales distintos con los mismos activos (ejercicio 3).

## Funciones del código del curso que se reutilizan
- `return_basic.py:simple_return` — retorno simple entre dos precios. Trivial; se reescribe vectorizado en la fase 3.
- `solution_1.py:rise_to_undo` — subida que deshace una caída. Se reutiliza tal cual en reportes.
- `solution_2.py:total_return` — producto de factores menos 1. Base del encadenado; se reescribe con logs.
- `solution_2.py:per_year_from_total` y `solution_2.py:per_year_from_logs` — dos formas de anualizar que deben coincidir. Sirven como test cruzado del motor.
- `solution_3.py:mix_returns` — retornos diarios de una mezcla rebalanceada a pesos fijos. Modelo para carteras con rebalanceo.
- `solution_3.py:buy_and_hold_total` — total de comprar una vez y no tocar. Modelo para la referencia "comprar y mantener".
- `project_starter.py:report` — reporte de una serie de precios (total, medias, anualizado, peor y mejor periodo). Punto de partida del reporte de backtest; le falta la caída máxima.

## Preguntas abiertas
- ¿Qué frecuencia usa el motor por defecto (diaria, 5 minutos) y cómo se anualiza en intradía?
- La diferencia exacta entre media aritmética y geométrica se mide en el módulo 10 (lastre de volatilidad).
- Los dividendos: ¿la fuente de datos de la fase 3 entrega precios ajustados por dividendos o solo por splits?
