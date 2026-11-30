---
modulo: 60
titulo: "Trading Costs and Market Impact"
nivel: expert
parte: "Part 14: Trading in Practice"
url: "https://www.quantfinancetogo.com/course/part-14/module-60-trading-costs-and-market-impact"
prioridad: A
para: [motor, ejecucion, estrategias]
requiere: [6, 19, 24, 59]
archivos: [impact_basic.py, example.py, exercise_1.py, solution_1.py, exercise_2.py, solution_2.py, project_starter.py]
leido: 2026-11-29
---

# Módulo 60 — Trading Costs and Market Impact

## Idea central
Cada operación cuesta algo, y un backtest que omite esos costos muestra ganancias que un operador real
habría pagado. El costo tiene dos partes: la mitad del spread entre compra y venta, que se paga
siempre, y el impacto de mercado, porque una orden grande consume las acciones disponibles cerca del
precio y lo empuja. El impacto por acción crece con la **raíz cuadrada** del tamaño de la orden
respecto del volumen diario. De ahí sale la capacidad de una estrategia: el capital a partir del cual
los costos se comen la ventaja. El costo de una orden es una estimación promedio: vale para muchas
órdenes, no para una en particular.

## Fórmulas

$$s = \frac{a - b}{M}, \qquad M = \frac{a + b}{2}$$

- $a$, $b$: mejor precio de venta (ask) y de compra (bid). $M$: precio medio. $s$: spread relativo. Una operación inmediata paga $s/2$; ida y vuelta, $s$.

$$\text{costo por acción} \approx \frac{s}{2} + Y\,\sigma\,\sqrt{\frac{Q}{V}}$$

- $Q$: acciones de la orden. $V$: acciones negociadas en un día. $\sigma$: volatilidad diaria. $Y$: constante de orden 1 (el curso usa 1).
- Diez veces más acciones multiplican el impacto por acción por $\sqrt{10} \approx 3.16$.

$$I_k = I_{pico}\,\sqrt{u_k}, \qquad I_{promedio} = \tfrac{2}{3}\,I_{pico} = I_{permanente}$$

- $u_k$: fracción de la orden ya ejecutada. El precio medio pagado es dos tercios del empuje final; el tercio restante se desvanece después de la orden.

$$IS = (P_{lleg} - P_{dec})\,q + (P_{ejec} - P_{lleg})\,q + (P_{fin} - P_{dec})\,(Q - q) + F$$

- Déficit de implementación de una compra: demora, ejecución, acciones que no se llenaron y comisiones.
- $P_{dec}$: precio al decidir. $P_{lleg}$: precio cuando la orden llega al mercado. $P_{ejec}$: precio medio de ejecución. $P_{fin}$: precio final. $q$: acciones ejecutadas de las $Q$ decididas. $F$: comisiones.

$$R_t = w_t\,r_t - \lvert w_t - w_{t-1}\rvert\left(\frac{s}{2} + Y\,\sigma\,\sqrt{\frac{\lvert w_t - w_{t-1}\rvert\,A}{D}}\right)$$

- Backtest con costos. $w_t$: posición como fracción del capital. $A$: capital. $D$: valor negociado en un día.

$$c^{*} = \frac{g}{\tau}, \qquad R_{neto}(A) = g - \frac{s\,\tau}{2} - Y\,\sigma\,m\,\sqrt{\frac{A}{D}}$$

- $g$: retorno bruto medio por día. $\tau$: unidades de capital operadas por día. $c^{*}$: costo de equilibrio por unidad operada. $m$: media de $\lvert w_t - w_{t-1}\rvert^{3/2}$.

$$A_0 = D\left(\frac{g - s\,\tau/2}{Y\,\sigma\,m}\right)^{2}, \qquad A^{*} = \tfrac{4}{9}\,A_0$$

- $A_0$: capacidad (capital donde el retorno neto llega a cero). $A^{*}$: capital que maximiza la ganancia en dólares; ahí el retorno neto es un tercio del que queda tras el medio spread.

## Reglas prácticas
- Medir el spread como proporción del precio, no en centavos: 2 centavos son 4 puntos básicos en una acción de $50 y 40 en una de $5.
- Una orden que cabe en las acciones disponibles al mejor precio paga solo el medio spread. La regla de la raíz vale para órdenes de tamaño apreciable.
- Antes de enviar una orden, estimar su costo con su tamaño como fracción del volumen diario, el spread y la volatilidad.
- Reportar cada backtest al capital con el que se piensa operar, junto con la rotación, el costo de equilibrio y el modelo de costos.
- Operar menos sube la capacidad: moverse solo una parte del camino hacia el objetivo cada día reduce mucho las unidades operadas con casi el mismo Sharpe antes de costos (en el ejercicio 2, de −0.19 a +0.41 después de costos).
- En una reasignación, comparar el costo esperado de cada cambio con su ganancia esperada; los cambios chicos se saltan.
- Llevar el déficit de implementación de cada orden real con sus partes (demora, ejecución, no llenado, comisión). En backtests, demora y ejecución juntas son el "deslizamiento".
- Reajustar el modelo de costos con las ejecuciones propias, porque spreads y volúmenes cambian.
- El impacto solo se ve en el promedio de muchas órdenes: en el 31 % de las órdenes simuladas el precio terminó por debajo del de llegada aunque todas lo empujaron hacia arriba.

