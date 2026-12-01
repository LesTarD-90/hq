# M001 — Ficha de fuente: "Cruce de VWAP y EMA 9" (video de @hottiger.jan)

Recibida el 30-nov-2026. La trajo Lestard como resumen en texto; no tenemos el video ni el código.
La escribe Claude (claude.ai). Claude Code hace commit y no la edita.
Formato: las cuatro partes de la sección 8 de `BIBLIA.md`.

## 1. Qué afirma
Comprar cuando la EMA de 9 velas cruza por encima del VWAP de la sesión, vender en corto cuando cruza
por debajo, y salir cuando una vela cierra al otro lado de la EMA 9, deja ganancia neta en velas de
3 minutos del futuro MES (Micro E-mini S&P 500).

Cifras que da la fuente (2 años, con comisiones):

| Métrica | Valor de la fuente |
|---|---|
| Retorno neto | +200.10 % (+$20,010 sobre una base que resulta ser $10,000) |
| Operaciones | 174 |
| Acierto | 55.8 % |
| Factor de beneficio | 2.17 |
| Sharpe / Sortino / Calmar | 1.80 / 2.72 / 4.00 |
| Caída máxima | −22.2 % |
| Ganancia / pérdida promedio | +$382.03 / −$221.38 |
| Simulación de cuenta fondeada ($50,000) | 85.9 % de aprobar, en 1,000 remuestreos |

## 2. Qué evidencia da
**Tipo:** resultado propio del autor, una sola corrida, hecha en la plataforma Roboquant. No es un
ejemplo elegido a mano ni una opinión, pero tampoco se puede reproducir con lo que publicó.

| Punto | Lo que encontramos |
|---|---|
| Coherencia de las cifras | Cuadran entre sí: 174 × $115 = $20,010; acierto y promedios dan el factor 2.17 |
| Número de operaciones | No cuadra con las reglas. En velas de 3 min ese cruce suele darse varias veces por semana o por día; 174 en 2 años es una cada 3 días. Hay filtros o reglas que no se cuentan |
| Regla de salida | Incompleta: solo hay salida por pérdida. No dice cuándo se toma la ganancia |
| Tamaño de la posición | No se dice. $382 de ganancia promedio son 76 puntos de MES con 1 contrato, así que usó varios |
| Fuera de muestra | No hay. Sin walk-forward y sin contar cuántas variantes se probaron antes |
| Simulación de cuenta fondeada | Remuestrea el mismo historial: hereda su sesgo |
| Caída frente a la cuenta fondeada | −22.2 % sobre $10,000 son al menos $2,220 |
| Cifras perdidas | El texto recibido perdió varios números (stop en porcentaje, comisiones, objetivo y pérdida máxima de la cuenta) |

Según la Biblia (principio 5 y regla 7): viene de una red social, así que vale como idea y no como dato.

## 3. Cómo se convierte en una hipótesis sellada
Está en `hipotesis/M001-hipotesis.md`. Cambios obligados frente a la fuente:

| La fuente | HQ | Por qué |
|---|---|---|
| Futuro MES | SPY | No tenemos datos de futuros; la regla 6 prohíbe el margen |
| Velas de 3 min | Velas de 5 min | Es lo que hay en `lab_velas.db` |
| Largos y cortos | Solo largos | Regla 6 y posiciones del motor entre 0 y 1 |
| Opciones con stop en % de la prima | No se prueba | Sin datos de opciones y la cifra del stop se perdió |
| 2 años | 2016-01-04 → 2024-11-27 (tramo de trabajo) | Estándar de la sección 6 |

Por esos cambios, un "no pasa" de HQ **no desmiente** las cifras de la fuente sobre MES: dice que la
versión que nosotros podemos operar no pasa. Lo que no se prueba: el lado corto, MES, 3 minutos y la
simulación de cuenta fondeada.

## 4. Reglas del negocio que toca
| Regla | Cómo la toca |
|---|---|
| 4 (máx. 3 indicadores) | Usa 2: VWAP y EMA 9 |
| 6 (sin margen ni cortos) | La fuente usa las dos cosas. La versión de HQ, ninguna |
| 7 (nunca redes sociales) | La fuente es un video de red social. Entra solo como idea a probar |
| 8 (stop en toda orden) | La salida es por cierre de vela bajo la EMA 9. No es una orden stop puesta en el bróker |
| 9 (máx. 3 intradía por día) | Puede dar más de 3 entradas en un día. Se mide; no se limita en la prueba |
| 11 (probar antes de usar) | Es lo que hace esta ficha |

## Para decidir Lestard
1. **Aprobar que se pruebe** (paso 2 del camino). Gasta 2 intentos en el conjunto SPY/5 min.
2. **Desventaja de partida.** La estrategia nunca queda comprada de un día para otro, y buena parte de
   la subida histórica de SPY ha ocurrido entre el cierre y la apertura. El criterio "mejor que tener
   el fondo" le va a costar. Mi expectativa, anotada antes de mirar: "no pasa".
3. **Roboquant.** Con su plan gratis se podría comprobar si las reglas publicadas dan de verdad 174
   operaciones en MES. Sería fuera de HQ, a mano y solo en demo.
4. **Futuros o cuentas fondeadas.** Probar la versión original exige cambiar la regla 6 y conseguir
   datos de futuros. Es decisión tuya; esta ficha no la propone.

---

## Nota de corrección (Claude, 2026-11-30, tras la crítica de Codex)
Tres afirmaciones de la sección 2 dicen más de lo que las cifras permiten. Quedan como sospechas:
- **"Hay filtros o reglas que no se cuentan."** Nuestra versión dio unas 300 operaciones al año frente
  a las 87 de la fuente, pero con otro instrumento, otro marco y sin cortos. Sin los datos ni el código
  de la fuente no se puede afirmar que omita filtros.
- **"Usó varios contratos."** Una ganancia media de $382 también es compatible con un solo contrato
  que gane en promedio unos 76 puntos.
- **"Solo hay salida por pérdida."** Salir cuando una vela cierra al otro lado de la EMA 9 también
  puede cerrar con ganancia, si el precio sigue por encima del de entrada.
