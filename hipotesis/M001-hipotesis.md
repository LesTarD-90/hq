# M001 — Hipótesis: cruce alcista de EMA 9 sobre VWAP en SPY, 5 minutos, solo largos

Escrita el 30-nov-2026 por Claude (claude.ai), antes de correr nada. Fuente: `hipotesis/M001-fuente.md`.
Este archivo es el texto que se sella. Después de sellado no cambia.

## Patrón
Cuando la EMA de 9 velas cruza por encima del VWAP de la sesión, el precio sigue subiendo lo
suficiente, antes de volver a cerrar bajo la EMA 9, como para pagar los costos.

## Por qué existiría
El VWAP es el precio promedio que pagaron los que operaron ese día. Con el precio reciente por encima,
los compradores del día van ganando y eso puede atraer más compras (impulso dentro del día). Es una
razón débil: el cruce es conocido por todos y las medias móviles operan mucho, así que los costos
pesan.

## Datos
- SPY, velas de 5 minutos ajustadas por dividendos, tal como las entrega `motor.datos.cargar`.
- Tramo de trabajo completo: 2016-01-04 → 2024-11-27. El tramo reservado no se toca.
- "Sesión" = las barras que comparten `fecha`. La barra 0 de la sesión es la primera de ese día.
- **"Última barra de la sesión" se define por el reloj, no por los datos** (corrección del 30-nov, antes
  de sellar): es la barra cuyo `inicio` marca las 15:55, o las 12:55 en una media jornada programada.
  Las medias jornadas programadas son una lista fija de fechas del calendario de la bolsa, conocida de
  antemano, que va escrita al final de este archivo y como constante en el código. La estrategia no
  puede decidir que una barra es la última mirando si existe la siguiente: eso sería mirar el futuro.
- Si una sesión termina antes de esa hora por un hueco en los datos o un cierre no programado, la regla
  4 no se activa ese día y la posición puede quedar abierta hasta la sesión siguiente. Se cuenta cuántas
  veces pasa y se reporta; no se corrige.

## Indicadores (2)
- **VWAP de sesión.** Precio típico `tp = (h + l + c) / 3`. En la barra k:
  `VWAP[k] = suma(tp × v) / suma(v)`, sumando desde la barra 0 de la sesión hasta k. Se reinicia cada
  sesión. Si el volumen acumulado es 0, esa barra no da señal.
- **EMA 9 del cierre.** `EMA[k] = 0.2 × c[k] + 0.8 × EMA[k−1]`, con `EMA[0] = c[0]` en la primera
  barra de todos los datos. Es continua: **no** se reinicia cada sesión.

## Reglas exactas
Todo se decide al cierre de la barra k, con datos hasta k. El motor aplica la posición en la barra k+1.

1. **Cruce alcista en k:** `EMA[k] > VWAP[k]` y `EMA[k−1] <= VWAP[k−1]`, con k y k−1 en la misma
   sesión. La barra 0 de una sesión nunca da cruce.
2. **Entrada:** si la posición es 0, hay cruce alcista en k, k no es la última barra de la sesión y el
   índice de k dentro de la sesión es mayor o igual que `barras_sin_entrar` → posición 1.
3. **Salida por EMA:** si la posición es 1 y `c[k] < EMA[k]` → posición 0. Se evalúa desde la barra
   siguiente a la de entrada.
4. **Salida por cierre del día:** en la última barra de cada sesión la posición es siempre 0. Nunca
   queda comprada de un día para otro.
5. **Reentrada:** solo con un cruce alcista nuevo. Un cruce que cae en una barra bloqueada por
   `barras_sin_entrar` se pierde; no se entra tarde.
6. **Cruce bajista:** no abre nada (sin cortos). No es una salida por sí mismo.
7. La posición solo vale 0 o 1. No hay toma de ganancia, ni stop en porcentaje, ni tamaño variable.

