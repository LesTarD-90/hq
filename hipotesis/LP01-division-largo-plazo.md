# LP01 — División de largo plazo: comparar repartos entre seis ETF

Escrita el 2-dic-2026 por Claude (claude.ai), antes de correr nada. Claude Code hace commit y no la edita.
Estado: **versión 4 (3-dic-2026), con las decisiones de Lestard incorporadas, incluida la de los datos.** Falta solo su
"sí" final para medir, cuando se pueda. No se puede correr todavía: faltan los dividendos (F3-11) y un motor
que maneje varios activos. Intentos gastados: 0.

## 1. Qué es y qué no es
No es una hipótesis de ventaja. No busca ganarle al mercado ni recibe "pasa" o "no pasa". Es una
**medición**: toma unos repartos fijos, escritos aquí antes de mirar, y muestra para cada uno cuánto
rindió, cuánto osciló y cuánto cayó, con las mismas fechas para todos.

HQ calcula y muestra. **El reparto lo decide Lestard.** Esto no es asesoría financiera, y HQ no manda
órdenes ni toca la cuenta de Schwab: la salida es una guía que Lestard ejecuta a mano.

## 2. Lo que ya decidió Lestard (2-dic-2026)
| Tema | Decisión |
|---|---|
| A qué dinero aplica | A la parte del bot (50 % del capital) y a la cartera real de Schwab, como guía manual |
| Posiciones | Solo largos. Sin margen ni cortos (regla 6) |
| Instrumentos | SPY, IXUS, QQQ, BIL, BND y GLD |
| Tope | Sin fijar. Quiere ver lado a lado el tope por clase de activo y el tope de 50 % por ETF |
| Máximo en acciones para comparar | 70 % (su plan viejo tenía 85 %). No es el definitivo |
| Punto de partida | Efectivo: ya vendió todo |
| Límite de caída de esta división | **Aprobado:** no usa el 10 % de la regla 5. Tendrá un límite propio, que Lestard fija después de ver las caídas históricas y simuladas de esta ficha (sección 7.1) |
| Regla 8 en comprar y mantener | **Aprobado:** sin stop individual, solo en esta división, con los controles de la sección 7.2 |
| Efectivo mínimo de 10 % | **BIL cuenta como efectivo** |
| Los cuatro repartos | **Aprobados** como están en la sección 3 |
| Rebalanceo | **Cada 3 meses, solo si los pesos están lejos del reparto** (sección 4) |
| Ejecución real | No autorizada hasta que Lestard apruebe los límites de riesgo definitivos |

Clases de activo: SPY, IXUS y QQQ son **acciones**; BIL es **casi efectivo** (letras del Tesoro de 1 a 3
meses); BND son **bonos**; GLD es **oro**.

## 3. Los cuatro repartos (fijos; no se retocan después de ver los números)
| # | Nombre | SPY | IXUS | QQQ | BIL | BND | GLD | Acciones |
|---|---|---|---|---|---|---|---|---|
| R1 | Plan viejo, en los ETF nuevos | 50 | 20 | 15 | 10 | 3 | 2 | 85 % |
| R2 | Solo SPY (la referencia) | 100 | 0 | 0 | 0 | 0 | 0 | 100 % |
| R3 | Tope por clase: 70 % en acciones | 41.18 | 16.47 | 12.35 | 20 | 6 | 4 | 70 % |
| R4 | El extremo que permite el tope de 50 % por ETF | 50 | 0 | 50 | 0 | 0 | 0 | 100 % |

De dónde sale cada uno:
- **R1** es el plan que Lestard tenía, cambiando VTI por SPY y VXUS por IXUS.
- **R3** es el mismo plan llevado a 70 % en acciones sin cambiar sus proporciones internas: las tres de
  acciones se reducen por igual (85 → 70) y las otras tres crecen por igual (15 → 30). No elige nada
  nuevo; solo aplica el tope.