## Errores comunes
- **Cobrar solo el medio spread.** A 5 millones de dólares deja +12.3 % anual; con el impacto, +2.5 %.
- **Cobrar el mismo costo por unidad a cualquier tamaño.** En el ejemplo sube de 12 a 34 puntos básicos entre 1 y 10 millones.
- **Escalar el impacto en proporción al tamaño.** Una recta cobra 200 puntos básicos donde la regla de la raíz cobra 63.
- **Contar el pico como el costo.** Una orden pareja paga en promedio dos tercios del empuje final.
- **Comparar spreads en centavos entre acciones de distinto precio.**
- **Operar toda la brecha hacia el objetivo cada día.**
- **Reportar un backtest a un solo tamaño.** La misma estrategia tiene Sharpe 0.54 a 1 millón y −0.11 a 10 millones.

## Qué cambia en HQ
- `motor/` (costos): un modelo de costos como pieza separada y configurable, que recibe el cambio de posición y devuelve el costo: medio spread + impacto por raíz + comisiones y cargos regulatorios. La fórmula de $R_t$ del módulo 24 lo llama en cada cambio.
- `motor/` (costos): con el capital actual, las órdenes son una fracción ínfima del volumen de SPY, QQQ o IWM, así que el impacto es casi cero y **domina el medio spread**. El término de impacto queda implementado desde ya para poder evaluar capacidad.
- `motor/` (métricas): cada hipótesis reporta rotación (unidades operadas por día y por año), costo de equilibrio $c^{*}$ y Sharpe antes y después de costos. Si $c^{*}$ está por debajo de un múltiplo prudente del costo estimado, el veredicto no puede ser "pasa".
- `motor/` (métricas): curva de capacidad — retorno neto y Sharpe a varios capitales (por ejemplo $1 mil, $10 mil, $100 mil, $1 millón). Enlaza directo con la meta de ingresos: una ventaja que solo existe con capital chico no escala.
- `motor/`: el spread se mide con datos reales (cotizaciones de compra y venta por símbolo y hora del día), no se supone. En la apertura y en ETF poco líquidos es mucho mayor.
- `motor/`: las estrategias intradía de alta rotación se evalúan primero por su costo de equilibrio; si no supera el medio spread medido, se descartan antes de gastar más cómputo.
- Ejecución (fase 5): registrar el déficit de implementación de cada orden en paper y después en real, y comparar con lo que supuso el backtest. Esa comparación es la que valida el modelo de costos.
- `consejo/`: toda ficha de hipótesis declara su rotación esperada.

## Funciones del código del curso que se reutilizan
- `impact_basic.py` — costo de una orden con medio spread e impacto por raíz, con los números del ejemplo. Test de referencia (1 % del volumen → 22 puntos básicos).
- `example.py:impact` — impacto por acción dada la fracción del volumen diario. Núcleo del modelo de costos; se reutiliza.
- `example.py:bp` — convierte a puntos básicos. Utilidad.
- `example.py:walk` y `solution_1.py:walk` — recorren un libro de órdenes simulado y devuelven el precio medio pagado. Solo referencia.
- `solution_1.py:power` — ajusta el exponente del costo frente al tamaño. Sirve para comprobar el modelo con ejecuciones propias más adelante.
- `example.py:net_returns` — retornos de la estrategia después de costos a un capital dado. Modelo para la curva de capacidad.
- `solution_2.py:positions` y `solution_2.py:net` — posición que se mueve solo una fracción hacia el objetivo, y su retorno neto. Plantilla para reducir rotación.
- `project_starter.py:trend_positions` — posiciones de una regla de tendencia para estudiar costos. Banco de pruebas.
- `example.py:sharpe` — se unifica con la métrica del módulo 9.

## Preguntas abiertas
- Spread real de cada ETF del universo por hora del día, y cómo conseguirlo (la fuente de datos gratuita puede no dar cotizaciones consolidadas).
- Costo efectivo de las órdenes fraccionadas a mercado del bróker: ¿se ejecutan al precio de compra o venta visible o con un margen adicional? Solo se sabe midiendo órdenes reales.
- Comisiones y cargos regulatorios vigentes del bróker: tomarlos de su página oficial al construir el modelo.
- Los módulos 59 (microestructura) y 61 (algoritmos de ejecución) amplían este tema; son prioridad C mientras las órdenes sean chicas.

**Para decidir Lestard (riesgo y tamaño de posición).** Lo que sigue son observaciones del módulo, no reglas: ninguna IA fija reglas de riesgo en HQ.

- El límite de deslizamiento que se fije para las órdenes a mercado conviene compararlo con el spread medido de cada símbolo: un límite por debajo del spread típico rechazaría órdenes normales.