## Precisiones (30-nov, antes de sellar; responden a 4 preguntas de Claude Code)
1. **Barra de entrada.** Es k, la barra en cuyo cierre se decide el 1. La salida por EMA (regla 3) se
   evalúa desde el cierre de k+1. En la propia k no se evalúa: se entra aunque `c[k] < EMA[k]`.
2. **Salida y cruce nuevo en la misma barra.** Con posición 1, si en k se cumple `c[k] < EMA[k]` y además
   hay cruce alcista, la decisión es 0. La salida manda y ese cruce se pierde.
3. **Índice de la barra dentro de la sesión: por reloj.** La barra i es la que empieza a las
   9:30 + 5·i minutos. Con `barras_sin_entrar = 6` no hay entradas en barras que empiecen antes de las
   10:00. Si faltan barras al principio del día, las que existen conservan su índice de reloj.
4. **"k−1" y "barra 0".** k−1 es la barra anterior en los datos, y tiene que ser de la misma `fecha`. La
   primera barra con datos de cada día nunca da cruce, sea cual sea su hora.
5. **VWAP sin definir.** El cruce exige VWAP definido en k y en k−1. Si en alguna de las dos el volumen
   acumulado es 0, no hay cruce.
6. **Solo sesión regular.** La estrategia supone barras con inicio entre 9:30 y 15:55. Si los datos
   traen barras fuera de ese horario, no se sella: se para y se decide antes.

## Variantes (2 intentos, ni uno más)
| Variante | `barras_sin_entrar` | Qué significa |
|---|---|---|
| A | 0 | Cruce puro, como lo describe la fuente |
| B | 6 | Sin entradas en las 6 primeras barras (cierres de 9:35 a 10:00). Primera entrada posible: cierre de las 10:05. Es la recomendación de la propia fuente |

La longitud 9 de la EMA no se varía. Cualquier otro cambio es una hipótesis nueva.

## Horizonte y cuánto operaría
- Intradía: de minutos a horas, nunca más de una sesión.
- No se sabe cuánto opera hasta correrla. La fuente declara 87 operaciones al año en MES con largos y
  cortos. Aquí se reporta el número real.

## Cómo se mide
- **Veredicto:** el del motor, juego C, sin cambios. Costos de `config/motor.yaml`, sin cambios.
- **Solo para describir** (no cambian el veredicto): entradas por año, porcentaje de días con más de
  3 entradas, duración media en barras, porcentaje del tiempo invertido, acierto, factor de beneficio,
  ganancia y pérdida promedio, y costo de equilibrio.

## Medias jornadas programadas (lista fija)
Cierres anticipados de la bolsa de Nueva York (13:00) dentro del tramo de trabajo. Son 16. Todas las
publica la bolsa con meses de antelación, así que usarlas no es mirar el futuro. Coinciden una por una
con las 16 sesiones de 42 barras que hay en los datos (inspección del 30-nov, sin gastar intentos).

| Motivo | Fechas |
|---|---|
| Viernes después de Acción de Gracias (8) | 2016-11-25, 2017-11-24, 2018-11-23, 2019-11-29, 2020-11-27, 2021-11-26, 2022-11-25, 2023-11-24 |
| Víspera del 4 de julio (5) | 2017-07-03, 2018-07-03, 2019-07-03, 2023-07-03, 2024-07-03 |
| Nochebuena (3) | 2018-12-24, 2019-12-24, 2020-12-24 |

En esas fechas la última barra es la de inicio 12:55. En cualquier otra fecha, la de inicio 15:55.

**Hueco conocido: 2019-08-12.** Los datos de ese día terminan en la barra de las 15:30 (faltan cinco
barras). No es media jornada. Se deja como está: ese día la regla 4 no se activa y, si la posición es 1
al cierre de las 15:30, sigue abierta hasta que la regla 3 o la regla 4 la cierren en la sesión
siguiente. Se reporta si ocurrió.

## Expectativa anotada antes de mirar
"No pasa" en las dos variantes: por costos y por no estar comprada de noche.