- **R4** no es una propuesta. Está para mostrar qué deja pasar un tope de 50 % por ETF.

**Dos cosas que se ven sin correr nada, y que importan para la decisión del tope:**
1. **El tope de 50 % por ETF no cambia el plan viejo.** R1 ya lo cumple (su ETF mayor es SPY con 50 %).
   Ese tope solo prohíbe cosas como "todo en SPY".
2. **El tope por ETF no limita la concentración.** R4 lo cumple y está 100 % en acciones de EE. UU.,
   porque QQQ está casi entero dentro de SPY y los dos se mueven juntos. Un tope por clase de activo sí
   la limita.

## 4. Cómo se mide
- **Datos (decisión de Lestard, 3-dic-2026):** los precios son los de Schwab, que vienen ajustados por
  divisiones pero no por dividendos. Los dividendos salen de la otra fuente de HQ (la de `lab_velas`),
  que los tiene desde 2016. Con los dos se arma la serie de retorno total de cada ETF: precio de Schwab
  más cada dividendo en su fecha. Sin dividendos no se mide: en BIL y BND casi todo el rendimiento son
  los pagos.
- **Periodo:** del 4 de enero de 2016 al 27 de noviembre de 2024, unos 9 años, porque antes de 2016 no
  hay dividendos. El tramo reservado no se toca.
- **Contexto anterior a 2016 (solo informativo, no es parte de la medición):** con los precios de
  Schwab sin dividendos se puede mostrar cuánto cayó cada ETF en 2008 y en otras crisis. Sirve para
  ver la profundidad de una caída grande, no para comparar rendimientos.
- **Rebalanceo (decisión de Lestard):** se revisa cada 3 meses, al cierre de la primera sesión de
  enero, abril, julio y octubre. Solo se rebalancea si algún ETF está lejos de su peso del reparto.
  "Lejos" queda definido así, a falta de que Lestard diga otra cifra: **5 puntos porcentuales o más**
  de diferencia en cualquiera de los seis (por ejemplo, SPY en 55 % o más cuando su peso es 50 %).
  Si se cumple, los seis vuelven a los pesos del reparto; si no, no se toca nada. Entre revisiones los
  pesos derivan solos. Se cobra el costo del motor por cada activo. En R2 nunca hay rebalanceo.
- **Aportes:** no se modelan en esta versión. Se mide el reparto, no el plan de ahorro.
- **Referencia:** R2 (solo SPY). Las comparaciones son pareadas, con las mismas fechas.

Para cada reparto se reporta:
| Medida | Para qué sirve |
|---|---|
| Retorno anual compuesto, con su margen de error | Cuánto rindió y cuánta incertidumbre hay en esa cifra |
| Volatilidad anual y Sharpe | Cuánto osciló, y cuánto rindió por unidad de oscilación |
| Caída máxima histórica, y cuánto tardó en recuperarse (en sesiones y en meses) | Lo peor que pasó de verdad |
| Tiempo bajo el agua | Cuánto del periodo pasó la cartera por debajo de su máximo anterior, y el tramo más largo |
| Caídas de más de 10 %, 15 %, 20 %, 25 %, 30 % y 40 % | Cuántas hubo, cuánto bajaron y cuánto duraron. Es la tabla para elegir el límite de la división |
| Caídas sin recuperar al final del periodo | Para no contar como "recuperada" una caída que sigue abierta |
| Pérdida sobre el capital total del negocio | La misma caída vista desde todo el capital, con la división en su 50 % |
| Caída máxima simulada (percentil 95 al remuestrear por bloques) | Lo peor que pudo razonablemente pasar; la histórica es una sola muestra |
| Peor año calendario | Una cifra fácil de recordar |
| Diferencia frente a R2, con su margen de error | Si la diferencia con tener solo SPY se distingue del azar |
| Cuánto del riesgo aporta cada ETF | Un ETF con 50 % del peso puede aportar 70 % del riesgo |
| Rotación, costo y número de rebalanceos | Cuántas de las revisiones trimestrales acabaron en rebalanceo, y cuánto costó |

La caída se calcula sobre el valor de toda la división frente a su máximo anterior, con dividendos y
costos incluidos.

**Qué significa una caída de la división para el capital total.** Es solo aritmética, con la división
en 50 % del capital y suponiendo que el otro 50 % no se mueve; no es un resultado de ninguna prueba.

| Caída de la división | 10 % | 15 % | 20 % | 25 % | 30 % | 40 % | 50 % |
|---|---|---|---|---|---|---|---|
| Efecto en el capital total | −5 % | −7.5 % | −10 % | −12.5 % | −15 % | −20 % | −25 % |

Aparte, una sola vez para los seis ETF:
- **Tabla de correlaciones** de retornos mensuales en todo el periodo.
- **La misma tabla solo en los peores meses de SPY** (el décimo inferior). Es la que importa: la
  diversificación que desaparece cuando el mercado cae no protege.

## 5. Cuántos intentos gasta
Cuatro, uno por reparto, en un conjunto de datos nuevo (los seis ETF en diario). No se ahorran por no
ser una hipótesis de ventaja: elegir un reparto después de ver cuál salió mejor también es elegir
entre intentos (principio 3 de la Biblia).

## 6. Lo que esta medición no puede decir
- **Son unos 9 años y un solo tipo de mercado**: tasas bajas casi todo el tiempo, una caída rápida
  (2020) y un año en que acciones y bonos cayeron juntos (2022). No hay una crisis larga como la de 2008.
  El contexto de precios anterior a 2016 la muestra para SPY, QQQ, BND, BIL y GLD, sin dividendos; IXUS
  empieza en 2012.
- **El rendimiento de BIL depende de las tasas de interés** de cada momento. El de 2016 a 2021, casi
  cero, no es el de hoy.
- **El pasado de las correlaciones no es una promesa.** La de acciones y bonos cambió de signo en 2022.
- **Que un reparto haya rendido más no lo hace mejor.** R2 y R4 casi seguro rindieron más en este
  periodo, porque las acciones de EE. UU. fueron lo que más subió. La pregunta que responde la tabla es
  cuánto riesgo hubo que aguantar por ese rendimiento.

## 7. Reglas del negocio que toca
| Regla | Cómo queda en esta ficha |
|---|---|
| 5, caída máxima de 10 % por división | **Excepción aprobada por Lestard (2-dic-2026).** La división de largo plazo tendrá su propio límite, que se fija después de ver los resultados (7.1) |
| 5, efectivo mínimo de 10 % | Sigue vigente, y **BIL cuenta como efectivo** (decisión de Lestard). R1 lo cumple justo (10 %) y R3 con margen (20 %) |
| 6, sin margen ni cortos | Vigente entera |
| 8, stop en toda orden | **Excepción aprobada por Lestard (2-dic-2026)**, solo para comprar y mantener en esta división (7.2) |
| 10, carrera larga | Vigente. Revisión por trimestres y años |
| 11, probar antes de usar | Vigente. Ningún reparto se adopta solo por haber rendido más en el pasado |

R2 y R4 se miden aunque no cumplan reglas de operación (no llevan nada de efectivo): son referencias
para comparar, no carteras que se puedan adoptar.

### 7.1 Régimen de riesgo del largo plazo (aprobado por Lestard)
- La división de largo plazo tiene un régimen de riesgo propio, distinto del de las estrategias que
  operan seguido.
- El límite general de 10 % de caída no obliga a vender en esta división.
- Esta ficha mide cuánto, cada cuánto y por cuánto tiempo cayó cada reparto, para que Lestard pueda
  fijar un límite propio con números delante.
- El límite definitivo lo aprueba Lestard. HQ no lo fija, no lo cambia y no elige un reparto.
- Ningún límite es una garantía de pérdida máxima.
- Queda por decidir qué pasa cuando se alcance ese límite (aviso, revisión, reducir acciones). También
  es de Lestard.

### 7.2 Excepción a la regla 8 (aprobada por Lestard)
- Las posiciones de comprar y mantener de esta división no llevan una orden de stop individual.
- La excepción no alcanza a las estrategias que operan seguido, a las opciones ni a ninguna otra
  división.
- A cambio, el riesgo se vigila con controles a nivel de ETF, de clase de activo y de la división
  entera. HQ avisa; no vende, no manda órdenes y no toca la cuenta de Schwab.

**Controles que se proponen** (las frecuencias son una propuesta, no algo ya decidido; se construyen
en la fase 5, no con esta ficha):
| Control | Cada cuánto | Qué hace HQ |
|---|---|---|
| Caída desde el máximo | Diario | Registra y avisa |
| Peso de cada ETF y de cada clase de activo | Diario | Avisa si pasa del tope |
| Efectivo mínimo | Diario | Avisa si baja del mínimo |
| Desviación de los pesos frente al reparto | Diario | Informa |
| Volatilidad de la división | Semanal | Informa si cambia mucho |
| Correlaciones entre los ETF | Mensual | Avisa si la diversificación se pierde |
| Revisión del reparto | Trimestral | La hace Lestard |
| Rebalanceo | Trimestral, si los pesos están lejos | Propone el ajuste; lo ejecuta Lestard |

## 8. De dónde salen los métodos
Capítulos 10 a 12 del libro gratuito y módulos 11 a 13 del curso (covarianza y correlación,
diversificación, frontera eficiente). Funciones de referencia para los tests:
`modulo-11/solution_5.py:cov_matrix`, `modulo-11/solution_5.py:mix_variance`,
`modulo-12/solution_3.py:average_corr`, `modulo-12/solution_3.py:equal_weight_vol` y
`modulo-13/solution_2.py:min_variance_weights`. Las fichas de esos módulos todavía no están escritas.

No se usa un optimizador para elegir pesos. Un optimizador necesita estimar el rendimiento futuro de
cada ETF, y esa estimación es tan incierta que los pesos "óptimos" cambian por completo con pocos
datos más. Como dato informativo, y sin que sea un reparto a elegir, el informe puede mostrar dónde
cae cada uno de los cuatro en el plano de riesgo y rendimiento.

## 9. Qué hace falta para correrla
1. **Datos:** los precios de los seis ya están (F3-10, Schwab). Faltan los dividendos desde 2016 y
   armar con ellos la serie de retorno total (F3-11). Lestard tiene que escribir en el servidor la llave
   de datos de HQ.
2. **Motor de varios activos:** cargar series alineadas por fecha, posiciones como una tabla de pesos
   que suman 1, costos por activo, rebalanceo y las medidas de la sección 4. Instrucción aparte.
3. **La aprobación de Lestard** a esta ficha.

## Para decidir Lestard
Ya decidido el 2-dic-2026: las dos excepciones (reglas 5 y 8), que BIL cuenta como efectivo, los cuatro
repartos y el rebalanceo trimestral condicionado. Queda:
1. **La cifra de "lejos" para rebalancear.** Puse 5 puntos porcentuales, que es lo más habitual. Con esa
   cifra los ETF pequeños (BND, GLD) casi nunca disparan un rebalanceo por sí solos; lo disparan SPY,
   IXUS, QQQ o BIL. Si quieres otra cifra, dila antes de medir: probar varias gasta intentos.
2. **Un aviso sobre R1 y el efectivo.** Con BIL en 10 % exacto, R1 baja del mínimo en cuanto las
   acciones suben y BIL pierde peso, hasta el siguiente rebalanceo. La medición dirá cuánto tiempo
   pasó por debajo.
3. **Después de ver los números:** el límite de caída de la división, qué pasa cuando se alcance, y el
   reparto. Nada de eso se decide ahora.
4. **El "sí" para medir**, cuando estén los datos y el motor. Gasta 4 intentos de un conjunto nuevo.
