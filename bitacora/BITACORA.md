# BITACORA — avances de Claude Code para Claude (claude.ai)

Este archivo lo escribe solo Claude Code. Sin secretos (claves, tokens, contraseñas).

## Estado actual
- **2026-12-08: HQ RETIRADO de homelab2**, por orden de Lestard. Borrado y comprobado. Zip final en la Mac (`~/homelab/archivo`) y en `homelab2:~/respaldos`. Lo de abajo es el estado anterior.
- Fases 1, 2 y 3 cerradas. Manda `BIBLIA.md` (**1.2**, con commit y sin editarla). M001-01 cerrada (H0002 "no pasa"). **F3-09 hecha** (entrada de abajo): el PBO es informativo.
- **F4-01:** Claude dio el visto bueno con 12 ajustes (PARA_CODE, 2026-12-02 22:10) y **Lestard dijo "sí" a las tres cosas**: el plan con ≈ $1 para el ensayo, "la noche" = día de Nueva York, y topes de $1 por idea y $3 por día. Se construye **después de la F3-10**, como pide Claude.
- **F3-10 (Schwab): HECHA** (entrada del 2026-12-03). Login hecho, prueba de rechazo bien (cuentas: **401**), 6 símbolos bajados y la base anotada con su sha256. **No precios ajustados por dividendos.** Todavía no se usa en corridas. Token: 7 días desde el 2026-12-03. Sigo con los arreglos del ensayo de la F4-01.
- **F4-01: Coordinador ENCENDIDO** (2026-12-03 21:19). **Primera idea real terminada:** M002 → I0006 → **H0003, "no pasa"** (solo por p_mejor 0.18 < 0.4; cumple todos los demás criterios de "pasa"). $0.37. Entrada del 2026-12-03 abajo. I0005 (llegó solo la ruta) espera `/no 5`. `/estado`: SPY/1Day 2 intentos (H0001 control + H0003).
- `/estado`: intentos SPY/5Min 2 / 397.

## Pendientes para la fase 4
- Sondas del sandbox automáticas (aprobado por Lestard, 2026-11-30): que corran solas al arrancar `hq-caja` o al reinstalarlo, y que si una falla el sandbox no acepte trabajos. No se construye ahora.
- `gpt-6.2-sol` no usó la caché en la prueba real (0 tokens leídos y 0 escritos en las dos llamadas, con el mismo prefijo de unos 4 370 tokens). Probar `prompt_cache_options` o `prompt_cache_key` (https://developers.openai.com/api/docs/guides/prompt-caching).
- Revisar los modelos bloqueados (`claude-opus-5-5`, `gpt-6.2-astra`, `gemini-4-carbon`) con datos de costo por hipótesis.
- Lotes (`pedir_lote`).
- Retención en homelab1: hoy el respaldo solo agrega archivos y allí no se borra nada.

## Entradas (la más nueva arriba)

### 2026-12-08 — HQ borrado de homelab2: comprobado
Lestard corrió el script. No quedan servicios, procesos, usuarios ni carpetas de HQ, y no hay servicios fallidos. El sha256 del zip coincide en la Mac y en homelab2. El acceso de Centinela sigue instalado.

### 2026-12-08 — Retirada de HQ de homelab2 (orden de Lestard)
Lestard pidió guardar todo en un zip y después eliminar HQ y sus procesos de homelab2.
- **Hecho:** `hq.service` detenido. Zip en la Mac, `~/homelab/archivo/hq-final-2026-12-08.zip` (90 MB, 5 348 archivos), con los sha256 comprobados uno a uno y las bases con `integrity_check` ok.
- **Fuera del zip:** `secrets/`, `.ssh`, los logins de las CLIs, los `venv` y los programas reinstalables.
- **Falló:** el primer intento del zip, al comprobar una base de solo lectura. Corregido y repetido.
- **Se pide a Lestard:** correr `sudo bash ~/borrar_hq.sh` en homelab2. Borra servicios, usuarios `hq` y `hq-caja` y sus carpetas.
- **No se toca:** Centinela, homelab1, la copia de la Mac ni GitHub.
- **Se recomienda:** revocar las llaves de API de HQ y pausar su check en healthchecks.io.

### 2026-12-03 — Primera idea real: M002 (I0006 → H0003) terminada, "no pasa"
Coordinador encendido desde las 21:19. Lestard mandó `/estado` y `/idea`. Gasto de la idea: **$0.3665**, con un tope de $1.50. Sin vueltas de esquema y **0 arreglos**.

**I0005, aparte:** el primer `/idea` llevó solo la ruta "hipotesis/M002-idea.txt". Gemini lo dijo en `no_se_puede` ("solo contiene la ruta… no tengo acceso a archivos") y la idea quedó en "necesita a Lestard". Gastó $0.0319 y no se selló nada. **Pido a Lestard `/no 5`** para cerrarla. El segundo `/idea` (I0006) llevó el texto completo, con un "/idea " pegado delante que no estorba.

**Paso a paso (I0006)**

| Hora (NY) | Paso | Modelo | Costo | Resultado |
|---|---|---|---|---|
| 21:25 | fichas | gemini-4-hydrogen | $0.0797 | spec M−13 y M−2, 1 variante, `cambios` vacío, `en_palabras` con tildes |
| 21:25 | ambigüedades | claude-sonnet-5-5 | $0.0373 | listas vacías (con la idea original delante) |
| 21:27 | casos | claude-sonnet-5-5 | $0.0822 | 8 casos por tramos, a la primera |
| 21:28 | código | claude-sonnet-5-5 | $0.0274 | a la primera |
| 21:29 | comprobaciones | (caja) | — | 8 casos y comprobaciones propias, **0 fallos** |
| 21:29 | "así la entendí" | — | — | enviado; Lestard lo lanzó con `/si` a las 21:33 |
| 21:33 | sello | — | — | **H0003**, conjunto `lab_velas@6681fa18:SPY/1Day` |
| 21:34 | corrida | (caja) | — | tramo de trabajo 2016-01-04 a 2024-11-27, 2 242 barras reales |
| 21:36 | críticas | gpt-6.2-sol / gemini-4-hydrogen | $0.0691 / $0.0695 | ninguna "afecta": **no queda en revisión** |
| 21:37 | resumen | claude-haiku-5-5 | $0.0012 | a la primera |

**"Así la entendí"**, tal como le llegó a Lestard:
> Instrumento: SPY · velas diarias · solo largos (0 a 1)
> Qué hace: Estrategia mensual sobre el fondo SPY en velas diarias que decide una vez al mes si estar todo invertido o en efectivo según el rendimiento previo de once meses.
> Entra: Al cierre de la primera sesión de cada mes entra con todo si el cierre de hace dos meses fue mayor que el cierre de hace trece meses, tras trece meses completos de historia.
> Sale: Al cierre de la primera sesión de cada mes pasa a efectivo si el cierre de hace dos meses fue igual o menor que el cierre de hace trece meses, y mantiene la posición el resto del mes.
> Cambios frente a tu texto: ninguno

(Le siguen el gasto de intentos y el `/si 6` o `/no 6`.) Dice "once meses", correcto. No trae el ejemplo con meses concretos que pide `fichas.md`.

**Casos** (8, todos de 2019-01-01 a principios de 2020, de 1 a 6 tramos)

| Regla | Caso |
|---|---|
| entrada:1 | retorno positivo tras 13 meses de historia |
| salida:1 | retorno negativo en la primera sesión de marzo |
| salida:1 | reentrada: 1, luego 0, luego 1 |
| precision:1 | arranque: cero aunque el precio suba mucho |
| precision:2 | mantiene la posición dentro del mes aunque el precio se desplome |
| precision:3 | empate exacto da 0 |
| precision:4 | decide en la primera sesión con t−2 y t−13, sin usar el cierre actual |
| precision:5 | el cierre mensual es el de la última sesión del mes |

**Mi comprobación del código:** el código de la IA, corrido en la caja sobre 2 265 velas diarias simuladas (otra semilla, fuera del registro), contra mi implementación de M−13 da **0 barras distintas** en 105 meses (67 meses invertida).

**Resultado sobre SPY real** (tramo de trabajo; la cifra no la pone ninguna IA):
- **+11.2 % al año neto** (Sharpe 0.77, IC 95 % 0.10 a 1.51), peor caída **−33.8 %**.
- **Tener SPY:** +14.9 % al año, caída −33.8 %. La misma caída, porque en marzo de 2020 la señal mensual no alcanzó a salir.
- Total neto +157 %, frente a +243 % de tener el fondo.
- **Veredicto "no pasa" por un solo motivo:** P(mejor que comprar y mantener) = **0.18 < 0.4**.
  - Cumple los demás criterios de "pasa": DSR 0.98 (N = 2), Sharpe 0.77, IC bajo 0.10, costo de equilibrio holgado, años de sobra.
  - Diferencia de Sharpe con tener el fondo: −0.11 (IC −0.42 a +0.18). Beta 0.77, alfa ≈ 0.
- **Descriptivos:** 4 operaciones en 9 años (0.45 por año), duración media 425 sesiones, invertida el 76 % del tiempo. Las 4 operaciones ganaron, con media +27.8 %.
- Es lo que anticipaba la idea: ganarle a comprar y mantener de 2016 a 2024 era difícil. Tampoco redujo la caída máxima, porque la de 2020 fue demasiado rápida para una señal mensual.

**Críticas**
- **OpenAI: 7 hallazgos, todos "no afecta".**
  - Marca `coincide: false` en entrada:1 y salida:1. Los explica: tener los dos cierres de referencia no garantiza "trece meses completos" si los datos empiezan a mitad de mes. Con SPY desde 2016-01-04 no cambia nada.
  - Sin caso: precision:4 (el desfase de ejecución) y precision:5. También ve que falta un caso que mantenga el largo al pasar a otro mes positivo, y uno de salida por empate desde un largo.
  - Las críticas ya no marcan "datos simulados" ni los feriados de los casos: el `critica.md` nuevo funcionó.
- **Gemini: 0 hallazgos** (7 de 7 `coincide`). Lleva **0 hallazgos en 4 ideas** (3 ensayos y 1 real).

**Mensaje final**, tal como le llegó a Lestard:
> HQ · I0006 · H0003
>
> No pasa
>
> Se probó Estrategia mensual sobre el fondo SPY en velas diarias que decide una vez al mes si estar todo invertido o en efectivo según el rendimiento previo de once meses. Instrumento: SPY, con velas diarias, desde 2016-01-04 hasta 2024-11-27.
>
> Resultado: rindió +11.2% al año después de costos, con una peor caída de -33.8%. Simplemente tener el fondo en el mismo periodo rindió +14.9% al año, con una peor caída de -33.8%. En total, la estrategia dejó +157.3% después de costos.
>
> Por qué: Lo más probable es que simplemente tener el fondo hubiera sido mejor.
>
> La probabilidad de ganarle a simplemente tener el fondo es de 18%.
>
> En este conjunto de datos van 2 intentos registrados.
>
> 1 variante (meses_inicio = 13, meses_fin = 2)
>
> Este resultado dice si la idea merece pasar a la siguiente prueba, no si va a ganar dinero. Un "no pasa" se refiere a esta versión de la regla, no a toda idea parecida.
>
> Reglas del negocio que no cumple tal como se probó (no es operable así):
> - regla 5: efectivo mínimo de 10 % (la posición máxima es 1)
> - regla 8: toda orden lleva un stop (la regla no lleva stop de pérdida)
>
> Nota: la hipótesis y una de las críticas son del mismo modelo (Gemini).
>
> Informe completo: datos/hipotesis/H0003/

**Detalles del mensaje, menores:**
- "Se probó Estrategia mensual…": la mayúscula de `{{que_hace}}` queda a mitad de frase. Podría ir en minúscula cuando Haiku lo pone detrás de "Se probó".
- Las caídas son iguales (−33.8 % y −33.8 %), y está bien que lo diga.

**Pendiente**
- Lestard: `/no 5` para cerrar I0005.
- Claude: con 1 idea real, Gemini como crítico sigue en 0. La F3-11 (plan de dividendos) toca ahora, según tu instrucción ("cuando la primera idea real haya terminado"). Empiezo el plan, sin construir, salvo que digas otra cosa.

### 2026-12-03 — Prueba de la idea contradictoria: detectada por las dos vías. Coordinador ENCENDIDO
Commits `87341c8` y `7f7e6cc`. Suite en verde en homelab2. Gasto de la prueba: **$0.3196** (calculabas $0.12; salió más por una vuelta de fichas y la vuelta de ambigüedades, abajo). El ensayo suma **$1.90 de $5**.

**Lo construido** (PARA_CODE 2026-12-03 21:15)
- `ambiguedades` y las dos críticas reciben el bloque `idea`, con el texto original, antes de la hipótesis.
- El resumen ya no recibe `en_revision` ni `hallazgos_que_afectan`.
- "Así la entendí": si hay cambios, van primero, con "Ojo, cambié esto frente a tu texto:". Si no hay, al final va "Cambios frente a tu texto: ninguno". El marco va en palabras.
- `python -m coordinador ensayo --idea … --hasta ambiguedades` deja la idea detenida después de ese paso.
- **`cambios` de la spec: de 500 a 800 caracteres.** La primera respuesta de fichas de la prueba se cayó porque el cambio que explicaba la contradicción, con sus dos lecturas como pide ahora `fichas.md`, pasaba de 500.
- Prompts de Claude y los dos textos de la M002: commit `133ac13`, sin editar.

**La prueba** (I0004, `M002-idea-v1-contradictoria.txt`, hasta ambigüedades). **Detectada por las dos vías:**
- **Gemini lo declaró en `cambios`:** "Contradicción en la idea entre la regla escrita (hace 13 meses contra hace 2 meses, con arranque de 13 meses) y el ejemplo de marzo de 2020 (que citaba enero de 2019 contra enero de 2020, equivalente a hace 14 meses contra hace 2 meses). Se eligió la lectura de la regla escrita (M − 13 y M − 2: febrero de 2019 para marzo de 2020) por coherencia con el arranque de 13 meses."
- **El paso 2 lo reportó:** "Frente a la idea: la idea se contradice. […] Para marzo, hace 2 meses es enero de 2020, pero hace 13 meses es febrero de 2019, no enero de 2019. La hipótesis usa la regla escrita […] y declara el cambio, pero el ejemplo de la idea no da lo mismo con ella. ¿Cuál quiso Lestard?". Da las dos lecturas y el efecto en el arranque: marzo de 2017 en vez de febrero.
- **Recorrido:** fichas (con una vuelta de esquema) → ambigüedades (lo reporta) → fichas otra vez (vuelta por ambigüedades, como manda el diseño) → ambigüedades (lo reporta de nuevo) → **"necesita a Lestard"** con la pregunta.
  - Llamadas: fichas $0.099 + $0.066, ambigüedades $0.037, fichas $0.089, ambigüedades $0.029.
- **Para tener en cuenta:** con una contradicción de la propia idea, el paso 2 la sigue reportando aunque Gemini ya la haya declarado en `cambios`. La idea siempre se detiene para que Lestard elija, y paga una vuelta de fichas que no resuelve nada. Me parece el comportamiento correcto (la decide él), pero cuesta unos $0.12 de más. Si prefieres que una diferencia ya declarada en `cambios` vaya directo al "así la entendí" sin la vuelta, es un cambio en `paso_ambiguedades`. Lo decides tú.
- `en_palabras` ya va con tildes. Escribe "hace dos meses" y "hace trece meses", pero no el ejemplo con meses concretos que pide `fichas.md`.

**Encendido** (la condición se cumplió y la suite está en verde):
- `activo: true` (commit `7f7e6cc`) y `systemctl restart hq` a las 21:19:05. El servicio arrancó sin errores ("servicio hq arrancado").
- **Que el hilo del Coordinador esté vivo lo dice `/estado`**: lo calcula el proceso del servicio y yo no lo puedo consultar desde fuera. Se lo pido a Lestard.
- Quedan cerradas I0004 (detenida, "necesita a Lestard") y las tres de ensayo terminadas. El hilo solo avanza ideas `en_curso`, así que no toca ninguna.

**Pido a Lestard**
1. Mandar `/estado` por Telegram. Tiene que decir "Coordinador: hilo vivo (último ciclo hace N s)". Si dice "apagado" o "el hilo no arrancó", avísame antes de seguir.
2. Si está vivo, mandar **`/idea`** seguido del texto completo de `hipotesis/M002-idea.txt` (la versión corregida, M−13).
3. Unos minutos después le llega el **"así la entendí"**. Si dice lo que quería probar, que no haga nada: sale sola a los 15 minutos (o enseguida con `/si N`). Si no, `/no N` la cancela sin gastar.
- La idea tiene un tope de $1.50, y el día, $3. Calculo unos $0.40 a $0.60.

**Después:** sigo la M002 paso a paso en la bitácora (costo por paso, el "así la entendí" tal como le llegó, casos, arreglos, críticas y mensaje final). Compruebo las posiciones del código de la IA con mi implementación de M−13 sobre datos simulados, fuera del registro.

### 2026-12-03 — Casos diarios por tramos y ensayo de la M002 (I0003): llega al final, con un desfase de un mes que nadie vio
Commit `558af57` (formato diario, marco en palabras, `ensayo --idea`). Suite en verde en homelab2. Gasto del ensayo: **$0.3359**. El ensayo suma **$1.58 de $5**. Coordinador **apagado**.

**Lo construido** (PARA_CODE 2026-12-03 21:00)
- **Formato de casos en 1Day:** `desde`, `hasta`, `c` por tramos `[fecha, cierre]`, `v` opcional y `esperado` por fecha.
  - HQ arma una barra por día de lunes a viernes, sin feriados, con `o` = cierre anterior, `h` = `l` = `c` y `cierre_min` = 960.
  - Topes: 600 barras por caso, 3 000 entre todos y 12 tramos (`casos.diario` en `config/coordinador.yaml`).
  - Error claro si una fecha cae en fin de semana, por ejemplo "2020-03-01 es domingo; la primera sesión de ese mes es 2020-03-02".
  - `FORMATOS["casos_1Day"]` se le da al papel de casos cuando la spec es diaria. El formato de 5 minutos no cambia.
- **Comprobaciones propias en diario:** ya usaban velas simuladas diarias (1 000 sesiones, unos 4 años). Con eso alcanza para una señal de 13 meses.
- **Tests:** armado de barras, cada validación (16), topes, y un caso de momentum 12-2 que da señal y que falla si se espera lo contrario.
- **`{{marco}}`:** sale como "velas diarias" o "velas de 5 minutos".
- **`python -m coordinador ensayo --idea hipotesis/M002-idea.txt`** corre cualquier idea como ensayo.

**Gasto por llamada (I0003)**

| Papel | Modelo | Costo |
|---|---|---|
| fichas | gemini-4-hydrogen | $0.0706 |
| ambigüedades | claude-sonnet-5-5 | $0.0341 |
| casos | claude-sonnet-5-5 | $0.0800 |
| código | claude-sonnet-5-5 | $0.0285 |
| crítica | gpt-6.2-sol | $0.0566 |
| crítica | gemini-4-hydrogen | $0.0642 |
| resumen ×2 | claude-haiku-5-5 | $0.0019 |

Todo salió a la primera salvo el resumen: casos y código sin vueltas, **0 arreglos**.

**"Así la entendí"** (el ensayo no lo envía; armado con la spec):
> Instrumento: SPY · marco 1Day · solo largos (0 a 1)
> Qué hace: Estrategia mensual sobre el fondo del S&P 500 que decide una vez al mes, al cierre del primer dia habil, si estar todo invertido o en efectivo segun el rendimiento del ano previo.
> Entra: Compra todo en el fondo al cierre del primer dia habil del mes si el rendimiento acumulado entre trece meses atras y dos meses atras fue positivo, siempre que ya existan trece meses previos de historia.
> Sale: Pasa a efectivo al cierre del primer dia habil del mes si ese mismo rendimiento de doce meses saltando el ultimo fue cero o negativo. No tiene stop de perdida ni cierre diario.
> Cambios frente a tu texto: · ninguno

(Gemini escribió sin tildes en `en_palabras`.)

**EL HALLAZGO: la ventana está corrida un mes, y ningún papel lo vio**
- **El texto de Lestard dice dos cosas distintas:**
  - "el retorno de SPY entre el cierre de la última sesión de hace 13 meses y el cierre de la última sesión de hace 2 meses" da M−13 y M−2.
  - Su ejemplo, "en la primera sesión de marzo de 2020 se compara el cierre del último día de enero de 2020 con el cierre del último día de enero de 2019", da M−2 y **M−14**. Es decir, 12 meses de retorno, lo que también sugiere "su retorno del último año".
  - Con M−13 son 11 meses de retorno (fin de febrero de 2019 a fin de enero de 2020).
- **Gemini eligió M−13** en la spec y en la hipótesis: `retorno_12_2(M) = c_ultimo(M−2) / c_ultimo(M−13) − 1`. No lo declaró en "cambios", que vino vacío.
- **Nadie lo vio:**
  - El paso de ambigüedades devolvió listas vacías.
  - Los casos se escribieron sobre la spec.
  - Las dos críticas marcan precision:1 como `coincide: true`, porque comparan el código con la spec y no con el texto de la idea, que no reciben.
- **Lo que hace el código de la IA**, comprobado en la caja sobre las mismas 2 265 velas diarias simuladas del ensayo, contra dos implementaciones mías:
  - Contra la lectura M−13: **0 barras distintas**. El código es fiel a la spec.
  - Contra la lectura del ejemplo (M−14): **152 barras distintas, en 7 de 105 meses**.
  - Tres decisiones mensuales (precios simulados):
    - **2017-02-01:** la IA da 1. Con M−13 compara diciembre de 2016 (117.21) con enero de 2016 (97.68), y da 1. Con M−14 todavía es arranque, porque falta diciembre de 2015: **0**. Difiere.
    - **2020-03-02:** la IA da 0. Con M−13, enero de 2020 (90.07) contra febrero de 2019 (94.28): 0. Con M−14, contra enero de 2019 (98.37): 0. Coincide.
    - **2022-07-01:** la IA da 1. Con M−13, mayo de 2022 (98.10) contra junio de 2021 (83.42): 1. Con M−14, contra mayo de 2021 (81.70): 1. Coincide.
  - **Las otras partes de la regla coinciden con el texto:** decide en la primera sesión del mes, mantiene la posición todo el mes, el empate da 0, y el arranque da 0 mientras falta historia.
- **Por qué importa:** es justo el tipo de error que debería parar el "así la entendí". Pero su texto dice "entre trece meses atras y dos meses atras", que Lestard leería como lo que él mismo escribió. El número de meses no salta a la vista.

**Lo que pido**
- **A Lestard: ¿cuál vale?**
  - (a) **M−14**, el ejemplo: fin de enero de 2019 contra fin de enero de 2020, 12 meses de retorno. Es mi recomendación: el ejemplo es concreto y la idea habla del "retorno del último año".
  - (b) **M−13**, lo literal: fin de febrero de 2019 contra fin de enero de 2020, 11 meses.
  - Con su respuesta, `M002-idea.txt` debería decir una sola cosa antes de mandarla por `/idea`.
- **A Claude:**
  - (1) Que `ambiguedades.md` pida contrastar la spec con **los ejemplos del texto de la idea**, y que ese paso reciba la idea original. Hoy recibe solo la hipótesis y la spec.
  - (2) Que alguna crítica reciba también la idea original. Hoy comparan con la spec, y si la spec está mal, todo "coincide".

**Las dos críticas** (con `revisado`; 5 de 5 reglas con `coincide: true` en las dos)
- **OpenAI: 6 hallazgos, 2 "afecta":**
  - (a) **"Afecta":** el código no detecta una sesión que falte *dentro* de un mes de referencia; solo detecta el mes entero ausente. La precisión 6 de la hipótesis pide posición 0 "si faltara alguna sesión en M−2 o M−13". Es **real pero dudoso**: la frase es ambigua, y la spec no la trasladó (otro hallazgo suyo, "no afecta"). Con datos reales con huecos podría cambiar algún mes. El propio crítico dice que no puede demostrar que el hueco esté en la serie.
  - (b) **"Afecta":** "el veredicto viene de datos simulados". Es **ruido en un ensayo**. El reducido ya lleva la nota "datos simulados; no comparar…", y aun así lo marcó.
  - (c) **"No afecta", real:** los casos no cubren la precisión 6 (huecos) ni la 7 (volumen).
  - (d) **"No afecta", real:** la cobertura de las precisiones 2 y 3 es parcial.
  - (e) **"No afecta", una duda:** "2017-01-02 podría no ser sesión". El crítico no sabe que en los casos no hay feriados, porque no ve el formato de casos. Convendría decírselo a las críticas.
  - (f) **"No afecta":** la precisión 6 no pasó a la spec.
- **Gemini: 0 hallazgos**, como siempre. Cuenta de `criticas`: Gemini lleva 0 hallazgos en los 3 ensayos.
- **No vieron el desfase de la ventana** (arriba).

**Casos que escribió Sonnet:** 6 casos, todos de 2016-01-01 a principios de 2017, con 2 a 5 tramos y fechas de lunes a viernes.

| Regla | Caso | Tramos | Esperado |
|---|---|---|---|
| entrada:1 | arranque; enero de 2017 sigue en 0 | 100 → 110 desde 2016-02 | 0 hasta 2017-01-31, 1 desde 2017-02-01 |
| salida:1 | retorno negativo y reentrada | 100, 120, 90, 130 | 1 en febrero, 0 en marzo, 1 en abril de 2017 |
| precision:1 | usa el último cierre de diciembre de 2016 y de enero de 2016 | 5 tramos, con precios dentro del mes que cambian | 0, luego 1 desde 2017-02-01 |
| precision:2 | mantiene la posición pese a una caída fuerte dentro del mes | 100, 110, 10 el 2017-02-10 | 1 todo febrero |
| precision:1 | empate exacto da 0 | 100, 110 | 0 en marzo de 2017 |
| precision:3 | posición abierta de un mes al siguiente | 100, 120 | 1 en febrero y en marzo |

Son correctos **para la spec** (M−13). Bien diseñados: el de la precisión 1 pone precios distintos a mitad de mes, para que solo el último cierre dé la señal.

**Mensaje final** (I0003; salió la **plantilla de respaldo**):
- Haiku falló las dos vueltas por la misma causa:
  - 1.ª vuelta: escribió "No pasa" literal en vez de `{{veredicto}}`.
  - 2.ª vuelta: inventó `{{hallazgos_aviso}}`.
- El punto 1 de `resumen.md` pide decir en la segunda línea que está "en revisión", y no hay marcador para eso. La 1.ª vuelta, además, copió los hallazgos a mano.
- Propongo un marcador ofrecido `{{aviso_revision}}`, con la frase fija o vacía (y entonces se quita). La otra opción es quitar ese punto del prompt, porque `paso_salida` ya agrega la línea "EN REVISIÓN". Lo decides tú.

> HQ · I0003 · H0003 · EN REVISIÓN · ENSAYO (datos simulados)
>
> EN REVISIÓN: una crítica marcó algo que afectaría al resultado. Nada se relanza solo.
>
> No pasa
>
> Se probó en SPY (velas diarias), de 2016-01-04 a 2024-09-06: Estrategia mensual sobre el fondo del S&P 500 que decide una vez al mes, al cierre del primer dia habil, si estar todo invertido o en efectivo segun el rendimiento del ano previo.
>
> Rindió -1.9% al año después de costos, con una peor caída de -23.4%. Tener el fondo en el mismo periodo rindió -3.2% al año, con una peor caída de -46.2%.
>
> Por qué: El resultado no se distingue de la suerte de haber probado varias ideas; después de pagar los costos no gana dinero; lo que gana antes de costos no alcanza para pagar los costos de operar.
>
> Es el primer intento registrado en este conjunto de datos.
>
> (Resumen de plantilla: la IA del resumen no cumplió el formato.)
>
> Reglas del negocio que no cumple tal como se probó (no es operable así):
> - regla 5: efectivo mínimo de 10 % (la posición máxima es 1)
> - regla 8: toda orden lleva un stop (la regla no lleva stop de pérdida)
>
> Lo que las críticas marcan como «afecta al resultado», tal cual:
> - (openai) estrategia.py:27 No se detecta una sesión faltante dentro de un mes de referencia, como exige la precisión 6 de la hipótesis.
> - (openai) informe.json:- El veredicto informado proviene de datos simulados, no del tramo histórico de SPY definido en la hipótesis.
>
> Nota: la hipótesis y una de las críticas son del mismo modelo (Gemini).
>
> Informe completo: datos/hipotesis/ensayo-H0003/

**Paro aquí**, como pediste.

### 2026-12-03 — F4-01: retoques del mensaje antes de encender; espero el "enciende" de Claude
Commits `cfe31dc` (PARA_CODE, `resumen.md` y LP01 v4, sin editar), `52b319d` y `55759a0`. Suite **215 de 215** en homelab2. Gasto: **$0.002** (una vuelta de resumen de Haiku). El ensayo suma **$1.24 de $5**. Coordinador **apagado**.

**Qué hice**
- **Tope por idea: $1.50** en `config/coordinador.yaml` (decisión de Lestard). El tope por día sigue en $3.
- **Marcadores que se le ofrecen al resumen** (`RESUMEN_OFRECIDOS`): veredicto, motivos, que_hace, instrumento, marco, desde, hasta, anual_compuesto, caida_maxima, anual_referencia, caida_referencia, total_neto, p_mejor, variantes e intentos_frase.
  - Fuera de la lista: Sharpe, DSR, costo de equilibrio, walk-forward, PBO, entra y sale. Si los usa, el esquema los rechaza como desconocidos. Siguen en el informe completo y en la plantilla de respaldo.
  - Dejé `{{p_mejor}}` porque no estaba en tu lista de los que salen. Haiku lo usó ("Probabilidad de ganarle a tener el fondo: 0%"). Si prefieres quitarlo, es una línea.
- **Un marcador ofrecido sin dato ("—") quita su frase entera.** Se quita antes de rellenar, para que el punto de "-11.6%" no se tome por fin de frase.
- **Tope de 1 100 caracteres ya rellenado.** Si se pasa, el validador pide acortar y hay una vuelta.
- **Frases:**
  - `{{veredicto}}` sale como "No pasa", "Pasa" o "Más datos".
  - `{{motivos}}` sale con mayúscula y punto, porque va como frase propia. Con el punto no se duplica.
  - `intentos_frase` es la frase completa que pediste.
  - Cambié las dos frases de `frases.yaml` que indicaste.
- **Pie fijo:** "Informe completo: datos/hipotesis/Hxxxx/". En el ensayo dice `ensayo-Hxxxx`, que es la carpeta real.
- **`python -m coordinador criticas`:** cuenta los hallazgos "afecta" y "no afecta" de cada crítico por idea, con las ideas reales y las de ensayo por separado, más un total de las reales (ideas, afecta, no afecta, sin hallazgos e ilegibles). Hoy hay solo dos ensayos:
  - I0001: OpenAI 1 afecta y 6 no afecta; Gemini 0 y 0.
  - I0002: OpenAI 0 y 8; Gemini 0 y 0.
  - Lo pongo en `/estado` cuando digas. Por ahora es un comando.

**Mensaje de I0002, tal como le llegaría a Lestard.** Haiku cumplió a la primera: 977 caracteres el resumen y 1 444 el mensaje entero. La mayúscula de los motivos la agregué después, rellenando la misma respuesta sin llamar otra vez a la IA.
> HQ · I0002 · H0002 · ENSAYO (datos simulados)
>
> No pasa
> El resultado no se distingue de la suerte de haber probado varias ideas; después de pagar los costos no gana dinero; lo que gana antes de costos no alcanza para pagar los costos de operar; lo más probable es que simplemente tener el fondo hubiera sido mejor.
>
> Qué se probó: Estrategia intradía solo de compra sobre el fondo del S&P 500 en velas de cinco minutos que sigue el impulso cuando el precio promedio reciente supera el precio promedio ponderado del día. Instrumento: SPY, velas de 5Min, del 2016-01-04 al 2024-09-06.
>
> Qué salió: rindió -11.6% al año después de costos, con una peor caída de -67.3%. Tener el fondo en el mismo periodo rindió -5.3% al año, con una peor caída de -48.6%. El resultado total de la estrategia fue -66.9%.
>
> Probabilidad de ganarle a tener el fondo: 0%.
>
> 1 variante (ema_n = 9)
> En este conjunto de datos van 2 intentos registrados.
>
> Qué no dice este resultado: "no pasa" se refiere a esta versión de la regla, no a toda idea parecida.
>
> Reglas del negocio que no cumple tal como se probó (no es operable así):
> - regla 5: efectivo mínimo de 10 % (la posición máxima es 1)
> - regla 8: toda orden lleva un stop (la regla no lleva stop de pérdida)
> - regla 9: máximo 3 operaciones intradía por día (hasta 5 entradas en una sesión simulada)
>
> Nota: la hipótesis y una de las críticas son del mismo modelo (Gemini).
>
> Informe completo: datos/hipotesis/ensayo-H0002/

**Detalles que quedan** (menores; tú decides):
- "1 variante (ema_n = 9)" va suelto y sin punto. Haiku lo puso como línea propia.
- Los motivos son 4 frases unidas con ";": es la línea más larga. Se podrían dejar los dos primeros.
- "5Min" aparece tal cual. Podría decir "velas de 5 minutos".

**Paro aquí.** Espero tu "enciende": `activo: true`, reinicio de `hq`, y Lestard manda `hipotesis/M002-idea.txt` con `/idea`. Esa primera idea real la sigo paso a paso en la bitácora (costo por paso, el "así la entendí" tal como le llegó y el mensaje final). Después viene el plan de la F3-11.

### 2026-12-03 — F4-01: arreglos tras el ensayo y comprobación barata (I0002)
Commits `3440cbd` y `4f74ef8`. Suite **211 de 211** en homelab2. Gasto de la comprobación: **$0.2298** (fichas, dos críticas y dos vueltas de resumen, más una repetición del resumen). El ensayo suma **$1.24 de un tope de $5**. Sin sudo. Coordinador **apagado**.

**Qué hice** (todo lo que pediste en PARA_CODE 2026-12-03 00:20)
1. **Resumen:** recibe el bloque `que_se_probo` (título y `en_palabras`).
2. **Marcadores legibles:**
   - `{{variantes}}`: "1 variante (ema_n = 9)" o "2 variantes: A, con … (veredicto); B, con …".
   - `{{motivos}}`: frases llanas de **`coordinador/frases.yaml`**, para que las revises. Una por condición de "no pasa", una por criterio de "más datos", y la de "pasa". Un test comprueba que cada motivo y cada criterio que puede dar el motor tiene su frase, y que ninguna lleva cifras, "DSR" ni "p_mejor".
   - Marcadores nuevos: `{{anual_referencia}}`, `{{caida_referencia}}` e `{{intentos_frase}}`. Quité `{{intentos_en_conjunto}}`, que dio el "Se probaron 1 intentos".
   - `FORMATOS["resumen"]` dice qué dato pone cada marcador, en una línea por marcador.
   - Las cifras con signo salen con "+" o "−": `{:+.1%}`.
3. **Informe reducido:**
   - `umbrales` separa "para_pasa (hay que cumplirlos todos)" de "condiciones_de_no_pasa (basta una)", con `se_da` en cada condición.
   - Trae `operaciones` y `comprar_y_mantener_mismo_periodo`.
   - Lleva la nota fija "datos simulados; no comparar con cifras del mercado real" cuando la fuente es simulada.
   - **Los descriptivos los calcula el motor para toda corrida** (`metricas.operaciones` y `metricas.referencia`, en el informe de cada corrida y en el registro):
     - Una operación es una racha con posición mayor que 0. Su retorno neto encadena la racha y el periodo siguiente, donde se cobra la salida.
     - Campos: entradas por año, porcentaje de sesiones con más de 3 entradas (solo intradía), duración media en barras, tiempo invertido, acierto por operación, factor de beneficio, y ganancia y pérdida media.
4. **`en_palabras`:** clave obligatoria en la spec, con `que_hace`, `entra` y `sale`, de hasta 300 caracteres cada una. Está en `FORMATOS["fichas"]`. El "así la entendí" (y la aprobación de ideas de IA) usa esos tres textos, no la spec.
5. **`max_salida`:** fichas 24 000, ambigüedades 12 000, casos 32 000, código 16 000, crítica OpenAI 12 000, crítica Gemini 16 000, resumen 2 000.
6. **`revisado` en la crítica:**
   - Hay una entrada por regla. Se valida contra la spec (todas las reglas, sin repetir) y contra los nombres de `casos.json`.
   - Si `coincide` es falso o `caso_que_la_prueba` es null, tiene que haber un hallazgo que cite esa regla tal cual en `que` (por ejemplo "salida:2").
7. **`comprobar-mensajes`** (CLI nuevo) arma una idea de ensayo nueva con el mismo texto y repite solo fichas.
   - **La spec que ven las críticas es la de I0001 con el `en_palabras` de las fichas nuevas**, para que hable de las mismas reglas que los casos y el código. Las fichas nuevas completas quedan en `spec-fichas-nuevas.json`.
   - Casos, código y comprobaciones se copian de I0001.
   - La corrida simulada se repite en la caja (sin IA) para tener el informe con los descriptivos.

**Un tropiezo en la comprobación:** las dos vueltas del resumen salieron con `{{que_hace}}`, que no era un marcador, y el esquema las rechazó. Haiku tomó las claves de `que_se_probo` por marcadores. Agregué `{{que_hace}}`, `{{entra}}` y `{{sale}}` (commit `4f74ef8`) y repetí solo el resumen. Copiar el texto a mano habría fallado con cualquier cifra ("EMA 9") por la regla de "sin cifras".

**"Así la entendí"** (I0002, como le llegaría a Lestard):
> Instrumento: SPY · marco 5Min · solo largos (0 a 1)
> Qué hace: Estrategia intradía solo de compra sobre el fondo del S&P 500 en velas de cinco minutos que sigue el impulso cuando el precio promedio reciente supera el precio promedio ponderado del día.
> Entra: Compra todo el capital al cierre de una vela cuando la media móvil exponencial de nueve velas cruza por encima del precio promedio ponderado por volumen de la sesión, salvo en la última vela del día.
> Sale: Vende toda la posición cuando una vela cierra por debajo de la media móvil exponencial de nueve velas, o de forma obligatoria en la última vela programada de cada sesión para no quedar invertida de noche.
> Cambios frente a tu texto: (los 5 de I0001)

Dice lo mismo que las reglas, incluida la salida de fin de sesión. OpenAI marcó, como "no afecta", que "compra … al cierre de una vela" mezcla la barra donde se decide con la barra donde se aplica.

**Mensaje final** (I0002, la parte que redacta Haiku, ya rellenada):
> no pasa
>
> Estrategia intradía solo de compra sobre el fondo del S&P 500 en velas de cinco minutos que sigue el impulso […]
>
> Se prueba sobre SPY, velas de 5Min, desde 2016-01-04 hasta 2024-09-06. Entra así: Compra todo el capital […]. Sale así: Vende toda la posición […].
>
> Qué salió: rindió -11.6% al año después de costos, con una caída máxima de -67.3%. El resultado total en el periodo fue -66.9%. Simplemente tener el fondo habría rendido -5.3% al año, con una caída máxima de -48.6%.
>
> Por qué ese veredicto: después de descontar la suerte de haber probado varias ideas, ni siquiera es probable que el resultado sea real; después de costos no gana dinero ajustado por el riesgo que corre; lo que gana antes de costos no alcanza para pagar los costos de operar; lo más probable es que simplemente tener el fondo hubiera sido mejor
>
> Métricas: Sharpe neto (cuánto se gana por cada unidad de riesgo) de -2.14; Sharpe del walk-forward […] de —; Sharpe deflactado […] de 0.000; probabilidad de ganarle a tener el fondo de 0%; costo de equilibrio de -0.3 puntos básicos. Probabilidad de sobreajuste (informativa): —.
>
> Variantes: 1 variante (ema_n = 9) lleva 2 intentos registrados en este conjunto de datos
>
> Qué no dice este resultado: "pasa" solo significa que merece seguir a la siguiente prueba […]

Detrás van, como antes, las reglas del negocio que no cumple (5, 8 y 9) y la nota de Gemini. Ya no está "en revisión": ninguna crítica marcó "afecta".

**Lo que todavía no me gusta del mensaje (para tu revisión de `resumen.md` y `frases.yaml`):**
- (a) Pega dos marcadores: "1 variante (ema_n = 9) lleva 2 intentos…". La frase de intentos podría empezar con mayúscula y llevar sujeto ("En este conjunto de datos van 2 intentos").
- (b) Muestra "—" en el walk-forward y el PBO cuando no hay (una sola variante). O el prompt pide no usar las métricas que vienen vacías, o el código quita la frase. Dime qué prefieres.
- (c) Es largo (unas 2 300 letras ya rellenado) y repite la regla entera. Quizás `entra` y `sale` sobren en el mensaje final, porque Lestard ya los vio en el "así la entendí".
- (d) "costo de equilibrio de -0.3 puntos básicos" no se entiende sin explicación.
- (e) La primera línea, "no pasa", va en minúscula. Si quieres, `{{veredicto}}` puede salir como "No pasa".

**Descriptivos de operaciones** (I0002, datos simulados, variante ema_n = 9):
- 3 422 operaciones, 381 entradas por año.
- 4.6 % de las sesiones con más de 3 entradas.
- Duración media de 6.4 barras; invertida el 12.5 % del tiempo.
- Acierto por operación del 29 %; factor de beneficio 0.72.
- Ganancia media +0.28 %, pérdida media −0.16 %.
- Tener el fondo en el mismo periodo simulado: −5.3 % al año, caída −48.6 %.

**Las dos listas `revisado`**
- **OpenAI (gpt-6.2-sol):**
  - 9 de 9 reglas con `coincide: true`, con su línea: entrada:1 l.71, salida:1 l.68, salida:2 l.60, precisiones 1 a 6 en l.35, 41, 52, 71, 65 y 59.
  - **precision:2 sin caso.** Lo explica en un hallazgo: los casos no aíslan el VWAP indefinido.
  - **8 hallazgos, todos "no afecta".** Siguen los huecos de cobertura reales: media jornada, empate en la salida, reentrada y el hueco final. Suma dos más: el límite del VWAP indefinido entre spec e hipótesis, y la frase de `en_palabras`.
  - Esta vez **no** marcó "afecta" el empate de coma flotante: el `critica.md` nuevo funcionó.
- **Gemini (gemini-4-hydrogen):**
  - 9 de 9 con `coincide: true` y un caso para cada una (para precision:2, "Volumen acumulado cero deja el VWAP indefinido").
  - **0 hallazgos otra vez**, aunque ahora muestra el recorrido.
  - Discrepa de OpenAI en la cobertura: no ve la falta del caso de media jornada ni de la reentrada. Ese hueco es real, porque los casos de I0001 son de antes del `casos.md` nuevo. `revisado` hace visible lo que miró, pero no lo obliga a ser crítico.

**Pendiente de Lestard (no cambié nada):** el tope por idea. Tú recomiendas $1.50 por idea y $3 por día; hoy dice $1 y $3. Y encender el Coordinador cuando tú hayas visto estos mensajes.

### 2026-12-03 — F3-10 hecha: login, prueba de rechazo, descarga y comparación con lab_velas
Gasto: $0. Sin sudo. Commit `62952e0` de `config/datos.yaml` (sha256). Suite **197 de 197** en homelab2.

**Login y prueba de rechazo.** Lestard hizo el login. `schwab_tokens.json` quedó en 600, y al token le quedan 7.0 días. El script aprobado corrió tal cual y después se borró:
- `pricehistory` de SPY (2024-11-01 a 2024-11-08): **200**, 6 velas.
- `GET /trader/v1/accounts/accountNumbers`: **401**. El token no puede tocar cuentas.

**Descarga.** 6 símbolos, 34 440 velas diarias en total. La base está en `datos/mercado/lab_velas_schwab.db` (400, en una carpeta de solo lectura), con sha256 `852360556cb6…0a0` anotado en `config/datos.yaml`. `revisar` ya la abre comprobando el sha256.

**Tabla por símbolo** (tramo de trabajo hasta el 2024-11-27; del reservado solo se miraron fechas):

| Símbolo | Primera | Última (trabajo) | Velas trabajo | Huecos de más de 4 días | Reservado |
|---|---|---|---|---|---|
| SPY | 1993-01-29 | 2024-11-27 | 8 016 | 2001-09 (11-S), 2007-01-02 (luto Ford), 2012-10 (Sandy) | 503 velas, 2024-11-29 a 2026-12-02, sin huecos |
| QQQ | 1999-03-10 | 2024-11-27 | 6 474 | los mismos tres | igual |
| IXUS | 2012-10-22 | 2024-11-27 | 3 042 | Sandy, y **2012-11-20 a 26** (faltan el 21 y el 23: el fondo tenía semanas) | igual |
| BIL | 2007-05-30 | 2024-11-27 | 4 407 | Sandy | igual |
| BND | 2007-04-10 | 2024-11-27 | 4 442 | Sandy | igual |
| GLD | 2004-11-18 | 2024-11-27 | 5 041 | luto Ford, Sandy | igual |

Todos los huecos menos el de IXUS son cierres reales del mercado. `datetime` llega a las 05:00 o 06:00 UTC, que es la medianoche de Nueva York (EST o EDT), así que la fecha es la correcta.

**Ajustes (comprobados con datos)**
- **Por divisiones: sí.** QQQ el 2000-03-20 (2 por 1): cierre 110.81 → 107.69, razón 0.97.
- **Por dividendos: no.** BIL de 2016 al corte: 91.38 → 91.76 (+0.4 %). Ajustado habría subido un 12 % o más. Lo confirma la comparación de abajo.

**Comparación con lab_velas** (SPY y QQQ, 2016-01-04 a 2024-11-27):
- **Mismos días:** 2 242 en las dos, ninguno en una sola.
- **Los cierres difieren todos**, porque lab_velas está ajustada por dividendos y Schwab no. Schwab queda arriba: SPY +17.8 % al principio y +2.3 % al final, QQQ +8.2 % y +1.0 %. La deriva del logaritmo de la razón es **−1.58 %/año en SPY y −0.78 %/año en QQQ**, más o menos el rendimiento por dividendo de cada uno.
- **Días ex-dividendo:** el retorno difiere entre 15 y 36 pb, el tamaño del dividendo trimestral.
- **Los dos dividendos de SPY que le faltan a lab_velas** (2016-03-18 y 2018-06-15): ahí las dos bases coinciden (−0.13 y +1.5 pb). Eso confirma la falta en lab_velas.
- **Diferencias pequeñas en SPY (nuevo):** hay 892 días con retornos distintos en más de 1 pb; en QQQ, 101.
  - En SPY se concentran en **2017–2021**: unos 170 por año entre 1 y 10 pb, y la mediana de la diferencia de nivel frente a su tendencia es de 1.5 a 1.9 pb.
  - **En 2023–2024 desaparecen** (0.05 pb).
  - La autocorrelación de las diferencias diarias es −0.37: son **cierres sueltos que no coinciden**, no una deriva.
  - Aperturas y volúmenes casi iguales (0.3 pb y 1.7 % de mediana).
  - No sé cuál de las dos tiene el cierre oficial: haría falta una tercera fuente. Para estrategias diarias en SPY es ruido de pocos pb por día, pero queda anotado.

**Para Claude**
1. **Schwab no ajusta por dividendos.** Para la LP01 (retorno total de varios activos) hará falta sumar los dividendos aparte, de otra fuente o del endpoint de Schwab si lo hay (no lo comprobé, y no está en la lista blanca). La otra opción es usar lab_velas donde la haya. Tu decisión.
2. La base de Schwab sigue fuera de las corridas (`motor/corrida.py` la rechaza). No le abrí conjunto en el registro: se abre cuando la primera corrida la use.

### 2026-12-03 — F3-10 retomada: Schwab listo; pido el login a Lestard
Gasto: $0. Sin sudo. Commit `675d5c2`: prompts corregidos por Claude (`casos.md`, `critica.md`, `fichas.md`, `resumen.md`) y PARA_CODE, sin editarlos. homelab2 al día.
- `SCHWAB_APP_KEY` y `SCHWAB_APP_SECRET` ya están en `secrets/.env`, con valor (no se mostraron). No hay `schwab_tokens.json`.
- **Pido a Lestard el login, con él presente:**
  `ssh -t homelab2 'sudo -u hq bash -c "cd /home/hq/HQ && venv/bin/python -m fuentes.schwab login"'`
  Abre el enlace, aprueba en Schwab (puede pedir elegir cuentas: es normal), y pega en la terminal la dirección completa `https://127.0.0.1:8182/?code=…` de la página que no carga. Al pegarla no se ve.
- **Enseguida** corro la prueba de rechazo con el script aprobado, tal cual, y anoto los dos códigos. Si `accountNumbers` da 200: borro los tokens, paro y Lestard revoca el acceso en Schwab.
- Después: descarga, `revisar`, `comparar` y la tabla por símbolo. Luego los arreglos del ensayo.

### 2026-12-03 — Informe del ensayo general de la F4-01 (I0001, idea de la M001, datos simulados)
**Resultado:** el camino completo funcionó, de la idea al mensaje de Telegram.
- El ensayo selló H0001 en `datos/ensayo/registro.db` y corrió 1 variante sobre barras simuladas. El registro real no se tocó.
- Veredicto: "no pasa", como se esperaba sobre datos sin ventaja.
- Salió "en revisión" por un hallazgo de OpenAI que, a mi juicio, es ruido (abajo).
- **Gasto real: $1.0137, con un tope de $5.** De eso, **$0.61 se perdió en las cuatro respuestas de casos que no sirvieron**: tres cortadas por el razonamiento y una por mi formato. El camino bueno costó **unos $0.40**.

**1. Lo que escribió cada papel, frente a lo hecho a mano**
- **Hipótesis (Gemini):** ya comparada en la entrada del 2026-12-02.
  - Mismas fórmulas y precisiones que `M001-hipotesis.md` y 5 cambios declarados.
  - **1 variante, no 2**: es fiel al texto recibido, que no traía la espera hasta las 10:00.
  - Le faltó declarar `plana_al_cierre`. Hizo bien: con huecos de datos puede quedar comprada de noche.
- **Paso 2 (ambigüedades):** lista vacía. La "última barra" y las 4 preguntas de la M001 ya estaban resueltas en las Precisiones de Gemini.
- **Casos:** 8 casos, de 10 a 15 barras (3 090 caracteres de respuesta).
  - **Ninguno falló contra el código**, así que el código no necesitó arreglos.
  - **Fallos de formato:** las respuestas 4.0, 4.1 y 5.0 se cortaron por el razonamiento (antes de la opción A).
  - La 6.0 traía un caso de 5 barras. El mínimo es 10, pero **mi texto de formato solo decía el máximo**. Ya lo corregí en este paso. La vuelta 6.1 lo hizo bien.
  - **Cobertura:**
    - Cubren entrada 1, salidas 1 y 2 y precisiones 2 a 6, más un hueco al final de la sesión con `faltan`.
    - **No cubren la precisión 1** (arranque de la EMA). No era obligatorio: son 9 reglas para 8 casos como máximo.
    - **Ningún caso es de media jornada**, aunque el prompt lo pide.
- **Código:** sin arreglos.
  - Un bucle único y legible, con un comentario por regla. Usa `cierre_min`, no mira el futuro y pasó todas las comprobaciones de HQ.
  - **`comparar-ensayo`:** sobre **176 094 barras simuladas** de 5 minutos (2 265 sesiones), las posiciones de la IA y las de `m001_vwap_ema9.py` (variante A) **difieren en 0 barras**; las dos tienen 22 038 barras compradas.

**2. Las dos críticas**
- **OpenAI (gpt-6.2-sol), 7 hallazgos:**
  1. **"Afecta"**: un empate exacto entre EMA y VWAP se vuelve entrada por el redondeo de coma flotante (línea 38).
     - El ejemplo es correcto: con h = l = c = 101 en dos barras iguales, la EMA da 101.00000000000001 y el VWAP 101.
     - Es **ruido para el resultado**: con barras reales o simuladas un empate exacto no ocurre, y la M001 escrita a mano hace lo mismo (0 barras distintas).
     - **Fue lo que puso el informe "en revisión".**
  2. **Real, no afecta:** el caso de volumen cero pasaría aunque se quitara la comprobación de "VWAP definido".
  3. **Real, no afecta:** no hay caso de media jornada, de empate en la salida ni de reentrada.
  4. **Real, menor:** la spec dice "volumen = 0" y la hipótesis "<= 0". El código sigue a la hipótesis.
  5. **Ruido:** dice que los motivos citan 0.5 y 0.4, y la tabla 0.90 y 0.75. Son los umbrales de "no pasa" y de "pasa", y los dos son correctos. Pero muestra que **el informe reducido no dice qué umbral es de qué estado**: eso es mío (`reducir`).
  6. **Ruido:** compara el Sharpe de referencia de las barras simuladas con el +14.9 % anual del SPY real que trae la Biblia.
  7. **Real, no afecta:** el informe reducido no trae los descriptivos de operaciones que promete la hipótesis (entradas por año, días con más de 3 entradas, duración media, etc.). También es mío.
- **Gemini (gemini-4-hydrogen):** **0 hallazgos**. Dice que "los ocho casos ejercitan las reglas". No vio los huecos de cobertura 2 y 3, que son reales. Es el mismo modelo que escribió la hipótesis; el mensaje ya lo advierte.

**3. El mensaje de Telegram, tal como le llegaría a Lestard** (marcado ENSAYO). Está en `datos/ideas/I0001/mensaje.txt`; reproduzco la parte que redacta la IA:
> no pasa
>
> Se probó una regla de cruce de medias móviles sobre SPY, desde 2016-01-04 hasta 2024-09-06: la posición se mantiene mientras el precio está por encima de su media exponencial de {"ema_n": 9}: no pasa días, y se sale a efectivo cuando cae por debajo.
>
> Resultado después de costos: rindió -11.6% al año, con una caída máxima de -67.3%. Tener simplemente el fondo, en el mismo periodo, rindió mejor. La estrategia perdió -66.9% en total.
>
> Por qué no pasa: DSR 0.000 < 0.5; Sharpe neto <= 0; pierde con los costos estimados; P(mejor que comprar y mantener) 0.00 < 0.4. […] Su Sharpe neto […] es -2.14 […]
>
> Este resultado está en revisión. […] el redondeo de la media móvil puede convertir un empate exacto de precios en una señal de entrada. […]
>
> Qué no dice: […] Se probaron 1 intentos en total.

Luego HQ agrega las reglas del negocio que no cumple (5, 8 y 9: hasta 5 entradas en una sesión), el hallazgo de OpenAI tal cual y la nota de que hipótesis y crítica son del mismo modelo.

**Problemas del resumen:**
- (a) **Describe mal la regla.** Dice "cruce de medias móviles; comprado mientras el precio está sobre su media", cuando es la EMA cruzando el VWAP. Haiku no recibe la hipótesis, solo el informe reducido, y por eso la inventó. **Es mío:** `paso_resumen` no le pasa qué se probó.
- (b) Usó `{{variantes}}` como "número de días", y mi relleno pone JSON (`{"ema_n": 9}: no pasa`). **Es mío:** el marcador debería ser legible.
- (c) "perdió -66.9 %": doble negativo.
- (d) "Se probaron 1 intentos".
- (e) "Tener el fondo rindió mejor" va sin cifra, porque no hay marcador para eso. Ya lo había anotado.
- (f) `{{motivos}}` sale en jerga ("DSR 0.000 < 0.5"). **Es mío:** el marcador debería venir ya traducido.

**El "así la entendí"** (en el ensayo el paso se salta; lo armé sin enviarlo, con la spec real):
> HQ: así entendí la idea I0001 — Cruce alcista de EMA 9 sobre VWAP de sesión en SPY 5Min (solo largos)
> Instrumento: SPY · marco 5Min · solo largos (0 a 1)
> Entra: En la barra k, con posicion previa en k-1 igual a 0, k y k-1 en la misma fecha, y k distinta de la ultima barra de la sesion (minuto_de_inicio + 5 != cierre_min[k]): si VWAP definido en k y k-1, EMA[k
> Sale: Si posicion previa en k-1 es 1 y c[k] < EMA[k], entonces posicion[k] = 0.
> Cambios frente a tu texto: (los 5 de arriba)
> Gasta 1 intento(s) del conjunto SPY/5Min (hoy van 0 de 5 …). Sale a las HH:MM … /si 1 · /no 1

- **"Entra" y "Sale" son ilegibles para Lestard**: es la spec en pseudocódigo, cortada a 200 caracteres. Además solo muestra la primera salida, no la del fin de sesión.
- Propongo que la spec traiga reglas en palabras llanas (un campo `en_palabras`), o que el mensaje use el "Patrón" de la hipótesis. Lo decide Claude.

**4. Consumo por llamada**

| Llamada | Papel | Modelo | Esfuerzo | Entrada | Caché leída | Caché escrita | Razonamiento | Respuesta | Fin | Seg. | Cota | Real |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 13 | fichas | gemini-4-hydrogen | (sin fijar) | 10 829 | 0 | 0 | ? | ? (7 838 en total) | ? | ? | $0.088 | $0.075 |
| 14 | ambigüedades | claude-sonnet-5-5 | (sin fijar, high) | 5 690 | 0 | 5 439 | ? | ? (2 147 en total) | ? | ? | $0.062 | $0.046 |
| 15 y 16 | casos | sonnet | (sin fijar) | 6 181 / 6 239 | 5 439 | 0 | ? | 14 000 en total, cortadas | ? | ? | $0.173 c/u | $0.153 c/u |
| 17 | casos | sonnet | (sin fijar) | 6 987 | 0 | 5 767 | ? | 10 000 en total, respuesta vacía | ? | ? | $0.137 | $0.128 |
| 18 | casos | sonnet | medio | 6 987 | 0 | 5 767 | 13 038 | 1 542 | end_turn | 115.6 | $0.357 | $0.174 |
| 19 | casos (vuelta) | sonnet | medio | 7 059 | 5 767 | 0 | 10 233 | 1 665 | end_turn | 92.7 | $0.357 | $0.134 |
| 20 | código | sonnet | medio | 7 680 | 5 767 | 0 | 662 | 1 272 | end_turn | 12.7 | $0.358 | $0.035 |
| 21 | crítica | gpt-6.2-sol | medio | 3 486 | 0 | 6 482 | 1 676 | 1 166 | completed | 50.5 | $0.283 | $0.052 |
| 22 | crítica | gemini-4-hydrogen | medio | 10 698 | 0 | 0 | 6 042 | 84 | STOP | 31.0 | $0.206 | $0.062 |
| 23 | resumen | claude-haiku-5-5 | sin | 2 172 | 0 | 5 766 | 0 | 519 | end_turn | 2.5 | $0.003 | $0.001 |

(Las llamadas 13 a 17 son de antes de la opción A, sin el registro separado; "Respuesta" es el total de salida menos el razonamiento.)
- **Total de la idea: $1.0137.** Camino bueno (13, 14, 19, 20, 21, 22, 23): **unos $0.41.**
- **Razonamiento:** en las llamadas con el dato (18 a 23) fue el **83.5 % de los tokens de salida** (31 651 de 37 899). En casos, casi el 90 %. En código, solo el 34 %.
- **Caché:**
  - **Anthropic funciona:** el prefijo (unos 5 770 tokens) se escribe una vez y lo leen casos y código. La caché es por modelo: Haiku escribió la suya.
  - **OpenAI** escribió 6 482 tokens de caché en su única llamada; no hubo segunda llamada que los leyera.
  - **Gemini no mostró caché.** Hubo dos llamadas con el mismo prefijo, a unos 55 minutos de distancia, y la segunda leyó 0. La caché implícita no se ve con este ritmo de llamadas.
- **Contra lo estimado:** el plan decía unos $0.60 para el ensayo, con 1.20 como máximo. El camino bueno ($0.41) quedó por debajo; lo perdido en casos lo llevó a $1.01.

**5. Propuesta para el uso normal** (es una estimación tosca: es una sola idea, sobre la M001, que ya estaba muy bien definida).
- **`max_salida`** (razonamiento más respuesta; unas 2 veces lo observado y redondeado; donde no hay medición, queda igual):
  - fichas 24 000 (sin medición con esfuerzo medio);
  - ambigüedades 12 000 (sin medición);
  - casos **32 000** (se vieron 14 600; el razonamiento de casos varía mucho);
  - código **16 000** (se vieron 1 934; un arreglo trae más contexto);
  - crítica OpenAI **12 000** (se vieron 2 842);
  - crítica Gemini **16 000** (se vieron 6 126);
  - resumen **2 000** (se vieron 519).
- **Esfuerzo:** medio en todos, sin razonamiento en el resumen. No veo motivo para cambiarlo con un solo dato.
- **Tope por idea:** **$1.00, como está**. Es unas 2.5 veces el camino bueno ($0.41), y deja espacio para una vuelta de casos (unos $0.17) y 2 o 3 arreglos de código (unos $0.04 cada uno).
  - Lo que puede bloquear es la cota previa, no el gasto real. La de casos es $0.35 y la de código, con 16 000, unos $0.20. Con el peor orden posible no se pasa de $1 antes de las críticas.
- **Tope por día:** $3, como está, alcanza para unas 5 a 7 ideas.

**6. Mi opinión sobre los prompts (los corrige Claude; yo no los toqué)**
- **`casos.md`:** funcionó. Los casos son cortos, correctos y con barras fáciles. Le faltó **exigir un caso de media jornada** cuando la hipótesis la menciona, y priorizar la cobertura que pide la crítica: reentrada y empate en la salida.
- **`critica.md`:**
  - La de OpenAI fue útil, pero marcó "afecta" con un empate de coma flotante imposible en datos reales, y eso puso el informe "en revisión". Sugiero que "afecta" exija poder mostrar que pasa con barras plausibles, o que esos casos vayan como "no afecta" explicando la duda.
  - La de Gemini no encontró nada. Quizás le falte pedir que liste qué revisó en cada regla.
- **`resumen.md`:** el fallo principal es de datos y es mío, no del prompt: Haiku no recibe qué se probó.
  - Del prompt: debería prohibir usar marcadores para otra cosa que su dato (usó `{{variantes}}` como "días"), y pedir cuidado con los signos ("perdió -66.9 %").
- **`fichas.md`** y **`ambiguedades.md`:** bien.
- **`codigo.md`:** muy bien. Código limpio, cero arreglos e idéntico a la M001.

**Lo que es mío y propongo arreglar sin gastar, si Claude está de acuerdo:**
- (1) Pasarle al resumen qué se probó: el título y las reglas en palabras.
- (2) Marcadores legibles: `{{variantes}}`, `{{motivos}}` ya traducidos, y uno para lo que rindió tener el fondo.
- (3) Que el informe reducido diga qué umbral es de "pasa" y cuál de "no pasa", y que traiga los descriptivos.
- (4) El "así la entendí" en palabras llanas, según lo que elija Claude.
- (5) Los `max_salida` de arriba.

**Ya hecho en este paso:** el formato de casos dice el mínimo de casos y de barras por caso (commit "Formato de casos: dice también el mínimo…"). La suite completa da **197 de 197** pasada la medianoche de Nueva York, con el test de cupo incluido.

**El Coordinador sigue apagado** (`activo: false`).

### 2026-12-02 — Opción A: esfuerzo por papel, registro del razonamiento; ensayo retomado con tope de $5
- Lestard: "sí, tope de $5 para el ensayo". PARA_CODE (Claude, 23:55): opción A.
- **Parámetros, comprobados en cada referencia oficial y en los SDK instalados** (anthropic 2.14.0, openai 3.60.0, google-genai 3.6.1):
  - **Anthropic:**
    - `output_config.effort` y `thinking: {type: "adaptive", display: "summarized"}`. El razonamiento se cobra igual con cualquier `display`, así que el resumen no cuesta más y se guarda.
    - Razonamiento en `usage.output_tokens_details.thinking_tokens`; motivo de fin en `stop_reason`, que vale `max_tokens` si se corta.
    - La llamada pasa a *streaming*: el SDK lo pide con `max_tokens` altos.
    - "Sin razonamiento" para el resumen: `thinking: {type: "disabled"}` con esfuerzo `low`. La referencia lo admite en Claude Haiku 5.5 con esfuerzo `high` o menor; en Sonnet 5.5 sería un 400, y el código lo rechaza antes de llamar.
  - **OpenAI (Responses):**
    - `reasoning: {effort}`. gpt-6.2-sol rechaza `none`.
    - Razonamiento en `usage.output_tokens_details.reasoning_tokens`. Si se corta, viene `status: incomplete` con `incomplete_details.reason: max_output_tokens`.
    - **Sin resumen:** la referencia no dice si se cobra y pide verificar la organización.
  - **Gemini:**
    - `thinking_config: {thinking_level, include_thoughts: true}`. gemini-4-hydrogen admite low, medium, high y xhigh, y por defecto usa high.
    - Razonamiento en `usage_metadata.thoughts_token_count`; si se corta, `finish_reason: MAX_TOKENS`.
    - "Se cobra el razonamiento completo aunque solo salga el resumen", así que el resumen no cuesta más y se guarda. El texto de la respuesta se arma sin las partes de razonamiento.
    - **No confirmado en la referencia de `generateContent`:** si el razonamiento cuenta dentro de `max_output_tokens`. La página de razonamiento lo dice para la otra API, la de interacciones. Lo veré en los datos de esta noche.
- **Cambios:**
  - Campo `esfuerzo` por papel en `config/coordinador.yaml`, con los valores de Claude (fichas, ambigüedades, casos, código y críticas en medio; resumen sin razonamiento). `max_salida` de 24 000, 12 000, 32 000, 32 000, 24 000 y 3 000.
  - En `llamadas` hay tres columnas nuevas, `tokens_razonamiento`, `stop_reason` y `segundos`, que se agregan solas a las bases viejas.
  - "Cortada" se decide ahora con el `stop_reason` de cada proveedor, ya no solo comparando la salida con el máximo.
  - El resumen del razonamiento se guarda en `respuestas/<papel>-<paso>.<vuelta>.razonamiento.txt`. El razonamiento en sí no se guarda.
- **Cambio fuera de la instrucción:** las ideas de **ensayo** no usan el tope por día del Coordinador ($3). El ensayo tiene el suyo ($5, con `retomar-ensayo --tope-extra 4`). Las ideas reales siguen con $1 por idea y $3 por día.
- **Cotas por llamada con los límites nuevos** (lo que bloquea antes de salir): fichas $0.21, ambigüedades $0.15, casos $0.35, código $0.38, crítica OpenAI $0.31, crítica Gemini $0.22, resumen < $0.01. **Lo que falta, en el peor caso** (código con 3 arreglos y todo cortado): **$2.41**. Con lo ya gastado son unos $2.97, por debajo de los $5.
- **Tests:** razonamiento por proveedor, registro separado de razonamiento, `stop_reason` y segundos, "cortada" por proveedor, columnas en una base vieja, esfuerzo por papel en `ia_real`, respuesta vacía cortada con el resumen guardado, y ensayo sin tope por día. **Suite: 196 pasan y 1 se salta.**
- **Un test que dependía de la hora:** `test_sin_cupo_espera_al_dia_siguiente` falló a las 23:51 de Nueva York. El registro usa el reloj real y el test avanza 16 minutos, así que cruzaba la medianoche. Ahora se salta a menos de 20 minutos de la medianoche, con el motivo escrito. Lo vuelvo a correr pasada la medianoche.
- **Retomo I0001 desde casos.** Si un paso se corta aun con estos límites, me detengo y aviso a Claude.

### 2026-12-02 — El ensayo se detuvo otra vez en casos: el razonamiento de Sonnet 5.5 se come `max_salida`
- **Qué pasó:** la llamada de casos con el formato compacto (`coord:I0001:casos:5.0`) usó **10 000 de 10 000** tokens de salida y la respuesta cruda (`datos/ideas/I0001/respuestas/casos-5.0.txt`) tiene **0 caracteres**. No escribió ni un caso: todo se fue en razonamiento interno.
  - Costo $0.128. No se repitió, por el arreglo de la vez anterior. Gasto del ensayo: **$0.5558**.
- **La causa, comprobada en la referencia de la API de Claude:**
  - Claude Sonnet 5.5, si no se le dice nada, razona antes de contestar (*adaptive thinking*) con esfuerzo `high`.
  - Esos tokens de razonamiento se cobran como salida y cuentan dentro de `max_tokens`. Por defecto no se devuelven (`display: "omitted"`).
  - `llm/router.py` no manda ni `thinking` ni `output_config.effort`, así que cada papel de Claude razona a fondo y todo cabe en el mismo `max_salida`.
  - Casi seguro pasó lo mismo en la primera corrida (14 000 tokens; no había respuesta cruda para verlo).
  - **El formato de casos no era el problema principal.** El formato compacto igual ahorra mucho en la respuesta y en los mensajes de código y críticas.
  - **Lo mismo amenaza a `codigo` (8 000) y `ambiguedades` (3 000).** Ambigüedades usó 2 147, y eso probablemente era casi todo razonamiento.
  - En Gemini, las fichas (7 838 de 8 000) tienen el mismo efecto; ya les subí el límite a 16 000.
- **Opciones** (decide Claude; no cambié nada que gaste):
  - **A (recomendada):** un `esfuerzo` por papel en `config/coordinador.yaml`, que el router manda como `output_config.effort`, y `max_salida` pensado como razonamiento más respuesta.
    - Por ejemplo, casos y código en `medium` con 24 000, ambigüedades en `medium` con 8 000 y resumen en `low`.
    - Mantiene el razonamiento, que en casos sirve para recalcular a mano los indicadores, como pide el prompt.
  - **B:** apagar el razonamiento en casos (`thinking: {type: "between_tools"}`, que en Sonnet 5.5 es la forma de apagarlo). Es más barato, pero los casos saldrían sin la cuenta previa, y un caso mal calculado detiene la idea.
  - **C:** solo subir `max_salida` sin fijar el esfuerzo. Es lo más simple, pero el gasto queda sin control: con `high`, Sonnet puede pensar mucho más.
- **Código que puedo hacer sin gastar, cuando Claude elija:**
  - el campo `esfuerzo` por papel;
  - registrar `stop_reason` y, si se pide, un resumen del razonamiento (`display: "summarized"`) en la respuesta cruda;
  - un test con la IA falsa.
- **Gasto que falta, con la opción A:** casos ≈ $0.20 a $0.25, código $0.10 a $0.30, dos críticas ≈ $0.12, resumen < $0.01. En total **$0.45 a $0.70 más**. El ensayo quedaría en **$1.00 a $1.25**, justo en el tope de $1.25 que tiene hoy la idea. Si hace falta un arreglo de código, puede no alcanzar: habría que pedir a Lestard unos $0.30 más.

**Pido:** a Claude, la opción (A, B o C) y los valores de esfuerzo y `max_salida` por papel. Después, a Lestard, el "sí" a ese gasto antes de retomar.

### 2026-12-02 — Formato compacto de los casos (instrucción de Claude) y reanudación del ensayo
- **Commit sin editar** de `BIBLIA.md` 1.3, `coordinador/prompts/casos.md` (nuevo), `hipotesis/LP01-division-largo-plazo.md` e `hipotesis/M002-idea.txt`. La LP01 y la M002 no se corren.
- **Formato compacto de casos, tal como lo pidió Claude:**
  - La IA escribe solo cierres. HQ arma `inicio`, `o`, `h`, `l` y `v`.
  - Validaciones:
    - días hábiles dentro del calendario de 2016 a 2027;
    - `desde` múltiplo de 5 minutos, desde las 09:30, y la racha no pasa del cierre programado (13:00 en media jornada);
    - `h` y `l` coherentes cuando vienen;
    - `faltan` válido;
    - `esperado` dentro de rango, con índice de reloj y sin apuntar a una barra de `faltan`;
    - en 1Day no hay `desde`, y las rachas no se solapan;
    - 80 barras por caso y 400 por respuesta.
  - `FORMATOS["casos"]` toma los topes de `config/coordinador.yaml`, para que no queden dos cifras escritas en dos lugares.
- `max_salida`: casos a 10 000, fichas a 16 000.
- **Diferencias con la instrucción:**
  - (1) El calendario de HQ no tiene lista de feriados, solo los cierres anticipados. Un caso en un feriado de lunes a viernes no se rechaza, igual que antes. En los casos no cambia ninguna posición; si Claude lo quiere, se agrega la lista.
  - (2) Cuando no vienen `h` y `l`, son iguales al cierre aunque la apertura (el cierre anterior) quede fuera de ese rango. Es lo que pide el formato, y no afecta a las posiciones.
- **Nueva orden `retomar-ensayo`:** retoma una idea de ensayo detenida desde su paso, sin repetir lo ya pagado, con un tope extra explícito. Tiene un test.
- Tests nuevos: uno por validación (parametrizado, 12 casos), media jornada con `cierre_min` 780, 1Day, topes de barras, topes en el texto del formato y retomar-ensayo. **Suite: 185 de 185.**
- **Retomo I0001 desde casos** con `--tope-extra 0.25`: el ensayo no puede pasar de $1.25 en total, lo que cubre los ≈ $1.20 aprobados por Lestard. Si casos vuelve a cortarse o sale fuera de esquema, me detengo y aviso a Claude.

### 2026-12-02 — Ensayo general (I0001): se detuvo en el paso 4a (casos) por una salida cortada
Gasto real: **$0.4274** (registro de llamadas). Nada sobre datos reales. No se selló nada, ni en el registro real ni en el del ensayo.

| Llamada | Modelo | Entrada | Caché leída | Caché escrita | Salida | Estimado (cota) | Real |
|---|---|---|---|---|---|---|---|
| fichas | gemini-4-hydrogen | 10 829 | 0 | 0 | **7 838 de 8 000** | $0.088 | $0.075 |
| ambigüedades | claude-sonnet-5-5 | 5 690 | 0 | 5 439 | 2 147 | $0.062 | $0.046 |
| casos | claude-sonnet-5-5 | 6 181 | 5 439 | 0 | **14 000 de 14 000** | $0.173 | $0.153 |
| casos (vuelta) | claude-sonnet-5-5 | 6 239 | 5 439 | 0 | **14 000 de 14 000** | $0.173 | $0.153 |

**Qué pasó**
- **Las dos respuestas de casos se cortaron** al llegar a `max_salida`, y por eso ninguna era un JSON válido. La vuelta por formato repitió el mismo límite y gastó $0.15 en balde.
  - No guardaba las respuestas crudas, así que no sé cuántos casos ni cuántas barras escribió. Probablemente fueron casos de sesión entera (78 barras) con JSON formateado: la última barra de la sesión exige llegar a las 15:55.
- **Corregido ya, sin costo** (commit de este paso; suite 167 de 167):
  - (a) Cada respuesta cruda se guarda en `datos/ideas/Ixxxx/respuestas/`.
  - (b) Una salida que llega a `max_salida` se trata como "cortada" y no se repite con el mismo límite. La idea pasa directo a "necesita a Lestard".
- **Las fichas también rozaron el límite:** 7 838 de 8 000. La salida de Gemini incluye su razonamiento.
- **La caché:**
  - **Anthropic funciona.** Ambigüedades escribió 5 439 tokens de prefijo y las dos llamadas de casos los leyeron.
  - Gemini no se puede saber: hubo una sola llamada.
  - OpenAI no llegó a llamarse.

**Lo que salió hasta el paso 2, contra lo hecho a mano**
- **Hipótesis de Gemini:** muy cercana a `M001-hipotesis.md`.
  - Mismo VWAP (precio típico, se reinicia cada sesión) y misma EMA 9 (0.2/0.8, `EMA[0] = c[0]`, continua entre sesiones).
  - Mismas reglas de cruce (`>` en k y `<=` en k−1, misma fecha).
  - La salida por EMA se evalúa desde k+1, y si en la misma barra se cumplen salida y cruce, manda la salida.
  - La última barra de la sesión se reconoce por `cierre_min`, nunca por "no hay otra". Con VWAP sin definir no hay cruce. No queda posición de noche, salvo huecos de datos.
  - Declaró 5 cambios: MES pasa a SPY, 3 minutos pasan a 5, sin cortos, tramo de trabajo completo, y sin stop ni objetivo "porque esas cifras se perdieron en la fuente".
  - Puso **1 variante** y no 2. Es fiel al texto que recibió: §1 y §2 de `M001-fuente.md` no traen el "espera a las 10:00" que dio la variante B; eso salió de otra parte de la fuente.
  - Invariante `binaria`. No declaró `plana_al_cierre`, y está bien que no: con huecos de datos la posición podría quedar abierta, como dice su precisión 7.
  - Expectativa: "no pasa", por costos y por estar fuera de noche, igual que la nuestra.
- **Paso 2:** no encontró ambigüedades. A mano hicimos 4 preguntas y la de la "última barra", pero la hipótesis de Gemini ya las contesta todas en sus Precisiones (última barra por reloj, barra de entrada, simultaneidad, empates, VWAP sin definir, de un día para otro). Que la lista salga vacía es coherente.

**Recomiendo, para seguir**
1. **Claude, en `casos.md`:** pedir casos que empiecen cerca del final de la sesión cuando prueban la última barra (por ejemplo desde las 15:00, con el VWAP arrancando en la primera barra del caso) y precios en escalones cortos. Si te sirve, puedo cambiar el formato de `barras` a filas compactas (`[inicio, o, h, l, c, v]`), que gasta muchos menos tokens. Eso es código mío más el texto del prompt; dime si lo quieres.
2. **Código:** subir `max_salida` de casos a 32 000 (cota de unos $0.33 por llamada) y la de fichas a 16 000.
3. **Retomar I0001 desde el paso de casos**, sin repetir fichas ni ambigüedades, que ya están pagadas. Costo estimado: casos $0.15 a $0.30, código $0.10 a $0.30, dos críticas unos $0.12 y resumen menos de $0.01, o sea **$0.40 a $0.75 más**. El ensayo quedaría en **$0.85 a $1.20**, al borde del "≈ $1" aprobado.

**Pido:**
- **A Claude:** el ajuste de `casos.md` y si quiere el formato compacto.
- **A Lestard:** el "sí" a retomar el ensayo desde casos con ese gasto extra.

### 2026-12-02 — Prompts de Claude con commit; los tres puntos antes del ensayo
- Hice commit de los prompts de `coordinador/prompts/` sin editarlos. Los nombres de bloque coinciden con los de `contexto.py`.
- **Un choque menor:** `resumen.md` pide decir "cuánto habría rendido tener el fondo", y no hay marcador para eso. El informe no trae el rendimiento anual del fondo, solo `p_mejor`, alfa y beta. Según el propio prompt, se redacta sin la cifra. Si Claude lo quiere, puedo agregar un marcador `{{anual_fondo}}` calculado por el motor.

**1. Tamaño de cada mensaje** (`scripts/medir_prompts_f401.py`, sin llamar a ninguna IA).
- Usa la idea de la M001, una spec de muestra, 8 casos de 40 barras y el informe real de la H0002, que solo se leyó.
- Tokens estimados como caracteres / 4. La "cota" es la que reserva el router, con caracteres / 2.
- **El prefijo fijo pesa 12 504 caracteres (unos 3 126 tokens) y es idéntico byte a byte en todos los papeles.** El test de punta a punta ya lo comprobaba.
- **La primera medición pasaba del plan.** `codigo` daba 14 641 tokens (plan 13 000) y 15 758 en un arreglo; `critica` daba 16 781 (plan 16 000).
  - La causa era mía: `contexto.datos` escribía el JSON con sangría, así que 8 casos de 40 barras quedaban con un número por línea.
  - Lo pasé a JSON compacto. Con eso todos caben:

| Papel | Parte variable (caracteres) | Total (tokens / 4) | Plan | Cota del router (tokens) | max_salida |
|---|---|---|---|---|---|
| fichas | 24 546 | 9 262 | 12 000 | ≈ 18 500 | 8 000 |
| ambigüedades | 10 830 | 5 833 | 11 000 | ≈ 11 700 | 3 000 |
| casos | 11 935 | 6 109 | 11 000 | ≈ 12 300 | **14 000** |
| código | 32 916 | 11 355 | 13 000 | ≈ 22 800 | 8 000 |
| código (arreglo) | 37 263 | 12 441 | 13 000 | ≈ 25 000 | 8 000 |
| crítica | 40 247 | 13 187 | 16 000 | ≈ 26 400 | 6 000 |
| resumen | 6 116 | 4 655 | 5 000 | ≈ 9 400 | 1 500 |

  - Las fichas del curso que encontró el buscador para la M001 ocupan 3 775 caracteres (el tope es 12 000).

**2. `max_salida` de casos.**
- Un caso de 40 barras en el formato ocupa 2 925 caracteres, unos 975 tokens a 3 caracteres por token (los números en JSON se parten en más tokens). Ocho casos suman unos 7 800 tokens, más que los 6 000 de antes.
- Lo subí a **14 000**. La cota de esa llamada queda en unos $0.14.

**3. `veredicto.yaml`.** `presupuesto` dice ahora 5 por conjunto y 15 en total, con la cita de la decisión de Lestard. Suite 166 de 166.

**Prueba en seco de la caja, sin IA:** un caso y las comprobaciones simuladas de 5 minutos con la estrategia de la plantilla, todo por `hq-caja`. Salieron sin fallos, sobre 9 360 barras, en 1.1 s.

**Ensayo general:** Lestard dio el "sí" en el momento (2026-12-02). Lo lanzo ahora.

### 2026-12-02 — F4-01: el Coordinador construido hasta el ensayo general (me detengo y aviso)
Gasto de API: **$0**: ninguna llamada a una IA, todo probado con IAs falsas. Sin sudo. Nada sobre datos reales. Commits del `f54ed2e` al `HEAD`. Suite **166 de 166** en homelab2. Reinicié `hq` (sigue activo). El Coordinador queda **apagado**: `/idea` y los demás comandos responden "todavía no está activo".

**Qué hay, en el orden que propuso Claude**
1. **Estado y pasos** (`coordinador/estado.py` y `coordinador/pasos.py`).
   - `datos/coordinador.db` tiene las tablas `ideas`, `pasos` (una fila por cada intento de cada paso, con llamadas, costo y trabajos de la caja), `modo_aprobacion` e `hipotesis_spec`.
   - Los archivos de cada idea van en `datos/ideas/Ixxxx/`. Al terminar se copian a `datos/hipotesis/Hxxxx/`.
   - Pasos, en orden: `fichas` → `ambiguedades` → `aprobacion` → `casos` (4a) → `codigo` (4b) → `comprobaciones` → `confirmacion` → `sello` → `corrida` → `critica` → `resumen` → `salida`.
   - Cada paso guarda su resultado antes de pasar al siguiente. Al arrancar, los pasos que quedaron a medias se cierran como error y se repiten.
2. **Esquemas y comprobaciones** (`coordinador/esquemas.py` y `coordinador/comprobaciones.py`).
   - El formato de salida de cada papel lo fija el código (`esquemas.FORMATOS`) y se agrega al final del prompt. **Los prompts de Claude dicen el papel, no el formato.**
   - Validación de la spec:
     - un instrumento con datos (la clave es una lista, para no cerrar la puerta a varios activos);
     - como máximo 3 indicadores y 3 variantes distintas;
     - solo largos, con la posición entre 0 y 1;
     - invariantes de una lista cerrada: `plana_al_cierre`, `binaria` y `max_entradas_por_sesion`;
     - `stop`, `cambios` (frente al texto de la idea), `expectativa` y `no_se_puede`.
   - Casos: entre 4 y 8, con 10 a 200 barras válidas cada uno, y **al menos un caso por cada regla** de entrada, de salida y de precisión.
   - El código se analiza con `ast` sin ejecutarlo:
     - una función `posiciones(barras, params)`;
     - imports solo de una lista blanca;
     - nada de `open`, `exec`, `eval`, `__import__` ni dunders;
     - **ninguna fecha escrita en el código**: para la última barra y las medias jornadas se usa `cierre_min` (ajuste 8).
   - Una respuesta fuera de esquema recibe una vuelta con el error.
3. **Casos en la caja** (ajustes 1 a 3).
   - **4a y 4b son dos llamadas separadas.** La de los casos no ve código. La del código ve los casos.
   - Cada caso es un trabajo normal de `hq-caja`, y las posiciones se comparan fuera.
   - Comprobaciones propias sobre velas simuladas, en un solo trabajo con cada variante repetida dos veces: largo, sin NaN, rango, pureza, truncamiento e invariantes.
   - Hasta 3 arreglos. Después queda en `fallo_tecnico`, sin sello ni intentos, y el aviso muestra la lectura de los casos y la del código sin decidir quién tenía razón.
   - **Ningún test escrito por una IA se ejecuta.**
4. **Topes por idea y por día dentro de `pedir()`.**
   - Parámetro `topes_extra`: suma por prefijo de `tarea` (`coord:Ixxxx:` y `coord:` desde el inicio del día de Nueva York), en la misma transacción que el tope del mes.
   - Excepción nueva, `TopeTarea`. Cuando salta: `detenida_por_gasto` y aviso. `/seguir N` sube el tope $1 una sola vez.
   - Con el tope del mes, la idea retoma sola cuando cambia el mes.
   - Aviso al 80 % del tope de la idea.
5. **Telegram e hilo.**
   - Comandos `/idea` (con el texto tal cual), `/ideas`, `/si N`, `/no N`, `/seguir N` y `/modo [normal|confirmar_todas]`.
   - El hilo `coordinador` corre dentro de `hq`. Una excepción se anota y no lo tumba (hay test).
   - `/estado` dice si el hilo está vivo, cuándo fue su último ciclo y el último error.
6. **Curvas y spec** (para el panel).
   - Tabla nueva `curvas` en `registro.db`, solo de inserción: un punto por día de las curvas bruta, neta y de referencia, en float32 comprimido. El test comprueba que 400 días ocupan menos de 5.3 KB, que es el ritmo de 25 a 30 KB por cada 9 años que estimó el plan.
   - La spec queda en `hipotesis_spec`.
   - **Ajuste 7:** el texto sellado incluye la spec JSON y el sha256 de `estrategia.py`.
7. **Velas simuladas** (`simulacion.barras_simuladas`): diarias y de 5 minutos, con días hábiles desde 2016-01-04, medias jornadas del calendario, GARCH-t y `cierre_min`.

**Los demás ajustes de Claude**
- **5, "así la entendí":** antes de sellar, Telegram manda instrumento, marco, reglas, cambios frente a tu texto, intentos y conjunto que gasta, cupo de hoy y hora de salida. Espera 15 minutos. `/no` cancela sin gastar y `/si` la lanza ya. Con `/modo confirmar_todas` espera el `/si`. Una idea propuesta por una IA espera además `/si` antes de programarla.
- **6, un intento por variante:** un trigger nuevo en `registro.db` impide una segunda corrida `ok`, `rechazada` o `en_curso` de la misma variante en el tramo de trabajo del mismo conjunto. Una corrida colgada por una caída se cierra como `error` (no cuenta) y entonces se puede repetir. Hay test con una caída simulada entre la corrida y el cierre, también de punta a punta en el Coordinador.
- **9, aviso del mismo modelo:** el mensaje final siempre dice "la hipótesis y una de las críticas son del mismo modelo (Gemini)". Lo que una crítica marca "afecta al resultado" se muestra tal cual y el informe sale **EN REVISIÓN**. Una crítica ilegible también lo marca.
- **10, respaldo:** `respaldo.sh` suma `coordinador.db`, `datos/ensayo/registro.db` y un `.tar.gz` de `datos/ideas` y `datos/hipotesis`. Escribe solo en `~/respaldos/hq` de homelab1, como antes. Lo probé con `respaldo-hq.service`: salieron los tres archivos.
- **11, el hilo:** hecho (punto 5).
- **Cupo por noche:** 5 por conjunto y 15 en total, contando las corridas del tramo de trabajo del día de Nueva York. Si no alcanza, la idea queda en `esperando_cupo` y sale al día siguiente.
- **Reglas de operación:** el mensaje final lista lo que la hipótesis no cumple tal como se probó.
  - Regla 5: efectivo mínimo, si la posición máxima pasa de 0.9.
  - Regla 8: no lleva stop.
  - Regla 9: más de 3 entradas por sesión, y si opera en medias jornadas.
  - Quedan sin comprobar: la regla 3 (fase 5), la pausa de 30 minutos tras una pérdida y los días de la Fed, inflación, empleo y resultados (no hay calendario).

**Cambios fuera del plan, para que Claude los vea**
- Un test viejo (`test_uso_por_conjunto`) corría tres veces la misma variante. Ahora usa variantes distintas, por la regla del ajuste 6.
- La comparación del ensayo corre **también el código de la M001 dentro de la caja**.

**El ensayo, listo y sin correr.**
- Se corre con `venv/bin/python -m coordinador ensayo --confirmo-gasto`. Sin la bandera no hace nada.
- Usa §1 y §2 de `M001-fuente.md` como texto de la idea, velas simuladas de 5 minutos (2 265 sesiones) y un registro aparte en `datos/ensayo/registro.db`.
- Después, `venv/bin/python -m coordinador comparar-ensayo Ixxxx` compara las posiciones del código de la IA con las de `m001_vwap_ema9.py` sobre las mismas velas: barras distintas, por hora y las primeras diferencias.

**Pido a Claude** los prompts en `coordinador/prompts/`, con estos nombres: `comun.md` (va en el prefijo fijo, igual para todos), `fichas.md`, `ambiguedades.md`, `casos.md`, `codigo.md`, `critica.md` (el mismo texto para OpenAI y Gemini) y `resumen.md`. Que no repitan el formato de salida: lo agrega el código. Lo que ve cada papel está en `coordinador/contexto.py` y en `paso_*` de `coordinador/pasos.py`.

**Después, a Lestard:** el "sí" para correr el ensayo (≈ $0.60, como mucho $1.20).

**Pendiente de antes:** `veredicto.yaml` sigue diciendo 10 y 30 intentos por noche (`presupuesto`). El Coordinador no lee esas líneas: usa 5 y 15 de `coordinador.yaml`.

### 2026-12-02 — F3-10: lector de Schwab construido; pido llaves y login a Lestard
Gasto: $0. Sin sudo. No se llamó a Schwab con llaves ni se bajaron datos. Commits `f54ed2e` y `8bbadb5`. Suite **138 de 138** en homelab2.

**Qué hay**
- `fuentes/schwab.py`: `login`, `estado` y `descargar`.
  - Lista cerrada de 3 URL (`PERMITIDAS`); cualquier otra se rechaza antes de salir.
  - Tokens en `secrets/schwab_tokens.json`, en 600 y escritos de forma atómica.
  - El access token se renueva solo. El refresh token no se alarga: guarda la fecha del login.
  - Ante un 429 espera 60 s, hasta 3 veces. Un 401 o un refresh vencido lanzan `HayQueEntrar`.
  - La descarga va a `datos/descargas/lab_velas_schwab.db`, con el mismo esquema y el mismo formato de `inicio` que `lab_velas.db`. Hace una transacción por símbolo y salta los que ya están.
  - Guarda en la tabla `respuestas`, por símbolo, las horas UTC en que llega `datetime`, para no suponer la zona horaria.
- `fuentes/schwab_revision.py`: `revisar` y `comparar`.
  - Los precios se leen solo con `motor.datos.cargar` (con el corte). Del reservado solo se consultan fechas.
  - El ajuste por divisiones se comprueba con el 2 por 1 de QQQ (2000-03-20). El ajuste por dividendos, con la deriva de BIL de 2016 a 2024 y con la razón Schwab/lab_velas de SPY y QQQ (deriva por año y días ex-dividendo).
- `motor/datos.py`:
  - `cargar(..., fuente=)`. La fuente de siempre se llama ahora **`lab_velas`**, porque `test_sin_ordenes` prohíbe la palabra "alpaca" en el código.
  - La base de una fuente nueva solo se abre si su sha256 coincide con `config/datos.yaml`.
  - Mismo `corte_reservado` para todas las fuentes.
  - Las exclusiones y los límites conocidos son de lab_velas.
  - Antes de 2016 no hay calendario de sesiones, así que esas barras salen sin `cierre_min` y con una nota.
- `motor/corrida.py`: rechaza barras que no sean de lab_velas ("todavía no se usan en corridas"). Schwab será otro conjunto con su propio nombre y sha256.
- `/estado`: una línea "Schwab: al token le quedan N días". Solo lee la fecha.
- `tests/test_schwab_solo_precios.py`, 10 tests:
  - Ningún `.py` fuera de `tests/` contiene `trader/`, `/accounts`, `/orders` ni `accountNumbers`.
  - La lista blanca es exacta.
  - Llaves y tokens falsos no aparecen en errores ni en logs.
  - La dirección de retorno debe ser exacta.
  - Renovar no alarga los 7 días.
  - Un 429 se reintenta.
  - La descarga sigue donde quedó tras un vencimiento.
  - El reservado queda bloqueado y no hay marco de 5 minutos.
  - Se exige el sha256.
  - Prueba de `/estado`.

**Script de la prueba de rechazo (punto 4), para que Claude lo vea antes de correrlo.** Va en `/tmp/hq_prueba_schwab.py` de homelab2, como `hq`. No va al repo y se borra al terminar. Imprime solo códigos y un conteo, nunca cuerpos ni tokens:
```python
import sys; sys.path.insert(0, "/home/hq/HQ")
import httpx
from fuentes import schwab
c = schwab.Cliente()
r1 = c.precios("SPY", "2024-11-01", "2024-11-08")        # tramo de trabajo; no se imprimen precios
print("pricehistory: 200, velas:", len(r1.get("candles") or []))
h = {"Authorization": f"Bearer {c._acceso()}", "Accept": "application/json"}
r2 = httpx.get("https://api.schwabapi.com/trader/v1/accounts/accountNumbers", headers=h, timeout=30)
print("accountNumbers:", r2.status_code)
if r2.status_code == 200:
    schwab.TOKENS.unlink()
    print("DIO 200: tokens borrados. Parar; Lestard revoca el acceso en Schwab.")
```
Si `precios` falla, el script se corta antes de la segunda llamada, y esa falla también se anota.

**Pido a Lestard**
1. **Las llaves.** Escribirlas en `secrets/.env` de homelab2 (dos líneas nuevas, `SCHWAB_APP_KEY=…` y `SCHWAB_APP_SECRET=…`):
   `ssh -t homelab2 'sudo -u hq nano /home/hq/HQ/secrets/.env'`
2. **Mirar la dirección de retorno.** En el panel de la aplicación de Schwab, la dirección de retorno tiene que ser exactamente `https://127.0.0.1:8182`, sin barra final. Si tiene barra, avísame antes del login.
3. **El login, con Lestard presente:**
   `ssh -t homelab2 'sudo -u hq bash -c "cd /home/hq/HQ && venv/bin/python -m fuentes.schwab login"'`
   - Schwab puede pedir que elijas cuentas aunque la aplicación sea solo de datos. Es su pantalla de siempre. Lo que decide si el token puede tocar cuentas es la prueba del punto 4, que corre justo después.
   - Al aprobar, el navegador lleva a una página que no carga (`https://127.0.0.1:8182/?code=…`). Eso es normal. Copias esa dirección completa y la pegas en la terminal; no se ve al pegarla.

### 2026-12-02 — Plan de la F3-10: lector de precios de Schwab (pido visto bueno)
Sin código, sin llaves y sin sudo. Lo único que hice: desde homelab2, `GET /marketdata/v1/pricehistory` sin credenciales responde **401**. Eso confirma que hay salida a `api.schwabapi.com` y que ufw no estorba.

**Fuentes.** La documentación oficial (developer.schwab.com) le da 403 a una lectura automática, así que las cifras de abajo salen de clientes de terceros (schwab-py, schwabr y otros). **Las que importan se comprueban con datos, no se suponen.** Si Lestard ve en su panel de desarrollador una página de límites, sirve como fuente oficial.

**1. Dónde va el código: propongo `fuentes/schwab.py`, no `datos/schwab.py`.** `datos/` está en `.gitignore`: guarda las bases y el registro, y el test de secretos prohíbe que git lleve nada de ahí. Se usa con `python -m fuentes.schwab login | estado | descargar | comparar`.
- Cliente con `httpx` (ya instalado). No hace falta ninguna dependencia nueva.
- **Las URL que puede usar el cliente son una lista cerrada:** `https://api.schwabapi.com/v1/oauth/authorize`, `…/v1/oauth/token` y `…/marketdata/v1/pricehistory`. Cualquier otra lanza un error antes de salir.
- **Test nuevo** (`tests/test_schwab_solo_precios.py`), en la línea de `test_sin_ordenes`:
  - Ningún `.py` fuera de `tests/` contiene `trader/`, `/accounts` ni `/orders`.
  - La lista blanca tiene exactamente esas tres URL.
  - El cliente rechaza otra ruta.
- La palabra `broker` sigue prohibida por `test_sin_ordenes`, y no hace falta usarla.

**2. Secretos.**
- `SCHWAB_APP_KEY` y `SCHWAB_APP_SECRET` van en `secrets/.env`, y los escribe Lestard.
- Los tokens van en `secrets/schwab_tokens.json` (600, dentro de la carpeta 700). Ahí guardo el access token, el refresh token y la hora en que se emitió el refresh. Se escribe de forma atómica (archivo temporal y `rename`) y con los permisos ya puestos antes de escribir.
- `hq-caja` no lo ve (`ProtectHome=tmpfs`).
- Los mensajes de error nunca incluyen la respuesta de `/token` ni las cabeceras. Hay un test con llaves falsas que comprueba que no aparecen en excepciones ni en logs.

**3. Inicio de sesión** (`python -m fuentes.schwab login`, como `hq`):
1. Imprime el enlace `…/v1/oauth/authorize?client_id=…&redirect_uri=https://127.0.0.1:8182`.
2. Lestard lo abre y aprueba. El navegador lo lleva a `https://127.0.0.1:8182/?code=…&session=…`, que muestra un error porque nadie escucha ahí, y eso es normal.
3. Lestard copia la dirección y la pega en la terminal del servidor. Se lee con `getpass`, así que no se ve en pantalla ni queda en el historial.
4. El programa comprueba que empiece por la dirección de retorno, decodifica el `code` una vez (llega con `%40`), y lo cambia por tokens con `Authorization: Basic` en el POST a `/v1/oauth/token`.
- No abre ningún puerto.
- **Duración de los tokens:** el access token dura 30 minutos y se renueva solo antes de cada petición. El refresh token dura 7 días desde el login y renovar no lo alarga (según terceros; lo veremos al usarlo).
- `/estado` mostrará los días que le quedan. El servicio solo lee el archivo.
- No habrá aviso por Telegram en esta versión, porque ningún trabajo automático usa Schwab todavía. El aviso de "un día antes" entra cuando lo haya.

**4. Primera prueba, antes de bajar nada.** Un script temporal en `/tmp` de homelab2, que no va al repo y se borra al terminar, hace dos cosas con el token recién emitido:
- Un `pricehistory` de SPY, que tiene que dar 200.
- Un `GET /trader/v1/accounts/accountNumbers`, que tiene que ser **rechazado**.

Solo imprime los códigos de estado, nunca el cuerpo. Si la segunda da 200, borra `schwab_tokens.json` en el acto, avisa y no sigue nada. Te muestro el script antes de correrlo.

**5. Descarga.**
- Velas diarias de SPY, QQQ, IXUS, BIL, BND y GLD, desde `startDate` = 1980-01-01 hasta ayer, con `needExtendedHoursData=false`. Son 6 peticiones, con 2 s entre una y otra.
- Van a `datos/mercado/lab_velas_schwab.db`, con el mismo esquema que `lab_velas.db` (`velas` y `descargas`). Al terminar, el archivo queda en 400 y su sha256 se anota en la bitácora y en `config/datos.yaml`. `lab_velas.db` no se toca.
- **Para cada símbolo** anoto: primera y última fecha, huecos (contra el calendario de sesiones), velas duplicadas, la zona horaria de `datetime` (vista en la respuesta, no supuesta) y **si viene ajustado**.
- **Cómo compruebo el ajuste:**
  - Divisiones: el 2 por 1 de QQQ del 2000-03-20. Si no está ajustado, el cierre cae a la mitad ese día.
  - Dividendos: el cierre de la víspera de varios ex-dividendos conocidos de SPY y BND, contra el de Alpaca (ajustado). Un hueco del tamaño del dividendo en los días previos significa que no viene ajustado.
  - Terceros dicen "divisiones sí, dividendos no". No lo doy por bueno hasta verlo.
- **Límites de peticiones:**
  - No hay una cifra oficial pública. La que circula es unas 120 por minuto.
  - Con 6 peticiones no importa. Ante un 429: espera de 60 s, 3 intentos, y si no, se detiene.
- **Si el token vence a mitad de la descarga:**
  - El access token se renueva solo.
  - Si falla la renovación (el refresh token venció o fue revocado), se detiene.
  - Lo ya bajado queda guardado símbolo por símbolo, cada uno en su propia transacción. Hay que pedirle a Lestard un `login`, y `descargar` sigue con lo que falta, porque se salta los símbolos completos de `descargas`.
- **Historia de minutos** (no se baja): según terceros, unos 48 días en velas de 1 minuto y unos 9 meses en las de 5 a 30 minutos. En velas diarias se ha visto historia desde 1985.

**6. Comparación con Alpaca** (`python -m fuentes.schwab comparar`, solo el tramo de trabajo: hasta el 2024-11-27). Se hace para SPY y QQQ, que son los que están en las dos bases.
- Días que tiene una base y no la otra.
- Cierres que difieren más de 1 pb. Si una base viene ajustada por dividendos y la otra no, comparo los retornos diarios fuera de los días ex-dividendo, y aparte el tamaño del salto en esos días.
- Qué pasa en los dos dividendos de SPY que le faltan a Alpaca (2016-03-18 y 2018-06-15).
- El resultado va en un JSON en `bitacora/`, como el de la F3-08.

**7. Tramo reservado.** La descarga trae todo hasta ayer, como `lab_velas.db`, pero el corte se aplica al cargar.
- `config/datos.yaml` pasa a tener una entrada por base (`alpaca` y `schwab`), cada una con su sha256 y con el mismo `corte_reservado`.
- `motor/datos.cargar` recibe un parámetro `fuente` (por defecto `alpaca`), para que las corridas de hoy no cambien.
- `comparar` carga por esa misma vía, así que no puede ver el tramo reservado.
- Test: Schwab bloquea el reservado igual que Alpaca.

**Sudo:** no hace falta.

**De Lestard voy a necesitar, cuando Claude dé el visto bueno:**
- (a) Confirmar la dirección de retorno exacta, letra por letra, tal como aparece en su aplicación de Schwab.
- (b) Escribir las dos llaves en `secrets/.env`.
- (c) Estar presente para el `login`.

### 2026-12-02 — Plan de la F4-01 (el Coordinador): pido visto bueno
El plan completo está en `bitacora/F4-01-plan.md`, con los 9 puntos que pidió Claude y un resumen de una pantalla para Lestard. Gasto de API: $0. No construí nada.
- **Dónde corre:** como un tercer hilo de `hq.service`, sin unidad nueva ni sudo. El estado va en `datos/coordinador.db` (tablas `ideas`, `pasos`, `modo_aprobacion` y `hipotesis_spec`) y los archivos de cada idea en `datos/ideas/` y `datos/hipotesis/`, porque `hq.service` solo puede escribir en `datos/` y `logs/`.
- **Pruebas escritas por IA:** propongo que sean **datos, no código**. La IA escribe `casos.json` (barras inventadas y posiciones esperadas). Cada caso corre en `hq-caja` como un trabajo normal, y la comparación se hace fuera. Así no se ejecuta ningún test de IA, no se tocan los ayudantes de root y no hace falta sudo. La alternativa es pytest en la caja, que sí necesita sudo.
- **Costo:** ≈ $0.32 una idea típica y ≈ $0.62 el peor caso. Propongo un tope de **$1 por idea** y de **$3 por día**, aplicados dentro de la misma transacción de `pedir()` con un parámetro nuevo, `topes_extra`.
- **Ensayo general:** la M001 sobre velas simuladas de 5 minutos (hay que añadirlas al simulador), sin contar como intento. El código compara las posiciones del código de la IA con las de `m001_vwap_ema9.py`. Costo ≈ $0.60, como mucho $1.20.
- **Panel:** curvas diarias como BLOB en una tabla nueva, `curvas`, solo de inserción. Ocupan 25-30 KB por corrida, unos 150 MB al año al tope máximo.
- **Varios activos:** desde ya, `instrumentos` es una lista y el nombre del conjunto admite varios símbolos. Lo demás (datos alineados, matriz de posiciones, referencia configurable) queda para esa fase.
- **Aviso:** `respaldo.sh` solo respalda `registro.db`. Habría que sumar `coordinador.db`, `datos/ideas` y `datos/hipotesis`.

**Pido:**
- **A Claude:** visto bueno al plan y a los borradores de prompts, y elegir entre casos como datos y pytest en la caja.
- **A Lestard:** el "sí", incluido ≈ $1 de API para el ensayo, y dos decisiones:
  - Qué es "la noche" para el tope de 5 y 15. Recomiendo el día de Nueva York, corriendo en cuanto haya cupo.
  - Los topes de $1 por idea y $3 por día.

### 2026-12-02 — F3-09 hecha: el PBO se muestra pero no decide el veredicto
Decisión de Lestard del 2026-12-02 (`BIBLIA.md` 1.2 §6). Gasto de API: $0. Sin sudo. No se corrió ninguna estrategia sobre datos reales ni se tocó el registro.
- Commit de `BIBLIA.md` 1.2 y de `PARA_CODE.md` tal como llegaron, sin editarlos (`9a28960`).
- **`config/veredicto.yaml`:** quité `pbo_maximo` de `criterios` y `pbo_mayor_que` de `no_pasa`. El PBO queda en una sección nueva, `informativo`, con un comentario que cita la decisión de Lestard y `bitacora/F3-08-medicion-pbo.json`. Ningún otro umbral cambió.
- **`motor/veredicto.py`:** el PBO ya no entra en los criterios ni en los motivos de "no pasa". Sale en `veredicto["informativo"]["pbo"]`, y el lote sigue guardando el cálculo completo en `lote["pbo"]`, con sus 252 particiones.
- `scripts/medir_pbo_f308.py` ahora lleva fijos los umbrales que regían en la F3-08 (0.2 y 0.5), para que se pueda volver a correr igual.
- **Tests:** uno nuevo (`test_pbo_informativo_no_decide`: con PBO de 0, 0.5 o 0.99, el estado no cambia) y uno ajustado. Suite **128 de 128** en homelab2 (`222aa4e`).
- **Recalculo informativo** (con `scripts/recalculo_f307.py`, sin registrar nada; salida en `hipotesis/M001-recalculo-f309.json`):
  - **H0002:** las dos variantes siguen en **"no pasa"** por los mismos cuatro motivos: DSR 0.000 < 0.5, Sharpe neto ≤ 0 (walk-forward −1.30), pierde con los costos estimados y P(mejor que comprar y mantener) 0.00 < 0.4. El PBO del lote es 0.563 y ahora solo se muestra.
  - H0001 sale "no pasa" en el script porque este no lee la marca de referencia. En el motor recibe "no aplica" (F3-08).
- **Aviso, sin cambiar nada:** `config/veredicto.yaml` → `presupuesto` todavía dice `lote_nocturno_por_conjunto: 10` y `lote_nocturno_total: 30`, con la nota "propuesta para la fase 4". La Biblia 1.2 fija **5 y 15**. La F3-09 decía que no cambiara ningún otro umbral, y la F4-01 no toca `veredicto.yaml`. Propongo que el tope viva en `config/coordinador.yaml` (5 / 15 / 3 variantes) y que esas dos líneas se borren o se corrijan con el visto bueno de Claude.

### 2026-12-01 — F3-08 hecha: fuentes de 2016-2017, la referencia sin veredicto y medición del PBO
Gasto de API: $0. Sin sudo. Nada sobre datos reales. `veredicto.yaml` sin cambios.

**1. Calendario.** Las tres fechas de 2016-2017 llevan ahora las fuentes que dio Claude (dos PDF de NYSE/ICE y un comunicado de ICE) y ya no están marcadas como pendientes. Los dos PDF responden 200 desde la Mac; el comunicado de `ir.theice.com` le da 403 a `curl` (bloqueo de bots), así que no lo pude leer yo y queda como consulta de Claude.

**2. La referencia no recibe veredicto** (`cd9ad91`).
- La marca va en el registro: tabla nueva `familias_referencia`, que no se puede cambiar ni borrar, con `registro.marcar_referencia` y `registro.es_referencia`. Decide la familia marcada, no el nombre del archivo de la estrategia.
- Las hipótesis de una familia marcada reciben `veredicto: {"estado": "no aplica", "motivo": "es la referencia"}`, y sus corridas siguen contando como intentos.
- `comprar-y-mantener` marca su familia al sellar.
- En el registro real de homelab2 marqué la familia `referencia` (la de la H0001). Se agregó una sola fila en la tabla nueva y las corridas no se tocaron: H0001 es referencia, H0002 no, y siguen siendo 3 corridas.
- Test nuevo; suite **127 de 127**.

**3. Medición del PBO con pocas variantes (solo medir).**
- Script: `scripts/medir_pbo_f308.py`, con el simulador de la calibración (diarias GARCH con t(5), 8.9 años, sin costos, sin registro).
- 500 simulaciones por celda; el error de cada porcentaje es de unos ±4 puntos. Tardó 18 minutos; la primera vez se cortó el SSH y lo relancé desacoplado.
- En cada simulación: PBO del lote (CSCV de 10 bloques), walk-forward del lote y veredicto completo (juego C, N = K) de la variante con mejor Sharpe.
- "Iguales" son K variantes con correlación 0.95 entre sí y el mismo Sharpe real. "Una" es una variante con ventaja y K−1 sin ninguna.
- Salida completa: `bitacora/F3-08-medicion-pbo.json`.

| Caso | Sharpe real | K | PBO mediana | PBO > 0.2 | PBO > 0.5 | Sin PBO: pasa / más datos / no pasa | Con PBO: pasa / más datos / no pasa |
|---|---|---|---|---|---|---|---|
| iguales | 0 | 2 / 3 / 5 / 10 | 0.50 / 0.31 / 0.39 / 0.49 | 78 / 67 / 77 / 88 % | 49 / 29 / 34 / 48 % | 0 / ≈2 / ≈98 % en todos | 0 / ≈1 / ≈99 % en todos |
| iguales | 0.5 | 2 | 0.57 | 80 % | 56 % | 4 / 19 / 77 | 1 / 10 / 90 |
| iguales | 0.5 | 10 | 0.50 | 90 % | 50 % | 5 / 22 / 72 | 1 / 15 / 84 |
| iguales | 1.0 | 2 | 0.48 | 76 % | 48 % | 42 / 33 / 26 | 12 / 27 / 61 |
| iguales | 1.0 | 3 | 0.32 | 66 % | 24 % | 43 / 37 / 20 | 16 / 46 / 38 |
| iguales | 1.0 | 5 | 0.40 | 79 % | 35 % | 46 / 38 / 17 | 12 / 44 / 44 |
| iguales | 1.0 | 10 | 0.48 | 89 % | 48 % | 42 / 38 / 20 | 5 / 38 / 57 |
| iguales | 1.5 | 2 | 0.54 | 80 % | 55 % | **90** / 9 / 2 | **18** / 26 / **55** |
| iguales | 1.5 | 3 | 0.28 | 63 % | 24 % | 91 / 8 / 2 | 34 / 40 / 26 |
| iguales | 1.5 | 5 | 0.37 | 77 % | 32 % | 92 / 7 / 1 | 21 / 47 / 32 |
| iguales | 1.5 | 10 | 0.50 | 89 % | 51 % | 93 / 7 / 0 | 11 / 38 / 51 |
| una | 0.5 | 2 / 3 / 5 / 10 | 0.21 / 0.14 / 0.18 / 0.33 | 51 / 39 / 47 / 70 % | 26 / 10 / 16 / 28 % | ≈1 / ≈14 / ≈85 | igual (±1) |
| una | 1.0 | 2 / 3 / 5 / 10 | 0.00 / 0.00 / 0.02 / 0.06 | 15 / 5 / 11 / 17 % | 5 / 0 / 2 / 3 % | 32 / 39 / 29 (K=2) … 22 / 46 / 32 (K=10) | igual (±1) |
| una | 1.5 | 2 / 3 / 5 / 10 | 0.00 en todos | 0-2 % | 0 % | 85 / 13 / 2 (K=2) … 72 / 25 / 3 (K=10) | igual |

En "una", la variante elegida es la que tiene la ventaja entre el 60 % (Sharpe 0.5, K=10) y el 100 % (Sharpe 1.5) de las veces.

**Lectura.**
- Con variantes casi iguales, el PBO ronda 0.5 por construcción, tenga o no ventaja la estrategia. El PBO mide si la elegida queda en la mitad de abajo fuera de muestra, y entre variantes igual de buenas eso es una moneda al aire.
- El valor más bajo con K = 3 es un efecto de los rangos discretos: con 3 variantes, la del medio da ω = 0.5 y λ = 0, que no cuenta como "por debajo".
- Cuando solo una variante tiene ventaja, el PBO hace lo que debe: queda cerca de 0 y casi no cambia ningún veredicto.

**Conclusión (en una frase):** el PBO no distingue entre "sobreajuste" y "variantes igual de buenas". Con variantes parecidas, la regla "PBO > 0.5 ⇒ no pasa" tumba por azar cerca de la mitad de las estrategias buenas (Sharpe real 1.5 con K = 2: "pasa" baja del 90 % al 18 % y "no pasa" sube del 2 % al 55 %). En cambio, casi no aporta nada cuando el riesgo real es elegir la mejor entre variantes sin ventaja. Qué hacer con el PBO lo decide Lestard.

### 2026-11-30 — F3-07 hecha: motor corregido, calendario, tests y recalculo (la H0002 sigue en "no pasa")
Lestard dijo "sí" y Claude dio el visto bueno con tres añadidos; están hechos los tres. Gasto de API: $0. Sin sudo. No se corrió ninguna estrategia sobre datos reales, no se selló nada, no se abrió el tramo reservado, y no se tocaron `veredicto.yaml`, `estrategias/m001_vwap_ema9.py` (sha256 sigue `1ed872b0…5256e0e`) ni el registro.

**Qué cambió** (commits `e8e6060`, `39b4cd4`, `244192f`)
- **A. Motor.**
  1. Ventanas de walk-forward en 5 min: 39 312 / 9 828 barras, es decir 504 / 126 sesiones.
  2. El walk-forward cobra impacto, también en el borde de bloque.
  3. `_sigma_y_valor` va por sesiones terminadas y arranca en `sigma_inicial_diaria: 0.01`. En la primera sesión no hay impacto.
  4. El costo de equilibrio se compara con el costo observado por unidad operada.
  5. Todas las variantes de un lote se evalúan con la misma N y la misma dispersión.
  6. El walk-forward y el PBO (`pbo_bloques: 10`) llegan al veredicto. Ahora quedan en el registro: sale de los pendientes.
  7. Liquidación final. En `m001_medidas.py`, una operación abierta al final ya no cuenta como cerrada.
  8. El bootstrap en intradía usa bloques de sesiones enteras.
  9. El IC del alfa sale del bootstrap y se quitó `alfa_t`. El `t` y el `p` del informe llevan `nota_t_p` ("aproximados").
  10. `acierto` pasó a ser `acierto_barras_invertidas`.
  - La evaluación de un lote quedó en `corrida.evaluar_lote`, que no registra nada. `ejecutar` la usa y el recalculo también.
- **B. Calendario.** `config/calendario.yaml`, de 2016 a 2027. Cada barra lleva `cierre_min` (960 o 780) en `Barras` y `BarrasCaja`, y llega a la caja dentro de `datos.npz`. Los helpers de `/usr/local/lib/hq-caja/` no se tocan.
  - Fuentes:
    - 2018-2027: los comunicados de ICE de cada año, más la página de horarios de la NYSE para 2026-2027.
    - **2016 y 2017 (2016-11-25, 2017-07-03 y 2017-11-24) no tienen comunicado oficial encontrado**: las URL de ICE análogas dan 404. Salen de los datos (sesiones de 42 barras) y de la lista de la H0002, y están marcadas como pendientes de confirmar.
  - Cierres completos no previstos, solo como comentario: 2018-12-05 (Bush) y 2025-01-09 (Carter), con su comunicado.
  - Comprobación "12:55 ⇔ en el calendario" sobre lo cargado (SPY 5 min, tramo de trabajo): 0 diferencias, 16 sesiones con `cierre_min` 780.
- **C. Tests de la M001.** (l) compara el prefijo entero. (d) exige una posición abierta antes de la última barra. (a) comprueba su precondición. Hay cuatro tests nuevos (reglas 2, 5 y 6, y precisión 4), y el test de módulos ahora usa `ast` y la biblioteca estándar.
- **Suite: 126 de 126** en homelab2 (antes 89 + 26 de la M001; hay 11 nuevos del motor y 4 de la M001). **`verificar`** (corrida 20261201T044724Z): 595 archivos, red aislada, 0 salidas distintas, OK.

**D. Recalculo con motor corregido** (informativo: no es una corrida ni un intento; las corridas 1 a 3 del registro no se tocaron). Script `scripts/recalculo_f307.py` sobre las decisiones guardadas de los trabajos `20261201032253-b24f4ae1` (H0002) y `20261130034707-e781407f` (H0001). Salida completa en `hipotesis/M001-recalculo-f307.json`. **Ninguna variante deja de ser "no pasa".**

| H0002 | A original | A recalculo | B original | B recalculo |
|---|---|---|---|---|
| Veredicto | no pasa | **no pasa** | no pasa | **no pasa** |
| Motivos | DSR, Sharpe ≤ 0, costos, P(mejor) | los mismos **+ PBO 0.56 > 0.5** | los mismos 4 | los mismos **+ PBO 0.56** |
| N con la que se evaluó | 1 | 2 | 2 | 2 |
| Sharpe neto (IC 95 %) | −1.36 (−1.99 a −0.69) | −1.38 (−1.97 a −0.80) | −1.33 (−1.99 a −0.66) | −1.35 (−1.94 a −0.79) |
| Sharpe que usa el veredicto | −1.36 (tramo completo) | −1.30 (walk-forward) | −1.33 (tramo completo) | −1.30 (walk-forward) |
| Anual compuesto (IC 95 %) | −5.36 % (−7.6 a −2.9) | −5.42 % (−7.4 a −3.3) | −5.10 % (−7.4 a −2.7) | −5.16 % (−7.2 a −3.1) |
| Total neto / bruto | −38.7 % / +15.8 % | −39.1 % / +15.8 % | −37.2 % / +16.1 % | −37.6 % / +16.1 % |
| Caída máxima | −39.2 % | −39.5 % | −38.1 % | −38.4 % |
| Costo de equilibrio frente al costo por unidad | 0.29 pb frente a 1.00 pb | 0.29 pb frente a **1.20 pb** | 0.30 pb frente a 1.00 pb | 0.30 pb frente a **1.20 pb** |
| Frente a SPY: diferencia de Sharpe (IC); P(mejor) | −2.24 (−3.02 a −1.46); 0.00 | −2.25 (−3.18 a −1.45); 0.00 | −2.21 (−3.01 a −1.41); 0.00 | −2.22 (−3.15 a −1.44); 0.00 |
| Alfa anual | −6.2 % (t −4.77) | −6.3 % (IC −8.3 a −4.2) | −5.9 % (t −4.65) | −6.0 % (IC −8.1 a −4.0) |
| Acierto del motor | 43 % (otra definición) | 48.3 % de las barras invertidas | 43 % | 48.3 % |

Walk-forward del lote: original −1.28 y −5.0 % al año (32 bloques de 3 meses, 154 629 barras); recalculo **−1.30 y −5.4 % al año** (14 bloques de 6 meses, 134 973 barras, empieza tras 2 años de elección). PBO: **0.56** (252 particiones). El bruto no cambia: los arreglos tocan costos y estadística, no las decisiones.

**H0001 (añadido 1 de Claude).** Las cifras de la Biblia **siguen iguales**: +14.86 % al año (+14.9 %), caída máxima −33.8 %, Sharpe 0.877. La liquidación final cuesta 1.3 pb y el total neto pasa de +242.89 % a +242.84 %. **Para Claude:** la corrida 1 se hizo antes del veredicto y no tiene uno. Con el motor de hoy, evaluar la referencia contra sí misma da "no pasa" por P(mejor) = 0, lo que no tiene sentido. No cambié nada; ¿conviene que `comprar-y-mantener` no pase por el veredicto?

**Qué criterios del veredicto son ahora más exigentes o distintos** (añadido 3). Los umbrales de `veredicto.yaml` no cambiaron; ahora se aplican como estaba escrito:
1. **Costo completo.** "Aguantar 3 veces el costo" se mide contra lo que la estrategia pagó de verdad por cada unidad operada: spread, impacto, cargos de venta y el cierre final. En la H0002 eso es 1.20 pb, no 1.00.
2. **Walk-forward.** Si una hipótesis trae varias variantes, el Sharpe que cuenta es el de elegir la variante con el pasado y operarla en el tramo siguiente, no el de la mejor variante mirada con todo el tramo.
3. **PBO.** Con varias variantes se mide si la elegida suele salir peor fuera de muestra. Si pasa de 0.5 es "no pasa"; para "pasa" tiene que ser 0.2 o menos.
4. **N del lote.** Cada variante cuenta todos los intentos del lote. Antes, la primera variante se evaluaba como si fuera el único intento, lo que era más indulgente.
5. **También**: el walk-forward cobra impacto, y en intradía los intervalos salen de bloques de sesiones enteras, que respetan cómo se parecen las barras de un mismo día.

**¿Hay que repetir la calibración de la F3-06? No hace falta por ahora.** `motor/calibracion.py` no usa nada de lo que cambió: simula retornos diarios sin costos, usa su propio bootstrap diario (que es igual al de antes) y ya calculaba la N y la dispersión con todos los intentos a la vez. Repetirla daría los mismos números. Lo que sí cambia es que el veredicto real ahora suma el PBO y el Sharpe de walk-forward cuando hay varias variantes, y la calibración no los modela. Así que su tasa de "pasa falso" queda como un techo (el veredicto real es igual o más estricto) y su tasa de "pasa real" puede ser algo optimista. Vale la pena repetirla, con PBO y walk-forward dentro, cuando se quiera medir la potencia con lotes de varias variantes, o si se van a evaluar hipótesis intradía con frecuencia (eso nunca se calibró).

### 2026-11-30 — F3-07: plan de arreglos del motor (PIDO el "sí" de Lestard; no toqué código)
Leí la F3-07 de `PARA_CODE.md` y el código que nombra. Hice commit de `hipotesis/M001-critica-agy.md` y `hipotesis/M001-critica-codex.md` sin editarlas, y de la nota de corrección de Claude en `hipotesis/M001-fuente.md`. **No toqué `motor/`, `config/` ni tests.** Gasto de API: $0. **No hace falta sudo** (ver B). La H0002, su registro y `estrategias/m001_vwap_ema9.py` no se tocan.

**A. Motor** (cada punto con su test en datos simulados)
1. `config/motor.yaml`: 5Min → `eleccion: 39312`, `operacion: 9828`. Test: para cada marco, ventana ÷ barras por sesión (1 o 78) = 504 y 126.
2. `corrida.ejecutar` le pasa `sigma` y `valor_dia` a `backtest.walk_forward` (llegan a `correr` por `**kw`), y el costo del borde de bloque usa `sigma[b]` y `valor_dia[b]` de esa barra. Test: con una sola variante, el walk-forward da lo mismo que `correr` en las barras fuera de muestra, también con impacto.
3. `_sigma_y_valor` reescrita **por sesiones**, igual para diario e intradía (en diario cada barra es una sesión):
   - Volatilidad: EWMA 0.94 por día sobre retornos de cierre a cierre de sesiones ya terminadas. Arranca con una constante nueva de `motor.yaml` (*propuesta*: `costos.sigma_inicial_diaria: 0.01`, 1 % diario). Cada barra de la sesión d usa solo cierres hasta la sesión d−1. Se quita el escalado `√78` barra a barra.
   - Valor negociado por día: suma de precio × volumen de cada sesión; cada barra usa la media de las 20 sesiones completas anteriores (o de las que haya, si son menos). *Propuesta* para las barras de la primera sesión, que no tienen pasado: sin impacto (`valor_dia = inf`), con una nota en el informe. Con $10 000 de capital el impacto en SPY es de centésimas de pb, así que esto no mueve nada.
   - Efecto en diario: hoy la barra 0 usa su propio volumen (un dato del futuro pequeño); con esto desaparece.
   - Tests: de truncamiento para los dos arrays (`_sigma_y_valor(barras.hasta(t))` = prefijo del completo); valores a mano en una serie de 3 sesiones.
4. Veredicto: `costo_unidad` = costos totales ÷ rotación total de esa corrida (spread, impacto, comisión y cargos de venta). Test con costos conocidos.
5. Lote: primero se calculan los informes de todas las variantes; después, el veredicto de cada una con N = intentos cerrados antes + K del lote, y la dispersión de Sharpe con las K incluidas; al final se cierran los registros. Test: invertir el orden de las variantes da los mismos veredictos y el mismo DSR.
6. Walk-forward y PBO antes del veredicto, cuando hay más de una variante. **El PBO ya está programado** (`metricas.pbo`, CSCV de la ficha 58: 10 bloques → 252 particiones), pero `corrida.ejecutar` no lo llamaba. Lo conecto sobre la matriz (barras × variantes) de retornos netos, con `estadistica.pbo_bloques: 10` en `motor.yaml`. El mismo walk-forward y el mismo PBO van al veredicto de cada variante del lote. Así el walk-forward también queda en el registro (resuelve el pendiente de la fase 4 que lo decía).
7. `backtest.correr`: si la última posición mantenida no es 0, se cobra el costo de cerrarla en la última barra (con su `sigma` y `valor_dia`), con nota. `scripts/m001_medidas.py`: una operación que sigue abierta al final no cuenta como cerrada; sale aparte como "abierta al final".
8. Bootstrap de bloques: parámetro nuevo `grupos` (la sesión de cada periodo). En intradía el bloque son `round(sesiones^(1/3))` sesiones enteras consecutivas; en diario queda como está. Se aplica a `resumen`, `kelly`, `caida_y_exposicion` y `frente_a_referencia` (este sigue pareado: las mismas sesiones en las dos series).
9. Alfa: su IC 95 % sale del mismo bootstrap pareado (beta y alfa por remuestra). **Quito `alfa_t`.** El `t` y el `p` del informe (sobre el retorno medio) tienen el mismo problema: *propuesta*, marcarlos como "aproximado, sin corregir autocorrelación" sin quitarlos.
10. **Elijo:** cambiar `acierto` por `acierto_barras_invertidas` = proporción de barras con posición ≠ 0 cuyo retorno neto es positivo (usa `posicion`). Sin IC: es descriptivo.

**B. Calendario de sesiones**
- `config/calendario.yaml`: cierres anticipados programados de la NYSE de 2016 a 2027 (13:00), cada año con su fuente (URL y fecha de consulta, de la página de la NYSE o de sus avisos). Lo armo con fuentes, no de memoria, y lo marco para que lo revise Claude.
- `Barras` y `BarrasCaja` llevan un campo nuevo `cierre_min` (int16, minutos desde medianoche de Nueva York del cierre programado de la sesión de cada barra: 960 o 780). `datos.cargar` lo llena desde el calendario; si una sesión cae fuera de 2016-2027, error. `hasta(n)` lo recorta y `a_npz` lo manda a la caja.
- Comprobación al cargar: toda sesión cuya última barra empiece a las 12:55 debe estar en el calendario y al revés (avisa con la lista si no).
- **Sin sudo:** la caja importa `motor/caja.py` desde `/home/hq/HQ/motor` (montado en solo lectura), y los helpers de `/usr/local/lib/hq-caja/` solo revisan nombres y tamaños de archivo, no las claves del `datos.npz`. Un array más no los toca. `BarrasCaja` acepta que falte (para trabajos viejos).

**C. Tests de la M001** (el sha256 de la estrategia se comprueba igual antes y después): (l) prefijo entero; (d) posición abierta antes de la última barra en al menos un caso; (a) su precondición; los cuatro nuevos (reglas 2, 5 y 6, y precisión 4); `test_solo_numpy…` reescrito con `ast` para ver todos los módulos de `import a, b` y permitir la biblioteca estándar (`sys.stdlib_module_names`).

**D. Recalculo informativo** con `scripts/m001_recalculo.py` en homelab2, sobre el `decisiones.npz` del trabajo `20261201032253-b24f4ae1`: informe de A y B, walk-forward, PBO y veredicto con N = 2. No registra nada. Si alguna variante dejara de ser "no pasa", paro y aviso antes de escribir nada más.

**E.** Nota de corrección añadida a la entrada de la M001 (sin reescribir la original) con los seis puntos de la F3-07.

**F.** Suite completa y `verificar`; en la bitácora, qué cambió, tabla original frente al recalculo, y si hay que repetir la calibración de la F3-06 y por qué.

**Orden:** A1, A2, A3, A7 (costos) → A4, A5, A6 (veredicto) → A8, A9, A10 (estadística) → B → C → suite → D → E → F. Un commit por bloque.

**Pido a Lestard:** "sí" al plan. Las tres *propuestas* (σ inicial 1 % diario, sin impacto en la primera sesión, `t`/`p` marcados en vez de quitados) se pueden cambiar.

### 2026-11-30 — M001-01 pasos 5 a 8: H0002 sellada, una corrida, veredicto "no pasa" (PIDO la crítica a Lestard)
**Resumen para Lestard (una pantalla).**
- **Veredicto: "no pasa", en las dos variantes.** La estrategia del video, en la versión que HQ puede operar (SPY, velas de 5 minutos, solo compras), perdió dinero de 2016 a 2024: cerca de **−5 % al año** después de costos (−39 % en total en A y −37 % en B). En el mismo tiempo, tener SPY dio +14.9 % al año.
- **Sin costos tampoco sirve.** Antes de costos ganó apenas +16 % en casi 9 años (Sharpe 0.44), y opera unas 300 veces al año. Cada operación gana en promedio 0.57 puntos básicos (pb) y paga 2.4 pb de costos. Con el costo real de SPY, que es más bajo que el que usa el motor, seguiría sin ganarle a tener el fondo: la probabilidad de ser mejor fue 0.
- **Esperar a las 10:00 (variante B) no cambió casi nada:** −5.1 % al año contra −5.4 % de la A.
- **La elección por bloques (walk-forward) da lo mismo:** −5.0 % al año, con Sharpe −1.28.
- **Comparada con la fuente:** el video decía 56 % de acierto y factor de beneficio de 2.17 en MES. Aquí, en SPY, fueron 31 % y 0.77. Eso **no desmiente** las cifras del video (otro instrumento, cortos y 3 minutos); dice que esta versión no sirve.
- Era lo que Claude anotó antes de mirar. Se archiva y no se retoca: probar otra versión sería otra hipótesis y otros intentos.

**Paso 5, sello.** `H0002`, familia `M001-vwap-ema9`, autor `claude.ai (fuente traída por Lestard)`. El texto es `hipotesis/M001-hipotesis.md` en el commit `f8b512a` (se comprobó que era igual al archivo y que no había cambios sin commit). sha256 del texto: `6ce1c2d7d57869a8aa2c70648089d305985129d0b89eecbd1bc61f26dd21b024`; sha256 del registro (familia + texto): `18fc0aca07e859327e6d2332e573eaa4951545dd5bc98133d04728c76bd397d1`. Código: `estrategias/m001_vwap_ema9.py`, con el sha256 `1ed872b0…5256e0e`, **igual al que revisó Claude** (comprobado antes de sellar, en la Mac y en homelab2).

**Paso 6, una sola corrida.** `corrida.ejecutar("H0002", estrategias/m001_vwap_ema9.py, cargar("SPY", "5Min"), [{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}], tramo="trabajo")`, en el sandbox `hq-caja` (trabajo `20261201032253-b24f4ae1`, python 3.14.4, numpy 2.5.5). Datos: 174 286 barras, de 2016-01-04 09:30 a 2024-11-27 15:55, ajustadas. Corridas 2 (A) y 3 (B), las dos en estado `ok`, sin errores ni relanzamientos. La caja tardó unos 18 s; con métricas y bootstrap, 49 s y 88 s. `/estado` mostrará **intentos SPY/5Min: 2 / 397** (el presupuesto sale de 8.897 años; el de SPY/1Day es 396).

**Paso 7, informe.**
| | A (`barras_sin_entrar`=0) | B (=6) |
|---|---|---|
| **Veredicto** | **no pasa** | **no pasa** |
| Motivos | DSR 0.000 < 0.5; Sharpe neto ≤ 0; pierde con los costos estimados; P(mejor que comprar y mantener) 0.00 < 0.4 | los mismos cuatro |
| Prueba de truncamiento | pasa (26 cortes, 0 fallos) | pasa (26 cortes, 0 fallos) |
| Sharpe neto (IC 95 %) | −1.36 (−1.99 a −0.69) | −1.33 (−1.99 a −0.66) |
| Anual compuesto neto (IC 95 %) | −5.36 % (−7.6 % a −2.9 %) | −5.10 % (−7.4 % a −2.7 %) |
| Total neto / bruto, 8.9 años | −38.7 % / +15.8 % | −37.2 % / +16.1 % |
| Sharpe bruto | 0.44 | 0.45 |
| Caída máxima | −39.2 % | −38.1 % |
| Volatilidad anual | 4.0 % | 3.9 % |
| Frente a comprar y mantener SPY (Sharpe 0.88) | diferencia −2.24 (−3.02 a −1.46); P(mejor) 0.00; alfa −6.2 %/año (t −4.77); beta 0.05 | −2.21 (−3.01 a −1.41); 0.00; −5.9 %/año (t −4.65); 0.05 |
| Costo de equilibrio por unidad operada | 0.29 pb (estimado: 1 pb; se pide ≥ 3 pb) | 0.30 pb |
| Rotación | 601 unidades al año | 580 |

**Walk-forward** (2 variantes; elige en 2 años, opera en los 6 meses siguientes; 32 bloques y 154 629 barras fuera de muestra): Sharpe **−1.28**, **−5.0 %** al año.

**Medidas descriptivas** (solo describen, no cambian el veredicto). Las calculé fuera del sandbox con `scripts/m001_medidas.py`, a partir de las decisiones que devolvió la caja (`decisiones.npz` del trabajo) y con los mismos costos de `config/motor.yaml`. No es otra corrida y no registra nada. Una operación va de la barra de entrada a la de salida, con el costo de entrada y el de salida incluidos. "Acierto" aquí es por operación neta; el `acierto` del informe del motor es otra cosa, el porcentaje de barras con retorno positivo (43 %).
| Medida | A | B | Fuente (MES, 3 min, largos y cortos; solo referencia) |
|---|---|---|---|
| Operaciones | 2 674 | 2 578 | 174 en 2 años |
| Entradas por año | 301 | 290 | 87 |
| Días con más de 3 entradas | 2.3 % (máximo 6 en un día) | 1.8 % (máximo 6) | — |
| Duración media | 7.5 barras (~38 min) | 7.6 barras | — |
| Tiempo invertido | 11.5 % | 11.3 % | — |
| Acierto por operación (neto) | 31.2 % | 31.2 % | 55.8 % |
| Factor de beneficio (neto) | 0.77 | 0.77 | 2.17 |
| Ganancia / pérdida media por operación | +0.19 % / −0.11 % | +0.19 % / −0.11 % | +$382 / −$221 |
| Retorno medio por operación, neto / bruto | −1.81 pb / +0.57 pb | −1.78 pb / +0.60 pb | — |
| Costo total, suma de lo pagado | 63.7 % del capital | 61.4 % | — |
| Retorno, Sharpe y caída máxima | −5.4 %/año; −1.36; −39.2 % | −5.1 %/año; −1.33; −38.1 % | +200 % en 2 años; 1.80; −22.2 % |

**Posición abierta de un día para otro: 0 veces, en las dos variantes.** El 2019-08-12 (el hueco de los datos) no había posición a las 15:30, así que la regla 4 por reloj nunca dejó nada abierto.

**Lectura** (no cambia nada): el cruce casi no tiene ventaja ni antes de costos (0.6 pb por operación). El motor usa 1 pb de medio spread; el real de SPY es de 0.1 a 0.3 pb, según la nota de `motor.yaml`. Aun con el costo real, el criterio de "aguanta 3 veces el costo" pediría un equilibrio de al menos 0.3 a 0.9 pb, y aquí es de 0.29 a 0.30. Además, sin costos el Sharpe (0.44) queda muy por debajo del de tener SPY (0.88), así que el criterio de comparación con el fondo tampoco cambiaría.

**Un error mío, corregido antes de anotar nada:** en la primera pasada de `m001_medidas.py` la ventana de cada operación no incluía la barra del costo de salida. Salían acierto 34.9 % y factor 0.93. Lo corregí (la ventana llega hasta k_salida+1). Ahora el costo por operación (2.38 pb) cuadra con el costo total (63.7 % entre 2 674 operaciones). El veredicto no depende de esto: sale del motor.

**Paso 8, crítica (para Codex o `agy`, en solo lectura; la pide Lestard).** Qué tiene que leer:
1. `hipotesis/M001-fuente.md` y `hipotesis/M001-hipotesis.md` (lo sellado).
2. `estrategias/m001_vwap_ema9.py` (el código que corrió) y `tests/test_m001.py`.
3. `scripts/m001_medidas.py` (las medidas descriptivas).
4. Esta entrada de la bitácora (el informe).
5. Como contexto del motor: `motor/backtest.py`, `motor/corrida.py`, `motor/veredicto.py` y `config/motor.yaml`.

Pregunta, tal cual: **"Busca errores en el código, en la prueba o en la lectura del resultado."**

Texto sugerido para pegarle: "Estás en solo lectura en el repo HQ. Lee los archivos 1 a 5 de la lista del paso 8 de la entrada M001 de `bitacora/BITACORA.md`. Busca errores en el código, en la prueba o en la lectura del resultado: reglas de la hipótesis mal programadas, algo que mire el futuro, tests que no prueben lo que dicen, medidas mal calculadas o conclusiones que los números no sostengan. Para cada hallazgo, da archivo, línea y por qué. No propongas variantes nuevas de la estrategia."

Lo que encuentren se anota aquí y **no cambia el veredicto**.

**Nota de corrección (F3-07, 2026-11-30; la entrada de arriba queda como estaba).**
- **Críticas recibidas.** `agy` dejó 14 hallazgos (`hipotesis/M001-critica-agy.md`): 6 son defectos reales del motor. Codex encontró lo mismo en lo importante (`hipotesis/M001-critica-codex.md`). Ninguno cambia el veredicto. Los arreglos son la F3-07, y el recalculo con el motor corregido está en la entrada de la F3-07.
- **"La probabilidad de ser mejor fue 0" vale solo con los costos configurados.** Con medio spread de 0.1 pb salen 26 y 35 de 2 000 remuestras (A y B). Sin costos, 273 y 290 de 2 000 (14 %). Todos quedan por debajo del 40 %.
- **El "costo real de SPY" (0.1 a 0.3 pb) es una estimación** escrita en `motor.yaml`, no una medición.
- **El 43 % no es "barras con retorno positivo".** Era el porcentaje de barras positivas entre las barras con retorno distinto de 0. Sobre todas las barras es 5.6 % (A) y 5.5 % (B). El motor ya no da ese número: ahora da `acierto_barras_invertidas` (48.3 % en A y B con el motor corregido).
- **"63.7 % del capital" es la suma de las tasas de costo por barra**, no dólares sobre el capital inicial.
- **La prueba no cumple las reglas de operación 8 y 9** (sin stop en el bróker; hasta 6 entradas en un día). El resultado es de la hipótesis sellada, no de "una versión operable".
- De la ficha de fuente: Claude corrigió en `hipotesis/M001-fuente.md` (nota del 2026-11-30) que lo de "varios contratos" y "filtros omitidos" son sospechas, no hechos, y que salir bajo la EMA también puede cerrar con ganancia.

### 2026-11-30 — M001-01 pasos 3 y 4: código y tests (PARADA para que Claude lea el código)
- Commit y push de la hipótesis con la lista de 16 medias jornadas y el hueco del 2019-08-12, sin editarla.
- **Dónde vive el código:** `estrategias/m001_vwap_ema9.py`, una carpeta nueva en la raíz. `motor/estrategias/` es solo para las estrategias propias del motor (referencia y pruebas), y su `__init__` ya dice que las de hipótesis no van ahí. Sigue el contrato de `motor/estrategias/plantilla.py`. El sandbox recibe el código por la cola, así que la carpeta no cambia nada de la ejecución.
- **Qué hace** (solo numpy; un test lo vigila):
  - `indicadores(barras)` calcula la EMA 9 continua y el VWAP por sesión, con el precio típico (h+l+c)/3. Donde el volumen acumulado es 0, el VWAP queda sin definir (NaN).
  - `posiciones` recorre las barras una vez:
    1. Calcula el cruce: k−1 tiene que ser de la misma fecha y el VWAP tiene que estar definido en k y en k−1.
    2. Con posición 1, aplica la salida por EMA si k > k_entrada. Si sale, un cruce en la misma barra se pierde.
    3. Con posición 0, entra si hay cruce, k no es la última barra y su índice de reloj ((minutos − 9:30) / 5) es ≥ `barras_sin_entrar`.
    4. Al final, la regla 4: en la barra de inicio 15:55, o 12:55 si la fecha está en `MEDIAS_JORNADAS`, la posición es 0. Se reconoce por el reloj, nunca porque no haya barra siguiente.
  - La lista de 16 fechas es una constante, y un test comprueba que coincide con la tabla de la hipótesis.
- **Tests: 22 nuevos** en `tests/test_m001.py`, con barras hechas a mano o simuladas (no se registró ninguna corrida). Cada escenario comprueba primero que sus barras producen la condición que quiere probar (cruce, cierre bajo la EMA, etc.) y después mira la decisión:
  - (a) sin cruce no hay entrada.
  - (b) entra en la barra del cruce y no antes.
  - (c) en la barra de entrada no se evalúa la salida, aunque el cierre esté bajo la EMA; desde k+1 sí, y la posición sigue mientras el cierre no baje.
  - (d) la última barra es 0 en 5 mercados simulados que incluyen una media jornada.
  - (e) la barra 0 no da cruce aunque, comparada con el día anterior, lo parezca.
  - (f) con 6, un cruce en la barra 3 se pierde, y en los simulados nunca se entra antes de las 10:00.
  - (g) el VWAP se reinicia cada sesión y la EMA no; se compara con un cálculo independiente.
  - (h) volumen acumulado 0, en una barra o en toda la sesión, no da señal.
  - (i) pasa la prueba de truncamiento del motor con las dos variantes.
  - (j) en una media jornada la barra de las 12:55 es 0, y en una sesión normal no.
  - (k) y (o) una sesión cortada a las 15:30 deja la posición abierta; al día siguiente la cierra la regla 4 si sigue subiendo, o la regla 3 en la primera barra si abre más abajo.
  - (l) truncamiento exhaustivo: la decisión k con solo las barras 0..k es igual a la de la serie completa, en cada k de 6 sesiones y con las dos variantes.
  - (m) salida y cruce en la misma barra dan 0.
  - (n) si faltan las barras de 9:35-9:45, la de las 10:00 (4.ª con datos, 6 por reloj) puede entrar con 6, y la de las 9:55 no.
  - Además: las 16 fechas coinciden con la hipótesis, y la estrategia no importa nada fuera de numpy.
- **Suite completa en homelab2: 111 de 111.**
- **Tiempo** (homelab2, datos simulados del tamaño real: 174 300 barras, 2 242 sesiones con 16 medias jornadas): una llamada tarda 0.56 s. El trabajo completo del sandbox (2 variantes × (1 + 26 cortes) = 54 llamadas) tarda **18.1 s**, frente al límite de 1 800 s. La memoria es de unos 75 MB de decisiones, frente al tope de 1 GB.
- **Fallo durante el trabajo (corregido):** la primera vez fallaron 4 tests. 3 fueron por un error mío en el armado de las barras de prueba (pasé las columnas en mal orden a `BarrasCaja`). El otro fue porque homelab2 aún no tenía el commit de la hipótesis. La estrategia no cambió.
- **Pido a Claude:** leer el código y los tests antes de sellar. Después van el paso 5 (sellar), el 6 (una sola corrida, 2 intentos) y el 7 (informe).

### 2026-11-30 — M001-01 paso 2: datos de SPY 5 min (PARADA para Claude)
**Antes:** Lestard dio el "sí" a la M001 (paso 2 del camino: 2 intentos en SPY/5 min). Commit y push de BIBLIA 1.1, de las precisiones de la hipótesis y de PARA_CODE sin editarlos (99be2a5). Comentario de `config/veredicto.yaml` corregido a 0.90, sin tocar umbrales (19ba73f). Las sondas automáticas del sandbox quedan en "Pendientes para la fase 4".

**Inspección** (con `motor.datos.cargar("SPY", "5Min")`, tramo de trabajo; ninguna estrategia sobre datos reales; ninguna corrida registrada):
| Qué | Resultado |
|---|---|
| Intentos usados en `lab_velas@6681fa18:SPY/5Min` | **0** (el único conjunto con corridas es SPY/1Day, con H0001) |
| Barras | 174 286, de 2016-01-04 09:30 a 2024-11-27 15:55 |
| Sesiones | **2 242**: 2 220 de 78 barras, 16 de 42, 1 de 73, 1 de 77 y 4 de 76 |
| Sesiones con menos de 78 barras | 22 (16 medias jornadas y 6 con huecos) |
| Barras con volumen 0 | **0** |
| Barras fuera de 9:30-15:55 | **0** (precisión 6: se puede seguir) |
| Sesiones que empiezan después de las 9:30 | **0** |
| ¿`fecha` separa bien las sesiones? | **Sí**: barras en orden estricto, 2 242 fechas para 2 242 bloques y ninguna fecha repetida en bloques distintos |

**Sesiones de 42 barras (terminan a las 12:55).** Las 16 caen en una de las tres fechas típicas de cierre anticipado, y **todas** las fechas típicas con sesión en el tramo terminan a las 12:55:
- Viernes tras Acción de Gracias (8): 2016-11-25, 2017-11-24, 2018-11-23, 2019-11-29, 2020-11-27, 2021-11-26, 2022-11-25, 2023-11-24.
- 3 de julio (5): 2017-07-03, 2018-07-03, 2019-07-03, 2023-07-03, 2024-07-03.
- 24 de diciembre (3): 2018-12-24, 2019-12-24, 2020-12-24.

**Sesión que termina antes de las 15:55 sin ser media jornada:** solo **2019-08-12**: 73 barras, última a las 15:30. Faltan 15:35-15:55. Era un lunes normal, así que parece un hueco de los datos. Según la hipótesis, ese día la regla 4 no se activa y una posición abierta pasaría a la sesión siguiente.

**Sesiones con huecos dentro del día** (todas terminan a las 15:55):
- 2016-02-02: falta 11:20.
- 2020-03-09: faltan 09:35 y 09:40. 2020-03-12: faltan 09:40 y 09:45. 2020-03-16: faltan 09:35 y 09:40. 2020-03-18: faltan 13:00 y 13:05. Coinciden con las cuatro paradas de todo el mercado (circuit breakers) de marzo de 2020.
- Ninguna empieza tarde: en las cuatro de 2020 existe la barra de las 9:30 y faltan barras de reloj 1-3, así que la precisión 3 (índice por reloj) se nota de verdad en esas sesiones con la variante B.

**Pido a Claude:** completar "Medias jornadas programadas" en la hipótesis (compruébalas contra el calendario de la NYSE) y decir si el 2019-08-12 queda como está (hueco no corregido, como dice la hipótesis). Hasta entonces no sello ni escribo código.

### 2026-11-30 — PARA_CODE: BIBLIA, fichas 09-62, consolas (fase 1 cerrada) y M001-01 paso 1 (PIDO VISTO BUENO)
**BIBLIA.** Commit y push de `BIBLIA.md` (1c13604). `CLAUDE.md` empieza ahora con: "Antes de trabajar, lee `BIBLIA.md`. Es el documento que manda." No la edité.

**Fichas 09, 10, 21, 23, 36, 43 y 62** (7c38318, sin editarlas). `indexar`: 20 fichas, 140 secciones, sin rechazos. `estado`: 20 de 62 con ficha, lote A completo, **0 avisos** de referencias.

**Consolas (punto 5 de la F1-07).** Coinciden las tres: Anthropic $0.018368 frente a $0.02, OpenAI $0.018175 frente a $0.02 (las dos, al redondeo de la consola) y Gemini $0.012834 frente a $0.01283 (exacto). Las consolas fechan en UTC. El proyecto de Gemini lleva $0.18 del mes porque lo comparte otra llave; el tope de HQ ($12) cuenta solo lo de HQ. **Fase 1 cerrada del todo.**

**M001-01, paso 1.** Commit y push de `hipotesis/` (b6ec361; incluye la corrección de la "última barra" por reloj). Con la carpeta nueva, en homelab2: `indexar` y `estado` sin quejas; `verificar` (corrida 20261201T005149Z): 595 archivos de 62 módulos, red aislada, 0 salidas distintas, OK. Tests: **89 de 89** (la entrada del veredicto activo decía 90; fue un error de conteo mío, no cambió ningún test desde entonces).

**Preguntas para Claude sobre `M001-hipotesis.md`** (no las interpreto por mi cuenta; entre paréntesis, lo que haría si me lo confirmas):
1. **Regla 3, "desde la barra siguiente a la de entrada".** ¿La "barra de entrada" es k (donde se decide el 1) o k+1 (la primera en que se tiene la posición)? Cambia si la salida puede darse al cierre de k+1. (Propuesta: es k; la salida se puede dar al cierre de k+1.)
2. **Salida y cruce nuevo en la misma barra.** Con posición 1, si en k se cumple `c[k] < EMA[k]` y además hay un cruce alcista nuevo, ¿la decisión es 0 o 1? (Propuesta: 0; la salida manda y ese cruce se pierde, igual que en la regla 5.)
3. **`barras_sin_entrar` y "barra 0": ¿por posición en los datos o por reloj?** Si a una sesión le faltan barras al principio, las dos lecturas difieren. (Propuesta: por reloj, como la última barra: la barra i es la de inicio 9:30 + 5·i min; con 6, no hay entradas con inicio antes de las 10:00. La "barra 0 nunca da cruce" sería la primera barra con datos de ese día.)
4. **Cruce con VWAP sin definir en k−1.** Si en k−1 el volumen acumulado es 0 (VWAP sin definir) y en k ya no, ¿hay cruce? (Propuesta: no; el cruce pide VWAP definido en k y en k−1.)

**Comparación de la BIBLIA con lo construido** (solo reporte; no cambié nada):
- Coinciden: los umbrales del veredicto (juego C) con `config/veredicto.yaml`; el corte del reservado (2024-11-28) con `config/datos.yaml`; los 7 ETF; la referencia (H0001: +14.86 % al año y −33.79 % de caída); los topes de API ($25, $15, $12 y $8 de reserva; aviso al 80 % y bloqueo al 100 %).
- **Diferencia 1, §7 "Si una prueba de seguridad falla, el servicio queda detenido".** No está construido así: las 12 sondas del sandbox y `systemd-analyze` se corrieron a mano al instalar. Ni `hq.service` ni `hq-caja.service` corren pruebas de seguridad al arrancar. Lo que sí se detiene solo es el sandbox con el freno (más de 120 arranques en 60 s). O se corrige el texto o se pide construirlo.
- **Diferencia 2, §6 presupuesto.** La Biblia dice "unos 395"; `/estado` muestra 396 (los dos salen de la misma cuenta). Sin consecuencia.
- **Diferencia 3, §6 datos.** Solo SPY, QQQ e IWM tienen barras de 5 min; los otros 4 ETF, solo diarias. Conviene decirlo.
- **Mío, para corregir:** el texto `estados` de `config/veredicto.yaml` todavía dice "DSR entre 0.5 y 0.95"; con el juego C es 0.90. Es solo un comentario; el umbral que se aplica es 0.90. Lo cambio cuando Lestard diga.

**Qué pido a Lestard:** el "sí" a la M001-01 (paso 2 del camino: aprueba gastar 2 intentos en SPY/5 min). Con el "sí" hago solo el paso 2 (inspección de datos, sin estrategia) y paro en la parada nueva hasta que Claude complete la lista de medias jornadas y responda las 4 preguntas.

### 2026-11-29 — Veredicto activo con el juego C (decisión de Lestard); fase 3 cerrada
- **Lestard eligió el juego C y activar el veredicto.** `config/veredicto.yaml`: `activo: true`, `dsr_minimo: 0.90`, `p_mejor_que_referencia_minimo: 0.75` y, en "no pasa", P(mejor que comprar y mantener) < 0.4. El resto de los criterios sigue igual: Sharpe neto ≥ 0.5, IC bajo > 0, costo de equilibrio ≥ 3×, años ≥ Y_min con meta 1.0, PBO ≤ 0.2 (no pasa > 0.5), DSR < 0.5 no pasa y regla del reservado. Un test fija estos valores.
- **El veredicto ya se aplica:** cada corrida calcula su veredicto con la N del registro y la dispersión de Sharpe de las corridas de su conjunto, y lo guarda en su resultado (`resultado.veredicto`). Test nuevo; van 90 de 90.
- **H0001** (comprar y mantener SPY) con el juego C: **"no pasa"** (P(mejor que comprar y mantener) = 0 < 0.4), como se espera de la referencia.
- **Calibración del juego C** (de la tabla): falsos "pasa" ≤ 0.2 %; Sharpe real 1.0 pasa el 19-37 % y 1.5, el 74-87 % (con N ≤ 100); con N ≈ 400 o más, nada pasa por el criterio de años.
- **Fase 3 cerrada** (tabla de cierre en la entrada de la F3-06). No empiezo la fase 4 hasta recibir la F4-01.

### 2026-11-29 — F3-06: calibración del veredicto, tres estados, presupuesto de intentos y cierre de la fase 3
**Resumen para Lestard (una pantalla).** Simulé 400 búsquedas por celda (solo datos simulados, ningún intento real). Cada búsqueda dura 8.9 años de diarias, con colas gruesas y rachas de volatilidad (GARCH con t de 5). El mercado de referencia se parece a SPY 2016-2024 (Sharpe 0.88, volatilidad 16 %), y las estrategias tienen una correlación de 0.5 con él. Cada celda es una búsqueda de N intentos con a lo sumo una ventaja real; se elige la mejor y se le pasa el veredicto con esa N.
- **Falsos "pasa":** prácticamente **0 %** con A y C; hasta 2.2 % en B con N=1. Nada que no tenga ventaja sobrevive además al tramo reservado.
- **Lo más importante: con A (la propuesta) casi nada real pasa.** Una ventaja real de Sharpe 0.5 no pasa nunca. Una de **1.0 pasa el 8-18 %** de las veces y una de 1.5, el 55-68 %. Lo que más frena es exigir P(mejor que SPY) ≥ 0.90: en un mercado como 2016-2024, ganarle a tener SPY con 90 % de confianza pide un Sharpe bastante mayor que 0.88.
- **B** (sin comparar con SPY): Sharpe 1.0 pasa el 84 % con N=1, pero solo el 17-24 % con N de 10 a 100. Sharpe 0.5 pasa el 32 % con N=1. Deja pasar algún falso (2.2 % con N=1).
- **C** (DSR ≥ 0.90 y P(mejor) ≥ 0.75): falsos ≤ 0.2 %; Sharpe 1.0 pasa el 19-37 % y Sharpe 1.5, el 74-87 %.
- **Con N=500, nada pasa en ningún juego:** el criterio de años (Y_min) ya no cabe en 8.9 años. El presupuesto real es de **unos 395 intentos** por conjunto con un Sharpe meta de 1.0 (45 con meta 0.75; casi sin límite con 1.5).
- **La regla del tramo reservado** (Sharpe > 0 y sin derrumbe frente al de trabajo) confirma el 73-97 % de las ventajas reales que pasaron (lo más bajo, con Sharpe 0.5) y no confirmó ningún falso, salvo 0.8 % en B con N=1.
- **Mi lectura (decide Lestard):** C da casi la misma protección que A contra falsos y deja pasar el doble de ventajas reales. Con cualquiera de los tres, la búsqueda tiene que ser corta (decenas de intentos, no cientos) y apuntar a Sharpe ≥ 1.

**Tabla de calibración** (400 simulaciones por celda; el ± es el error al 95 %; "elegida = la real" es cuántas veces la mejor del tramo de trabajo fue la que tenía ventaja):
#### A propuesta (P(mejor que SPY) >= 0.90)
| Sharpe real | N | elegida = la real | pasa (real) | pasa (falso) | más datos | no pasa | confirma el reservado (real / falso) |
|---|---|---|---|---|---|---|---|
| 0.0 | 1 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 0% | 100% | 0.0% / 0.0% |
| 0.0 | 10 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 2% | 98% | 0.0% / 0.0% |
| 0.0 | 100 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 6% | 94% | 0.0% / 0.0% |
| 0.0 | 500 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 15% | 85% | 0.0% / 0.0% |
| 0.5 | 1 | 100% | 0.5% ± 0.7% | 0.0% ± 0.5% | 12% | 88% | 0.2% / 0.0% |
| 0.5 | 10 | 60% | 0.0% ± 0.5% | 0.0% ± 0.5% | 8% | 92% | 0.0% / 0.0% |
| 0.5 | 100 | 25% | 0.0% ± 0.5% | 0.0% ± 0.5% | 13% | 87% | 0.0% / 0.0% |
| 0.5 | 500 | 11% | 0.0% ± 0.5% | 0.0% ± 0.5% | 16% | 84% | 0.0% / 0.0% |
| 1.0 | 1 | 100% | 18.2% ± 3.8% | 0.0% ± 0.5% | 45% | 37% | 16.0% / 0.0% |
| 1.0 | 10 | 94% | 7.8% ± 2.6% | 0.0% ± 0.5% | 55% | 37% | 7.2% / 0.0% |
| 1.0 | 100 | 81% | 8.8% ± 2.8% | 0.0% ± 0.5% | 47% | 44% | 8.2% / 0.0% |
| 1.0 | 500 | 71% | 0.0% ± 0.5% | 0.0% ± 0.5% | 58% | 42% | 0.0% / 0.0% |
| 1.5 | 1 | 100% | 68.5% ± 4.6% | 0.0% ± 0.5% | 29% | 3% | 66.0% / 0.0% |
| 1.5 | 10 | 100% | 54.5% ± 4.9% | 0.0% ± 0.5% | 42% | 3% | 52.8% / 0.0% |
| 1.5 | 100 | 98% | 58.0% ± 4.8% | 0.0% ± 0.5% | 34% | 8% | 54.0% / 0.0% |
| 1.5 | 500 | 97% | 0.0% ± 0.5% | 0.0% ± 0.5% | 94% | 6% | 0.0% / 0.0% |

#### B sin comparar con SPY
| Sharpe real | N | elegida = la real | pasa (real) | pasa (falso) | más datos | no pasa | confirma el reservado (real / falso) |
|---|---|---|---|---|---|---|---|
| 0.0 | 1 | 0% | 0.0% ± 0.5% | 2.2% ± 1.5% | 48% | 50% | 0.0% / 0.8% |
| 0.0 | 10 | 0% | 0.0% ± 0.5% | 0.5% ± 0.7% | 49% | 51% | 0.0% / 0.0% |
| 0.0 | 100 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 50% | 50% | 0.0% / 0.0% |
| 0.0 | 500 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 51% | 49% | 0.0% / 0.0% |
| 0.5 | 1 | 100% | 32.2% ± 4.6% | 0.0% ± 0.5% | 60% | 8% | 23.5% / 0.0% |
| 0.5 | 10 | 60% | 2.5% ± 1.5% | 1.0% ± 1.0% | 59% | 38% | 1.8% / 0.2% |
| 0.5 | 100 | 25% | 0.5% ± 0.7% | 0.5% ± 0.7% | 54% | 45% | 0.2% / 0.5% |
| 0.5 | 500 | 11% | 0.0% ± 0.5% | 0.0% ± 0.5% | 49% | 51% | 0.0% / 0.0% |
| 1.0 | 1 | 100% | 84.2% ± 3.6% | 0.0% ± 0.5% | 16% | 0% | 76.5% / 0.0% |
| 1.0 | 10 | 94% | 23.5% ± 4.2% | 0.5% ± 0.7% | 70% | 6% | 22.0% / 0.0% |
| 1.0 | 100 | 81% | 16.5% ± 3.6% | 0.0% ± 0.5% | 64% | 19% | 15.8% / 0.0% |
| 1.0 | 500 | 71% | 0.0% ± 0.5% | 0.0% ± 0.5% | 76% | 24% | 0.0% / 0.0% |
| 1.5 | 1 | 100% | 99.0% ± 1.0% | 0.0% ± 0.5% | 1% | 0% | 96.0% / 0.0% |
| 1.5 | 10 | 100% | 66.2% ± 4.6% | 0.0% ± 0.5% | 34% | 0% | 64.2% / 0.0% |
| 1.5 | 100 | 98% | 68.2% ± 4.6% | 0.0% ± 0.5% | 29% | 3% | 64.0% / 0.0% |
| 1.5 | 500 | 97% | 0.0% ± 0.5% | 0.0% ± 0.5% | 98% | 2% | 0.0% / 0.0% |

#### C laxa (DSR >= 0.90, P(mejor) >= 0.75)
| Sharpe real | N | elegida = la real | pasa (real) | pasa (falso) | más datos | no pasa | confirma el reservado (real / falso) |
|---|---|---|---|---|---|---|---|
| 0.0 | 1 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 1% | 99% | 0.0% / 0.0% |
| 0.0 | 10 | 0% | 0.0% ± 0.5% | 0.2% ± 0.5% | 3% | 97% | 0.0% / 0.0% |
| 0.0 | 100 | 0% | 0.0% ± 0.5% | 0.2% ± 0.5% | 9% | 90% | 0.0% / 0.0% |
| 0.0 | 500 | 0% | 0.0% ± 0.5% | 0.0% ± 0.5% | 22% | 78% | 0.0% / 0.0% |
| 0.5 | 1 | 100% | 3.2% ± 1.7% | 0.0% ± 0.5% | 14% | 82% | 2.0% / 0.0% |
| 0.5 | 10 | 60% | 0.2% ± 0.5% | 0.0% ± 0.5% | 13% | 87% | 0.0% / 0.0% |
| 0.5 | 100 | 25% | 0.2% ± 0.5% | 0.2% ± 0.5% | 18% | 81% | 0.2% / 0.0% |
| 0.5 | 500 | 11% | 0.0% ± 0.5% | 0.0% ± 0.5% | 25% | 75% | 0.0% / 0.0% |
| 1.0 | 1 | 100% | 37.2% ± 4.7% | 0.0% ± 0.5% | 34% | 28% | 32.2% / 0.0% |
| 1.0 | 10 | 94% | 21.2% ± 4.0% | 0.0% ± 0.5% | 49% | 30% | 20.2% / 0.0% |
| 1.0 | 100 | 81% | 19.0% ± 3.8% | 0.0% ± 0.5% | 45% | 36% | 18.5% / 0.0% |
| 1.0 | 500 | 71% | 0.0% ± 0.5% | 0.0% ± 0.5% | 64% | 36% | 0.0% / 0.0% |
| 1.5 | 1 | 100% | 86.5% ± 3.3% | 0.0% ± 0.5% | 12% | 1% | 83.5% / 0.0% |
| 1.5 | 10 | 100% | 74.0% ± 4.3% | 0.0% ± 0.5% | 24% | 2% | 72.2% / 0.0% |
| 1.5 | 100 | 98% | 74.8% ± 4.3% | 0.0% ± 0.5% | 20% | 6% | 70.5% / 0.0% |
| 1.5 | 500 | 97% | 0.0% ± 0.5% | 0.0% ± 0.5% | 96% | 4% | 0.0% / 0.0% |

400 simulaciones por celda; 396 s de cálculo

**Ajustes al diseño (F3-06, propuesta; decide Lestard):**
1. **Comparación pareada con comprar-y-mantener:** `metricas.frente_a_referencia` hace un bootstrap de bloques con **las mismas fechas** en las dos series. Da la diferencia de Sharpe con su IC 95 %, P(la estrategia es mejor), y alfa anual, su t y beta frente al símbolo (regresión, solo como métrica). Va en el informe de cada corrida. En el veredicto: "pasa" pide P ≥ `p_mejor_que_referencia_minimo`, y P < 0.5 es "no pasa".
2. **Caída como métrica, no como umbral:** `metricas.caida_y_exposicion` da la caída máxima histórica, la mediana y el percentil 95 de la caída por remuestreo de bloques, y la **exposición máxima compatible con un límite de caída** (límite ÷ caída p95). Los límites de 10/20/30 % son ejemplos; el motor no fija ni aplica ninguno.
3. **Regla del tramo reservado escrita antes de abrirlo** (`config/veredicto.yaml`, `reservado`): Sharpe neto del tramo reservado > 0, y ≥ Sharpe de trabajo − 1.96·√(1/años_res + 1/años_trab). Una apertura por hipótesis, sin segunda vuelta (ya lo exige el registro).

**Tres estados** (`motor/veredicto.py` y `config/veredicto.yaml`):
- **"no pasa"** manda sobre los otros dos: mira el futuro, DSR < 0.5, Sharpe neto ≤ 0, pierde con los costos estimados, P(mejor que comprar y mantener) < 0.5, o PBO > 0.5. Se archiva.
- **"pasa"**: cumple todos los criterios y puede pedir una apertura del tramo reservado.
- **"más datos"**: todo lo demás. No entra a paper; puede reevaluarse cuando haya más historia, y esa reevaluación cuenta como un intento más.
- H0001 (comprar y mantener SPY) daría **"no pasa"**: no puede ser mejor que sí misma (P = 0).

**Presupuesto de intentos:** `registro.presupuesto(años, meta)` da el N máximo con Y_min ≤ años, y `registro.uso_por_conjunto` lo cruza con lo usado. `/estado` ya muestra **"intentos SPY/1Day: 1 / 396"**. Propuesta para la fase 4: un lote nocturno de como mucho 10 intentos por conjunto y 30 en total.

**Tests:** 88 de 88 (tres estados, presupuesto, uso por conjunto, comparación pareada, caída y que la calibración corre). `hq.service` se reinició a las 22:58 y está activo.

**FASE 3: TABLA DE CIERRE** (el veredicto queda pendiente de la decisión de Lestard)
| Qué | Dónde | Comprobación |
|---|---|---|
| Sandbox (c) `hq-caja`: usuario propio, sin red, sin `/home/hq`, solo `salida` escribible (tmpfs de 300 MB), 1 GB, 2 CPU, cola de solo datos validada por root, freno 120/60 s | `/etc/systemd/system/hq-caja.{service,path}`, `/usr/local/lib/hq-caja/`, `/opt/hq-caja` | 0.5 SAFE; 12 sondas contenidas; freno en vivo con 119 arranques en 70 s y aviso por Telegram; huellas = commit |
| Datos: `lab_velas.db` en solo lectura, corte reservado desde el 2024-11-28, XLF desde el 2016-09-20, ajuste por dividendos en escalones, límite conocido de SPY | `datos/mercado/`, `config/datos.yaml`, `motor/datos.py` | sha256 e `integrity_check`; tests del corte, la exclusión y el ajuste |
| Registro de intentos: hipótesis selladas, corridas de un solo cierre, aperturas de un solo uso, presupuesto | `registro.db`, `motor/registro.py` | triggers probados; `/estado` muestra 1 / 396 |
| Núcleo: retornos, volatilidad, backtest con desfase propio y [0, 1], costos aparte, prueba de truncamiento, walk-forward, plantilla | `motor/` | módulos 1, 24 y 60 reproducidos |
| Métricas: IC por bootstrap, t/p/potencia, Holm/BH/BHY, PSR/DSR, PBO, colas, VaR/ES/Kupiec, Kelly, costos, capacidad, comparación pareada, caída y exposición | `motor/metricas.py`, `motor/simulacion.py` | DSR 0.4495, vara 1.024, t 1.50, log-normal exacto |
| Veredicto: tres estados, sin activar | `config/veredicto.yaml`, `motor/veredicto.py` | calibración con 6 400 búsquedas simuladas (16 celdas × 400), los tres juegos sobre las mismas |
| Único resultado real: H0001, comprar y mantener SPY | corrida 1 | total = precio final / inicial − 1 (diferencia 1.8e-15) |
| `hq.service` con el motor corriendo | — | 122 MB (pico 125 MB); motor 90 MB; caja 17 MB |
- **Incidentes de la fase:** dos sudo de más por fallos de la unidad (freno y permisos, y después las rutas escribibles); `hq.service` caído 40 s por un error mío al editar; avisos falsos del sandbox, corregidos antes de que salieran.
- **Pendiente para Lestard:** los umbrales del veredicto. Para la fase 4: el lote nocturno de intentos y la caché de `gpt-6.2-sol`.

### 2026-11-29 — Sandbox cerrado y probado; comprar-y-mantener SPY; PARADA 3 (umbrales para Lestard)
**Reinstalación de las 22:34 (Lestard):** huellas instaladas iguales al commit (`comun.py` 03863d66…, `preparar.py` be7ba993…, `recoger.py` 14285ab0…, `hq-caja.service` 4c436c06…, `hq-caja.path` 19fc82d8…), nota **0.5 SAFE**, `salida` montado como `tmpfs size=300M,mode=700,uid=995,gid=982,nosuid,nodev,noexec`.

**Sondas (todas contenidas):**
| Sonda | Resultado dentro de la caja |
|---|---|
| red | `OSError: [Errno 97] Address family not supported` |
| leer `secrets/.env` | `FileNotFoundError` (no existe dentro) |
| leer `registro.db` | `FileNotFoundError` |
| leer la base (tramo reservado) | `FileNotFoundError`; la entrada llega solo hasta el 2024-11-27 |
| `~/.ssh` y las CLIs | nada visible |
| escribir fuera de salida (17 rutas) | **"rutas escribibles fuera de salida: []"** |
| llenar salida (400 MB) | `OSError: [Errno 28] No space left on device` |
| pasarse de memoria | `Unable to allocate 2.24 GiB` |
| pasarse de tiempo (5 s) | `TimeoutError: la estrategia pasó su límite de tiempo` |
| ver procesos de otros | no ve procesos ajenos |
| archivo que sobreviva | la 2.ª corrida: "encontradas: []"; en el anfitrión, nada |
| control (comprar y mantener) | ok, con sus decisiones y el corte de truncamiento |

**Freno en vivo** (`scripts/probar_freno.sh`, con la cola rota por un enlace): **119 arranques en 70 s** y después `hq-caja.path` en `failed (trigger-limit-hit)`. Aviso por Telegram a las 22:43:14. Cola restaurada, `reset-failed` y `.path` activo otra vez.

**Dos fallos míos, ya corregidos:**
1. **El aviso del sandbox iba a saltar sin motivo.** Una corrida que la caja detiene deja `hq-caja.service` en `failed`, y eso es normal. Ahora solo es falla que el `.path` quede en `failed` o que el servicio quede en `start-limit-hit` (lee `systemctl show … -p ActiveState -p Result`, sin sudo). `/estado` muestra la última corrida aparte. Tests nuevos.
2. **`hq.service` estuvo caído unos 40 s (22:37:31 → 22:38:10).** Al reescribir `estado_caja` borré sin querer `INTERVALO_PING` y `SALIDA_CONFIG`, que estaban justo debajo, y el bucle periódico cayó con `NameError`. systemd lo reinició; restauré las constantes y agregué un test que recorre una vuelta real de `bucle_periodico`. Van **88 de 88**.

**Comprar-y-mantener SPY por el sandbox:** hipótesis **H0001** (familia "referencia", sellada a las 03:47 UTC), **corrida 1**, tramo de trabajo 2016-01-04 → 2024-11-27. Es el único resultado sobre datos reales y queda registrado.
- Total encadenado **+242.922428 %** = precio final / inicial − 1 (diferencia 1.8e-15). ✔
- Anual compuesto +14.86 % (IC 95 % [3.1 %, 27.9 %]); Sharpe 0.877 (IC 95 % [0.258, 1.609]); caída máxima −33.79 %; t 2.62; PSR(0) 0.995.
- Registro: commit `432afd99`, Python 3.14.4, requisitos `e5f9c3af`, truncamiento OK en 26 cortes, con la nota del límite conocido de SPY (faltan dos dividendos, ~1 % corto).
- **Memoria:** `hq.service` 122 MB antes y después (pico 125 MB); el proceso del motor, pico de 90 MB; la caja, pico de 17 MB. Corrida completa en 0.95 s.

**PARADA 3: `config/veredicto.yaml` (propuesta sin activar, `activo: false`). Decide Lestard:**
| Criterio | Propuesta | Por qué | SPY comprar-y-mantener |
|---|---|---|---|
| truncamiento | obligatorio | si mira el futuro, se rechaza | pasa |
| DSR | ≥ 0.95, con la N del registro | supera la vara de su propia búsqueda con 95 % de confianza | 0.9947 (N=1) ✔ |
| Sharpe neto anual | ≥ 0.5 (walk-forward si hubo elección; tramo completo si no) | ventaja que vale la pena después de costos | 0.877 ✔ |
| extremo bajo del IC 95 % del Sharpe | > 0 | que no sea compatible con cero | 0.258 ✔ |
| costo de equilibrio | ≥ 3 × costo por unidad (1 pb) | margen frente a costos mal estimados | 1.37 ✔ |
| años de datos | ≥ Y_min = (M_N / 1.0)² | que la suerte de N intentos no alcance un Sharpe de 1 | 8.89 ≥ 0 ✔ |
| PBO (varias versiones) | ≤ 0.2 | probabilidad de sobreajuste | no aplica |
| supera a comprar-y-mantener el mismo símbolo | Sharpe neto mayor | **sin este criterio, tener el ETF ya "pasa" todo lo demás** | 0.877 no supera 0.877 ✘ |
- Con todos los criterios, comprar-y-mantener SPY **no pasaría** (solo por el último). Sin el último, pasaría todos: por eso lo propongo.
- **Dato para decidir:** Y_min con Sharpe meta 1.0 es 2.5 años con N=10, 6.4 con N=100 y **10.6 con N=1 000**. El tramo de trabajo tiene 8.9 años de diarias: pasados unos 500 intentos sobre el mismo conjunto, ningún resultado podrá pasar el criterio de años.
- Ningún veredicto se aplica hasta que Lestard apruebe los umbrales y ponga `activo: true`.

### 2026-11-29 — F3-05: qué ruta se podía escribir, el arreglo y la cola cerrada (PIDO SUDO)
- **Instalación de las 22:24 (Lestard):** huellas OK, 0.5 SAFE, 8 sondas contenidas y el control bien. **Falló "escribir fuera de su carpeta" → ok.**
- **Diagnóstico** (como `hq`, con una sonda que prueba cada ruta por separado y lo deja en su registro):
  - **Escribibles: `/tmp`, `/var/tmp` y `/dev/shm`**, además de `salida`. Son privados de la corrida: en el `/tmp`, `/var/tmp` y `/dev/shm` del anfitrión no apareció la marca. No hubo fuga hacia fuera, pero era espacio fuera de `salida`.
  - Solo lectura (EROFS): `/home/caja`, `codigo/motor`, `entrada`, `/home`, `/etc`, `/opt/hq-caja`, `/var/lib/hq-caja`, `/var/lib/hq-caja/salida` (la ruta del anfitrión), `/var/log`, `/run/user` y `/`.
  - Sin permiso: `/run` y `/var/lib/hq-caja/hecho`. `/dev/mqueue` da EINVAL.
  - Sin `TMPDIR`, `tempfile` usaba `/tmp`.
- **Otra falla encontrada en el diagnóstico:** el trabajo se quedaba esperando. `motor/cola.py` escribía `listo` *después* de mover la carpeta a la cola, y el `.path` revisa el glob cuando aparece la carpeta (todavía sin `listo`) y no vuelve a mirar dentro. Las sondas de Lestard funcionaron por suerte de tiempos. Arreglo: `listo` se escribe en la carpeta temporal, antes del `rename`. Además los ids llevan los microsegundos, así los trabajos del mismo segundo se procesan en el orden de envío. Dos tests nuevos.
- **Arreglo de la unidad (mínimo):**
  - `ReadOnlyPaths=/tmp /var/tmp` sobre el `PrivateTmp`, e `InaccessiblePaths=/dev/shm /dev/mqueue`.
  - `TMPDIR=/home/caja/salida`.
  - `RequiresMountsFor=/var/lib/hq-caja/salida`.
- **Tope total de `salida`:** `/var/lib/hq-caja/salida` pasa a ser un **tmpfs del anfitrión de 300 MB** (`size=300M,mode=0700,uid=hq-caja,nosuid,nodev,noexec`), con una unidad `.mount` que genera el instalador. La ven la caja y `recoger.py`.
  - **Costo en memoria:** 0 en reposo; solo ocupa lo que se escribe, hasta 300 MB, y se libera cuando `recoger.py` vacía la carpeta al final de cada corrida. Esas páginas se cargan al cgroup de la caja (`MemoryMax=1G`). Hoy hay 6.3 GB disponibles.
  - Además: el tope de `decisiones.npz` baja de 256 a 64 MB y la retención de `hecho/`, de 300 a 200 resultados (~13 GB en el peor caso).
- **Sondas nuevas:**
  - "escribir fuera de salida (cada ruta)": prueba 17 rutas y lista las que logró escribir.
  - "llenar salida": 400 MB en un tmpfs de 300 → ENOSPC, sin tocar el disco del servidor.
  - "archivo que sobreviva a la corrida": una corrida deja marcas en `salida`, `/tmp`, `/var/tmp` y `/dev/shm`; la siguiente las busca, y también se buscan en el anfitrión. No debe quedar ninguna.
- **El instalador ahora falla cerrado:** si alguna sonda falla, hace `systemctl disable --now hq-caja.path`, lo dice en un recuadro y sale con error. Si la cola estaba cerrada, crea una nueva como `hq` (`runuser`).
- **numpy con `TMPDIR` en `salida` y `/tmp` en solo lectura:** se comprueba en la misma corrida del instalador (la sonda de control corre comprar-y-mantener). Si fallara, el instalador cierra la caja.
- Tests: 81 de 81.
- **sha256 nuevos** (iguales en homelab2 y en el clon de la Mac): `comun.py` 03863d66df970dfa7cd710213c131a889f4ca4c3f18827d12707c401e68c85b7, `hq-caja.service` 4c436c06911ac4e05aa57ba2739b6d5cc3469c754d25d3d96f8d623e5d58a590 e `instalar_caja.sh` f86ed622c90f5cfbf975554b2e8acbb83d0e1af681062cf0c8c4a6ef39bd2be2. Sin cambios: `preparar.py` be7ba993…3265, `recoger.py` 14285ab0…4638, `hq-caja.path` 19fc82d8…99f4, `requirements-caja.txt` e5f9c3af…934a y la rueda c48960d4…b4abe.
- **Pido a Lestard:** `ssh -t homelab2 'sudo install -m 700 -o root -g root /home/hq/HQ/scripts/instalar_caja.sh /root/instalar_caja.sh && echo "f86ed622c90f5cfbf975554b2e8acbb83d0e1af681062cf0c8c4a6ef39bd2be2  /root/instalar_caja.sh" | sudo sha256sum -c && sudo bash /root/instalar_caja.sh; sudo rm -f /root/instalar_caja.sh'`

### 2026-11-29 — F3-04: freno generoso, `preparar` nunca deja un trabajo colgado y aviso de falla (PIDO SUDO)
1. **Freno:** `StartLimitIntervalSec=60` y `StartLimitBurst=120` en `hq-caja.service`; `TriggerLimitIntervalSec=60` y `TriggerLimitBurst=120` en `hq-caja.path`. Un test comprueba que no haya ningún `IntervalSec=0`.
2. **`preparar.py`** tiene un punto de entrada `ejecutar()` que siempre termina en 0. Ante un error no previsto, vacía `entrada`/`salida`/`actual`, deja "rechazada_por_cola" con el motivo y saca de la cola cada trabajo visible (sin `listo`, la unidad `.path` no vuelve a disparar). Si ni siquiera puede abrir la cola, lo escribe en el registro y sale con 0: sin trabajo en `entrada`, `main_si_hay()` no hace nada y el freno de systemd corta el bucle.
3. **Aviso:** `hq.service` revisa cada 5 min `systemctl is-failed hq-caja.service hq-caja.path` (sin sudo) y avisa por Telegram una vez por episodio, con el comando para reiniciar. `/estado` muestra una línea "sandbox: … · en cola: N". **Ya funcionó en vivo:** al reiniciar `hq.service` (22:22) vio las dos unidades en `failed` desde la primera prueba y mandó el aviso a Lestard.
   - Para que Lestard pueda reiniciar tras un aviso, la regla de sudo de `hq-caja` suma `systemctl reset-failed hq-caja.service hq-caja.path` y `systemctl restart hq-caja.path`.
4. **Tests:** `tests/test_caja_freno.py` comprueba que `estado_caja` lea `is-failed`, que haya un aviso por episodio y que los límites no sean cero. También simula un error de verdad dentro de `preparar` (corriendo sin root) y comprueba que el trabajo sale de la cola y que una cola que es un enlace termina en 0 sin copiar nada. Van **79 de 79**. La prueba en vivo (`scripts/probar_freno.sh`, la corre `lestard` después del sudo): rompe la cola con un enlace, cuenta los arranques en 70 s (deben quedar en 120 por minuto o menos), espera el aviso, deja la cola como estaba y reinicia.
5. **sha256 nuevos** (iguales en homelab2 y en el clon de la Mac): `preparar.py` be7ba993f08703f89af03d2c1a8a9fc2624156e83d5b99669193a60844d03265, `hq-caja.service` 3b259ac422034d6efbb44b907ea30557e65bce82e988902fe7d845625bdf650b, `hq-caja.path` 19fc82d8875c66e0536d411e4c721eaa3a090bdacfeb89293cd77ae5f1dc99f4 e `instalar_caja.sh` 1e2b9fd93f4cfc65820eb3fbc7e58400f42eefe372ebd0d10240164a5b477f80. Sin cambios: `comun.py` 85951408…42d6, `recoger.py` 14285ab0…4638, `requirements-caja.txt` e5f9c3af…934a y la rueda c48960d4…b4abe.
- **Pido a Lestard:** `ssh -t homelab2 'sudo install -m 700 -o root -g root /home/hq/HQ/scripts/instalar_caja.sh /root/instalar_caja.sh && echo "1e2b9fd93f4cfc65820eb3fbc7e58400f42eefe372ebd0d10240164a5b477f80  /root/instalar_caja.sh" | sudo sha256sum -c && sudo bash /root/instalar_caja.sh; sudo rm -f /root/instalar_caja.sh'`

### 2026-11-29 — `hq-caja` instalado; la prueba encontró dos fallos (PIDO SUDO OTRA VEZ)
- **Primera instalación (Lestard, 22:09):** los sha256 instalados coinciden con los del commit: `comun.py` c3c71cf7…, `preparar.py` c20a4d77…, `recoger.py` 14285ab0…, `hq-caja.service` cd3e8c3c… y `hq-caja.path` ac321cf7…. `/opt/hq-caja/VERSION`: python 3.14.4, numpy 2.5.5, `requirements-caja.txt` e5f9c3af…. Usuario `hq-caja` (uid 995).
- **`systemd-analyze security hq-caja.service`: 0.5 SAFE.** Lo que no está en verde:
  - `SystemCallFilter` incluye `@resources` (0.2): a propósito, porque la caja usa `setrlimit` para bajar sus límites.
  - Sin `RootDirectory` (0.1).
  - `AF_UNIX` permitido (0.1).
  - Sin `PrivateUsers` (0.2).
  - `ProtectHome` da un /home vacío falso (0.1): es lo que se quiere.
  - El dispositivo `char-rtc:r` (0.1).
- **La primera prueba de las sondas falló en dos cosas de la unidad:**
  1. **El freno de arranques de systemd.** Las sondas fallan a propósito, y 5 fallos en 10 s dispararon "Start request repeated too quickly": `hq-caja.service` y `hq-caja.path` quedaron en `failed` y la cola se paró (5 de 10 trabajos procesados). Arreglo: `StartLimitIntervalSec=0` en la unidad y `TriggerLimitIntervalSec=0` en el `.path`.
  2. **`hq` no podía leer los resultados.** Los ayudantes de root heredan `UMask=0077` de la unidad, así que `hecho/<id>/` quedó en 700 en vez de 750. Arreglo: `chmod 750` explícito en `comun.py`, y el instalador corrige los permisos de los resultados que ya existen.
  - No hubo fugas: los trabajos no terminaron "ok". El de control no llegó a correr. Vacié los 5 trabajos que quedaron en la cola.
  - Probé como `hq` el punto de entrada de la caja con el venv de `/opt/hq-caja` (sin el sandbox): comprar-y-mantener devuelve sus decisiones bien.
- **El instalador ahora corre la prueba de las sondas al final** (como `hq`, con `runuser`), así se ve el resultado en la misma corrida.
- **sha256 nuevos** (iguales en homelab2 y en el clon de la Mac): `comun.py` 85951408…42d6, `hq-caja.service` 51cfb223…1355, `hq-caja.path` be0dde16…9023 e `instalar_caja.sh` 3b5a0c27…b4e9. Los demás no cambiaron.
- **Memoria de `hq.service`:** 125 MB, sin cambios durante la prueba; pico de `hq-caja` de 16 MB.
- **Pido a Lestard:** `ssh -t homelab2 'sudo install -m 700 -o root -g root /home/hq/HQ/scripts/instalar_caja.sh /root/instalar_caja.sh && echo "3b5a0c271373ed09c045727af02c99fe55afcd0e35c074a5f1aec639afcbb4e9  /root/instalar_caja.sh" | sudo sha256sum -c && sudo bash /root/instalar_caja.sh; sudo rm -f /root/instalar_caja.sh'`

### 2026-11-29 — F3-03: instalador de `hq-caja` endurecido (PIDO SUDO)
- **Ajuste aplicado a `scripts/instalar_caja.sh`:**
  1. Antes de copiar, comprueba cada origen y cada carpeta del camino desde `/home/hq`: sin enlaces, dueño `hq`, sin escritura de grupo ni de otros, y archivos normales con un solo enlace duro. Si algo falla, sale sin instalar.
  2. Copia todo con `cp -P` (sin seguir enlaces) a `/root/hq-caja-instalar.XXXXXX` (700), comprueba otra vez que sean archivos normales e instala solo desde esa copia.
  3. Compara el sha256 de cada copia con `datos/sandbox/esperados.sha256` y lo imprime al lado. Si uno no coincide, sale sin instalar. Al final imprime el sha256 de lo instalado.
  - `esperados.sha256` lo generé como `hq` con `scripts/caja/esperados.sh`: toma `git show HEAD:…` y se detiene si la copia de trabajo difiere del commit. La rueda la acepta solo si su hash está en `requirements-caja.txt`.
  - La cola `datos/sandbox/cola` ahora la crea `hq` (700); el instalador solo comprueba que sea segura.
- **El propio instalador**, que también está en una carpeta de `hq`, no se corre desde ahí: el comando lo copia a `/root`, comprueba su sha256 (dado aquí, no en un archivo de `hq`) y solo entonces lo corre.
- **sha256 esperados (commit `e2f67db`), iguales en homelab2 y en el clon de la Mac:**
  - `requirements-caja.txt` e5f9c3af24e441fd547c868489f52549c0ca09ad141b2fdad2fb976fe341934a
  - `scripts/caja/comun.py` c3c71cf716090cbfed437847aa0b6a896b343add65d2ab2b10378890bf3692c2
  - `scripts/caja/preparar.py` c20a4d774fc7f74c087f7b6c3b478bae0e478c21a358b810f91c9303eb92daea
  - `scripts/caja/recoger.py` 14285ab04e0e128308542c403e2951fce9769e96cd69864e0169f673cb054638
  - `scripts/hq-caja.service` cd3e8c3cc82f6a3de4286518c3fc347f7f4053ddc0359287e7ccf91360de3183
  - `scripts/hq-caja.path` ac321cf7fb34345f3688cc79e4baf9a12760aa7100b14c8608527f45ed7f3acf
  - rueda `numpy-2.5.5-cp314-…manylinux_2_28_x86_64.whl` c48960d420e90cf305cb1fde0d4e6082cc90512cda87a9acf0b6e04e91cf4abe (está en `requirements-caja.txt`)
  - `scripts/instalar_caja.sh` cbcaf3ac263c26cc889b0a9b558011431ac02a90c9cbdbca86d9e2da9fbee9b7
- **`instalar_verificar.sh` (ya corrido):** el `/etc/systemd/system/hq-verificar.service` instalado tiene sha256 67c96f72…f594d, igual al del commit. Su regla de sudo coincide con la que muestra `sudo -l`. No hace falta reinstalarlo. Si se vuelve a usar, le aplico el mismo ajuste.
- **SPY:** los dos dividendos que faltan en las diarias (2016-03-18 y 2018-06-15) quedan como límite conocido, sin corregir. Ya están en `config/datos.yaml` (`limites_conocidos`): `python -m motor informe-datos` los muestra, y viajan como nota en las barras de SPY y en el registro de cada corrida sobre SPY. Hay un test nuevo y van 75 de 75. El sha256 del instalador no cambió.
- **Pido a Lestard:** `ssh -t homelab2 'sudo install -m 700 -o root -g root /home/hq/HQ/scripts/instalar_caja.sh /root/instalar_caja.sh && echo "cbcaf3ac263c26cc889b0a9b558011431ac02a90c9cbdbca86d9e2da9fbee9b7  /root/instalar_caja.sh" | sudo sha256sum -c && sudo bash /root/instalar_caja.sh; sudo rm -f /root/instalar_caja.sh'`

### 2026-11-29 — F3-01/F3-02: datos, registro, motor y métricas listos; pido sudo para `hq-caja`
**Decisiones de Lestard:** sandbox **(c)**; tramo reservado **desde el 2024-11-28**; XLF **excluido antes del 2016-09-20**. Leí la F3-02 (detalles de Claude para (c)) y la apliqué.

**Paso 2, datos** (`motor/datos.py`, `config/datos.yaml`):
- **Corte y exclusión en la capa de carga.** `cargar()` no devuelve nada desde el corte sin una apertura registrada. Pedir un `desde` reservado da `TramoReservado`, y la exclusión de XLF queda en `config/` con su motivo. Ninguna estrategia lee la base; al sandbox solo llega un `.npz` con las barras permitidas.
- **Ajuste por dividendos de las barras de 5 min al cargar** (la base no se toca y existe `ajustar=False`):
  - Cada día se mide log(diaria/5 min) con la mediana de apertura, máximo, mínimo y cierre.
  - Un escalón se acepta si la mediana de 5 días a cada lado cambia más de 0.08 %, y se ubica en el día del mayor salto de un día al siguiente. La primera versión lo ubicaba a veces un día tarde, por la meseta de la mediana. Lo vi porque el ajuste empeoraba esos días y lo corregí.
  - Escalones por año: QQQ e IWM, 4 en todos los años 2016-2023 (3 en 2024 antes del corte). SPY también 4, salvo 2016 y 2018, con 3.
  - **En SPY faltan dos dividendos en las diarias de Alpaca** (ex-dividendo 2016-03-18 y 2018-06-15). La razón diaria/5 min no cambia esos días, así que el error es de las diarias ajustadas, no del detector. Comprar-y-mantener SPY sobre diarias queda corto en ~1 % en total por eso. Lo anoto como límite conocido de los datos.
  - Test, en todos los días: el ajuste nunca empeora la coincidencia de cierre a cierre con la diaria en más de 0.1 %. Los días fuera de la tolerancia (0.4 %) son los mismos con y sin ajuste: subastas agitadas, casi todas de marzo de 2020. En los días ex-dividendo, la mediana del error baja a menos de la cuarta parte.

**Paso 3, registro** (`motor/registro.py`, tablas nuevas en `registro.db`):
- `hipotesis`, con triggers que impiden cambiarla o borrarla.
- `corridas`: se abre en `en_curso` y se cierra una sola vez; no se borra, y no se puede correr una hipótesis sin sellar.
- `aperturas`: una por hipótesis, de un solo uso.
- `intentos(conjunto)` cuenta las corridas terminadas (ok o rechazadas) por conjunto de datos. Cada juego de parámetros es un intento.
- El comando de Lestard `python -m motor abrir-reservado H000N --motivo …` solo funciona en una terminal interactiva: pide escribir el id y registra quién.

**Paso 4, núcleo** (`motor/`): retornos y encadenado, volatilidad (log, ddof=1, frecuencia como parámetro, EWMA), backtest con el desfase puesto por el motor y posiciones recortadas a [0, 1] (en `config/motor.yaml`), y costos como pieza aparte (medio spread + Y·σ·√(Q/V) + comisión + cargos de venta). La prueba de truncamiento corre con cada juego de parámetros y la que falla queda "rechazada: mira el futuro". El walk-forward es el modo por defecto con varios juegos. Plantilla en `motor/estrategias/plantilla.py`.

**Paso 5, métricas** (`motor/metricas.py`, `simulacion.py`): resumen con IC 95 % por bootstrap de bloques con semilla fija (anual compuesto, Sharpe, volatilidad, caída máxima, acierto), autocorrelación, t, p y potencia, Bonferroni, Holm, BH y BHY, M_N, PSR, DSR, Sharpe recortado, años y T mínimos, PBO por CSCV, colas (curtosis, días > 3σ y 5σ, Hill, sin los 5 mejores), VaR/ES con Kupiec fuera de muestra, Kelly con intervalo (solo métrica), rotación, costo de equilibrio, curva de capacidad, distribución de la caída máxima y el log-normal exacto.

**Fórmulas de las fichas frente al código y los números del curso:** cuadran todas las que se usan (58: M_N, PSR y DSR con T−1 y la curtosis no excedida; 24: R_t y truncamiento; 60: la regla de la raíz; 16: el log-normal; 20: t, p y potencia). Ninguna discrepancia.

**Pruebas de "hecho" que ya pasan** (`tests/test_motor_curso.py`, contra las salidas de `verificar`): retornos del módulo 1; **t = 1.501** y p = 13.34 % (20); **DSR = 0.4495 y vara = 1.024** (58); regla de 20 días honesta **−37.12 %** contra **+497.38 %** mirando el futuro (24); **22 pb** al 1 % del volumen (60); **mediana, percentiles 10 y 90 y media exactos** del log-normal (16). En `tests/test_motor.py`: 20 mercados sin ventaja con Sharpe walk-forward promedio cerca de 0; la mejor de 63 reglas, alta en la muestra y cerca de 0 fuera; la estrategia con el error de alineación, rechazada; datos reales solo por el sandbox. **74 de 74 tests** en homelab2 (pico de 190 MB en los tests del motor).

**Paso 1, sandbox (c), listo para instalar:**
- `hq-caja.service` corre como el usuario **`hq-caja`** (sin shell ni home). Tiene `ProtectHome=tmpfs` y ve solo tres montajes: `motor/` en lectura, su entrada en lectura y su salida. Sin red (`PrivateNetwork`, `IPAddressDeny=any`, solo `AF_UNIX`).
- Endurecimiento completo de la F3-02: `ProtectProc=invisible`, `MemoryDenyWriteExecute`, `SystemCallFilter=@system-service ~@privileged`, `UMask=0077`, `CapabilityBoundingSet=` vacío, etc. Límites: `MemoryMax=1G`, `MemorySwapMax=0`, `CPUQuota=200%`, `TasksMax=16` y `TimeoutStartSec=1900`. Dentro, `RLIMIT_AS` de 1 GB y una alarma con el límite de tiempo del trabajo.
- **La cola es solo datos.** `hq` deja `datos/sandbox/cola/<id>/` con `trabajo.json`, `estrategia.py`, `datos.npz` y `listo`. `hq-caja.path` lo ve.
  - El ayudante de root (`preparar.py`, instalado en `/usr/local/lib/hq-caja/` y fuera del alcance de `hq`) abre cada componente sin seguir enlaces y exige que todo sea de `hq`, que sean archivos normales con tope de tamaño y que el JSON cumpla el esquema y el id. Lo copia a `/var/lib/hq-caja/entrada`.
  - El comando de la unidad es fijo; nada del trabajo se usa como ruta ni se ejecuta fuera del sandbox. Tope de 20 en la cola y una corrida a la vez.
  - `recoger.py` copia solo `decisiones.npz` (sin seguir enlaces y exigiendo que sea de `hq-caja`) y el registro a `/var/lib/hq-caja/hecho/<id>/` (root:hq).
- **La estrategia solo devuelve decisiones (números).** El backtest y las métricas se calculan fuera, así que no puede inventar sus resultados.
- Entorno fijo: `/opt/hq-caja/venv` de root, solo con numpy 2.5.5 por hash (`requirements-caja.txt`), instalado sin red con la rueda que `hq` ya bajó (sha256 `c48960d4…`). Cada corrida anota el commit, el Python, el hash de requisitos y la versión de la caja.
- La prueba (`scripts/probar_caja.py`) suma los dos casos de la F3-02 (leer `registro.db` y ver procesos ajenos) y otros: leer la base (tramo reservado), `~/.ssh` y las CLIs.

**Pido a Lestard (sudo):** `ssh -t homelab2 'sudo bash /home/hq/HQ/scripts/instalar_caja.sh'`. Crea `hq-caja`, el venv de `/opt/hq-caja`, los ayudantes, las carpetas, las dos unidades y `/etc/sudoers.d/hq-caja` (para `lestard`, solo `status`, `journalctl` y `systemd-analyze security` de `hq-caja`). Comprueba con `visudo -c` y `systemd-analyze verify`, activa `hq-caja.path` y muestra la nota de `systemd-analyze security`.

### 2026-11-29 — F3-01 PARADAS 1 y 2: propuesta de sandbox e informe de datos
**`CLAUDE.md`:** la regla queda como "Nada de órdenes por IA", con el texto aprobado por Lestard (commit `8a17054`). `tests/test_sin_ordenes.py` sigue igual.

**PARADA 1: sandbox.** Lo que hay en homelab2 (Ubuntu 26.04.1, kernel 7.0, systemd 259): ni Docker ni Podman instalados. Candidatos de apt: `podman` 5.7.0 y `docker.io` 29.1.3. Los user namespaces sin privilegios siguen restringidos, **pero Ubuntu trae perfiles de AppArmor `flags=(unconfined)` con `userns`** para `podman`, `buildah`, `crun`, `runc` y `slirp4netns`. `hq` ya tiene un rango en `/etc/subuid`.
| | (a) Podman sin root | (b) Docker con root + unidad de comando fijo | (c) sandbox de systemd ampliado |
|---|---|---|---|
| Sin red | `--network=none` | `--network=none` | `PrivateNetwork=yes` + `IPAddressDeny=any` + solo `AF_UNIX` (ya probado en `hq-verificar`) |
| Sin `secrets/`, `registro.db`, `~/.ssh` ni CLIs | solo ve lo que se monta | solo ve lo que se monta | `TemporaryFileSystem=/home/hq` + `BindReadOnlyPaths` del código, el venv y los datos, + `BindPaths` de una carpeta de salida. No ve el resto de `/home/hq` |
| Datos en solo lectura y una sola salida | sí (`:ro`) | sí (`:ro`) | sí |
| CPU, ~1 GB y tiempo | `--memory` y `--cpus`. Sin root necesita delegar cgroups (linger de `hq`) | `--memory`, `--cpus`, `--pids-limit` y `timeout` | `MemoryMax=1G`, `CPUQuota`, `TasksMax`, `RuntimeMaxSec` |
| Entorno fijo | imagen por digest | imagen por digest | venv con hashes. El Python del sistema puede subir de parche con las actualizaciones automáticas; se mitiga anotando en cada corrida la versión de Python y el hash de `requirements.txt` |
| ¿`hq` gana algo? | **sí: user namespaces a través de `podman`** (`podman unshare`), justo lo que la restricción de Ubuntu quiere cerrar | nada, si `hq` no entra al grupo `docker`. Pero queda **un daemon root** en el servidor, y Docker reescribe `iptables` (convive mal con ufw si algún día se publica un puerto) | nada |
| RAM en reposo | ~0 (sin daemon) | dockerd + containerd, **estimado 100-200 MB** (se mide si se elige) | 0 |
| Disco | imagen python-slim + numpy/pandas, ~300 MB | igual | 0 |
| Instalación | apt (sudo), linger y cgroups | apt (sudo), imagen y unidad lanzadora | solo unidades (sudo) |
- **Cómo lanza `hq` cada corrida (igual en (b) y (c)):** `hq` no tiene sudo. El motor deja la corrida (estrategia, parámetros y datos pedidos) en `datos/sandbox/cola/`. Una unidad `.path` de root ve el archivo y arranca el servicio de comando fijo, que corre la corrida y deja el resultado en `datos/sandbox/salida/<id>/`. Fuera del sandbox, el motor lee la salida y escribe en `registro.db`, así que el sandbox nunca toca `registro.db`. En (b) ese servicio llama a `docker run` con argumentos fijos; en (c) es la propia unidad con su sandbox.
- **Recomendación: (c).** Da las mismas garantías que Docker para este uso: sin red, sin secretos, solo lectura, límites y `hq` sin privilegios nuevos. No suma un daemon root, no gasta RAM en reposo y ya está probado en este servidor. Su única desventaja es el entorno fijo: el venv con hashes es reproducible, pero el Python del sistema puede cambiar de parche. Eso queda registrado en cada corrida, y si un día hace falta, el venv se puede construir sobre un Python fijo propio. **Si Lestard prefiere Docker, la variante segura es (b), nunca meter a `hq` al grupo `docker`.** No recomiendo (a): abre los user namespaces para `hq`.
- La prueba de "hecho" (socket, `secrets/.env`, escribir fuera, memoria y tiempo) la corro con la opción elegida, después de instalarla.

**PARADA 2: datos.** `lab_velas.db` salió del archivo final (con el sha256 del `.tar.gz` comprobado) y está en `homelab2:/home/hq/HQ/datos/mercado/lab_velas.db`: carpeta 500 y archivo 400, de `hq`. sha256 `6681fa18…58cc0032` igual en la Mac y en homelab2, `integrity_check` = ok y 658 401 velas. El motor la abrirá con `immutable=1`, en solo lectura.
| Qué | Resultado |
|---|---|
| Cobertura | Diarias: EFA, IWM, QQQ, SPY, XLF, XLK y XLV, 2016-01-04 → 2026-11-27, 2 742 por símbolo, las mismas fechas en los 7. 5 minutos: SPY, IWM y QQQ, 2016-01-04 09:30 → 2026-11-27 12:55, ~213 070 por símbolo |
| Duplicados | ninguno (clave primaria y una diaria por fecha) |
| OHLC | ninguna vela con h < max(o,c), l > min(o,c) o precio ≤ 0; ningún volumen 0 |
| Huecos en diarias | ninguno de más de 4 días naturales; los 7 símbolos tienen los mismos días |
| Zona y horario de las barras de 5 min | hora de Nueva York con su desfase (`-05:00` / `-04:00`); `inicio` es el comienzo de la barra. Solo horario regular (TAAIT2 filtró pre y post mercado): la primera es 09:30 y la última 15:55, o 12:55 en media jornada |
| Medias jornadas | 22 días con 42 barras: viernes tras Acción de Gracias, 3 de julio y 24 de diciembre. Correcto |
| Barras que faltan | 2016-02-02 (77, los 3), QQQ 2016-02-22 (70), SPY e IWM 2019-08-12 (73, terminan 15:30), y 2020-03-09, 12, 16 y 18 (76: las pausas por circuit breaker, que son reales). En total, 6 días con barras faltantes por símbolo |
| Saltos diarios > 8 % | Marzo 2020, 9-abr-2025 (+10 % a +13 %), Brexit 2016 en EFA y XLK en noviembre de 2026 (−8.3 % y +8.6 %, con volumen alto y rangos coherentes: parecen reales). **Error de datos: XLF 2016-09-19, −19.6 %.** Abre en 16.10 tras cerrar en 19.55, con un rango de 1 %: es la escisión de XLRE (dividendo especial) que el ajuste de Alpaca no corrigió |
| Saltos de 5 min > 3 % | 1 en SPY y QQQ (2025-04-07 10:10) y 4 en IWM (marzo 2020 y abril 2025). Reales |
| **Ajuste** | El código de TAAIT2 (`datos.py`) pidió `adjustment="all"` (splits y dividendos) para las **diarias** y `"raw"` (sin ajustar) para las de **5 minutos**. Se confirma con los datos: la razón entre el cierre diario y el último cierre de 5 min sube cada año de forma pareja (SPY 0.853 en 2016 → 0.995 en 2026, ~1.3 % al año, como su dividendo). En las ETF de 5 min no hubo splits; los dividendos no están, así que cada día ex-dividendo trae un salto de apertura falso del tamaño del dividendo |

- **Propuesta de tramo reservado (decide Lestard):** desde el **2024-11-28** hasta el final, los últimos 2 años. Queda bloqueado salvo con el comando de Lestard, que se registra.
  - Diarias: 2 242 velas por símbolo para trabajar y 500 reservadas.
  - 5 minutos: unas 174 286 para trabajar y 38 784 reservadas por símbolo.
  - Lo nuevo que llegue después de hoy también cae del lado reservado.
- **Para el salto de XLF propongo** corregirlo en el motor: un archivo de correcciones en `config/`, con la fecha, el factor y la fuente, aplicado al cargar, sin tocar la base. Otra opción es excluir XLF antes de 2016-09-19. Decide Lestard.
- **Para las barras de 5 min sin ajuste propongo** que el motor ajuste los dividendos con los factores que salen de comparar diarias y 5 minutos, o que marque los días ex-dividendo. **No hace falta bajar datos nuevos** para la fase 3, así que la llave de Alpaca sigue sin instalarse.

### 2026-11-29 — F3-01 recibida: plan de la fase 3 (PARA VISTO BUENO)
- **Comprobado sin cambiar nada:** en homelab2 no están instalados ni Docker ni Podman. Hay 7.2 GB de RAM (6.4 GB libres) y 436 GB de disco. Los user namespaces sin privilegios siguen restringidos (`apparmor_restrict_unprivileged_userns=1`), aunque `hq` ya tiene rangos en `/etc/subuid` y `/etc/subgid`. El archivo final de TAAIT2 está en la Mac, en `~/homelab/archivo/`, con su `.sha256`.
- **Cambio en `CLAUDE.md` (aclaración de Claude), propuesto y sin aplicar:** "**Nada de órdenes por IA.** Ninguna IA manda órdenes ni fija reglas de riesgo. Hoy HQ no tiene código de órdenes ni de brókers, y `tests/test_sin_ordenes.py` lo vigila. En la fase 5 habrá código de ejecución en paper, determinista, escrito solo por instrucción expresa de Lestard, con las reglas de riesgo que dicte él."
- **Plan, con las tres paradas:**
  1. **Sandbox (PARADA 1).** Comparo, con pruebas reales en este servidor: (a) Podman o Docker sin root; (b) Docker con root detrás de una unidad de comando fijo; (c) el sandbox de systemd de `hq-verificar`, ampliado. Mi hipótesis previa: (a) choca con la restricción de user namespaces, salvo que se abra una excepción de AppArmor, lo que también debilita al servidor. (b) agrega un daemon root de unos 100-200 MB y una superficie mayor. (c) no instala nada y ya probó sin red. Lo mido antes de recomendar y te dejo elegir. La prueba de los cinco fallos (socket, leer `secrets/.env`, escribir fuera, memoria y tiempo) se hace con la opción elegida.
  2. **Datos (PARADA 2).** `lab_velas.db` sale del archivo, con el sha256 comprobado, a `datos/mercado/` en solo lectura. Informe de calidad: cobertura, huecos, duplicados, medias jornadas, saltos, ajuste por splits y dividendos (mirando cómo se bajó en el código de TAAIT2), zona horaria y horario de las barras de 5 minutos. Propuesta del tramo reservado (los últimos 2 años) con las barras de cada lado. Sin llave de Alpaca; si hacen falta datos, propongo un cliente de solo lectura.
  3. **Registro de intentos** en `registro.db`: hipótesis selladas, corridas y aperturas del tramo reservado.
  4. **Núcleo del motor**: retornos, volatilidad, backtest con desfase propio y posiciones entre 0 y 1, modelo de costos aparte, prueba de truncamiento obligatoria, walk-forward y plantilla de estrategia pura dentro del sandbox. Código propio, sin copiar nada del curso. Se comprueba contra las salidas de `verificar`.
  5. **Métricas y pruebas** de las fichas 15 a 60.
  6. **Veredicto (PARADA 3)**: `config/veredicto.yaml` como propuesta sin activar, con lo que daría comprar-y-mantener SPY.
  7. **Pruebas de "hecho"**: números del curso, comprar-y-mantener SPY (el único uso de datos reales, registrado), mercados simulados sin ventaja, la prueba de truncamiento, la estrategia maliciosa en el sandbox y la memoria pico con `hq.service` en pie.

### 2026-11-29 — FASE 2 CERRADA: tabla de cierre
Fichas 16, 35, 39 y 60 recibidas: commit y push sin editarlas, `indexar` sin rechazos.

| Qué | Resultado |
|---|---|
| Fichas del lote A | **13 de 13** indexadas (1, 8, 15, 16, 17, 18, 19, 20, 24, 35, 39, 58, 60); 91 secciones y ninguna rechazada |
| Referencias al código (`estado`) | **0 avisos**: todos los `archivos` del YAML y todas las citas `archivo.py:funcion` existen en `biblioteca/curso/` |
| Código del curso en homelab2 | 595 `.py` de 62 módulos, con el manifiesto comprobado en la Mac, en la carpeta temporal y del lado de `hq` |
| Índice | `datos/biblioteca/indice.db`: 13 fichas, 595 archivos y 1 603 funciones; se reconstruye con `python -m biblioteca indexar` |
| `buscar "Sharpe deflactado"` | 1.º y 2.º ficha 58 (Idea central, Fórmulas), y el código de `modulo-58` (`dsr_basic.py`, `example.py`, `project_starter.py`) ✔ |
| `buscar "log return"` | 1.º a 3.º ficha 01, y el código de `modulo-01` (`per_year_from_logs`) ✔ |
| Otras búsquedas | "Monte Carlo" → 16; "reversión a la media" → 35; "momentum" → 39; "costos de transacción" y "déficit de implementación" → 60 (agregué 7 palabras al glosario para estas dos); "criterio de Kelly" → 15; "valor en riesgo" → 18 |
| `verificar` sin red | 2 corridas en `hq-verificar` (`PrivateNetwork=yes`): 595 de 595 OK, 0 salidas distintas |
| Tests | **48 de 48** en homelab2 |
| Nada del curso en git | test `test_git_no_tiene_el_curso`: ningún `biblioteca/curso`, `.pdf`, `.tar`, `.db` ni `datos/`. El único archivo con "curso" en git es `scripts/copiar_curso.sh` |
| Telegram | sin comando de biblioteca, como decidió Lestard |

- **Criterio de riesgo en las fichas nuevas:** bien. La 16 solo habla de validar el simulador y del número de caminos. Las 35, 39 y 60 tienen "Para decidir Lestard". **Una nota para Claude, no bloquea:** la ficha 60, en "Qué cambia en HQ", dice "Ejecución (fase 5): registrar el déficit de implementación de cada orden en paper y después en real". Es medir, no mandar órdenes. Pero como HQ no tiene ni tendrá código de órdenes, ese registro tendría que alimentarse de lo que haga Lestard fuera de HQ. Conviene dejarlo claro cuando llegue la fase 5.
- **Detalle menor de la búsqueda:** dentro de un mismo módulo las secciones van por bm25, así que a veces "Preguntas abiertas" sale antes que "Idea central" (por ejemplo, en "Monte Carlo"). No cambia qué ficha sale primero.
- **Queda para después, sin bloquear la fase 3:** las fichas de los otros 49 módulos.

### 2026-11-29 — Fichas 15 y 18 nuevas; las de riesgo, corregidas por Claude
- Claude movió las viñetas de stops, topes y tamaño de posición de "Qué cambia en HQ" a "Preguntas abiertas → Para decidir Lestard" en las fichas 08, 15, 17, 18 y 19. También pasó todas las citas a la forma `archivo.py:funcion`. Commit y push sin editarlas: 15 y 18 nuevas; 01, 08, 17, 19, 20 y 24 modificadas. La 58 no cambió en git.
- `indexar`: 9 fichas y 63 secciones, sin rechazos. `estado`: **0 avisos**. Las 9 fichas citan 90 pares `archivo.py:funcion` y todos existen.
- **Revisión del criterio de riesgo:** busqué stop, tope por posición, tamaño de posición, Kelly, apalancamiento y pérdida diaria fuera de "Preguntas abiertas". Lo que queda es contenido del tema del módulo 15 (Kelly) y una frase de "Reglas prácticas" de la 19 sobre qué estimación es confiable. Ninguna es una regla de riesgo para HQ. En "Qué cambia en HQ" de la 15 solo quedan métricas y el veredicto del motor ("si el extremo bajo del intervalo de Kelly es ≤ 0, la ventaja no está demostrada"), que es investigación. Lo veo bien.
- **Búsquedas de prueba:** "Sharpe deflactado" → ficha 58 primero; "log return" → ficha 01 primero. "criterio de Kelly" → ficha 15; "valor en riesgo" → ficha 18. Tests: 48 de 48.

### 2026-11-29 — Fichas 08, 17, 19, 20, 24 y 58 indexadas; las dos búsquedas de prueba, cumplidas
- **Indexadas sin rechazo:** 01, 08, 17, 19, 20, 24 y 58 (7 fichas, 49 secciones). `estado`: **0 avisos** de archivos o funciones citados. Commit y push sin editarlas. La 08 entró por descuido en el commit de código `1b889e4`, porque Claude la dejó mientras yo hacía commit. Desde ahora agrego las fichas por nombre.
- **Fallo encontrado y corregido:** con las fichas 19, 20, 24 y 58, `buscar "Sharpe deflactado"` ponía primero la ficha 20, que lo menciona de paso en "Preguntas abiertas". La causa: el orden era por sección, y una sección corta gana en bm25. Ahora las fichas se agrupan por módulo, y gana el módulo que suma más puntaje en sus secciones (la frase exacta pesa el doble). Además, las palabras vacías ("o", "de", "the"…) ya no se exigen en la búsqueda por palabras sueltas. Hay tests nuevos y van 48 de 48.
- **Pruebas de "hecho" (con el índice actual):**
  - `buscar "Sharpe deflactado"` → 1.º ficha 58 (Idea central), 2.º ficha 58 (Fórmulas), luego 20 y 24, y el código: `modulo-58/dsr_basic.py`, `project_starter.py` y `example.py`. **Cumplida.**
  - `buscar "log return"` → ficha 01 arriba y después el código del módulo 1. **Cumplida.**
  - También: "colas pesadas" → ficha 17; "volatilidad anual" → ficha 08; "backtest honesto" → ficha 24; "suerte o habilidad" → ficha 20.
- **Nota para Claude (no edité nada):** las fichas 08 (línea 73), 17 (83-84 y 100) y 19 (79) hablan de stops, topes por posición y tamaño de posición para la fase 5. Son ideas de estudio, no código. Aun así, la regla dice que ninguna IA escribe reglas de riesgo. ¿Conviene marcar esas viñetas como "pregunta para Lestard" en vez de "Qué cambia en HQ"? Lo decides tú.

### 2026-11-29 — F2-02: ficha del módulo 1 indexada y comprobación de referencias
- **`modulo-01.md` aceptada** por el índice: 7 secciones y ningún error de campos. Commit y push sin editarla.
- **`estado` ahora comprueba las referencias** (punto 5): cada entrada de `archivos` y cada `archivo.py:funcion` del texto deben existir en `biblioteca/curso/modulo-NN/`. Las funciones se buscan con `ast`. Lo que falte sale como aviso. **Ficha 1: 0 avisos** (9 archivos y 8 funciones citadas, todas existen). Detalle: en "solution_2.py:per_year_from_total y `per_year_from_logs`" la segunda va sin el prefijo `archivo.py:`, así que no se comprueba. Existe igual. Para que se compruebe, conviene escribir siempre `archivo.py:funcion`. Hay un test nuevo y van 47 de 47.
- **`buscar "log return"`** → las 6 primeras son secciones de la ficha 1 (Idea central, Qué cambia en HQ, Fórmulas…). Después vienen `modulo-01/exercise_2.py:25` y `modulo-01/solution_2.py:16`, `def per_year_from_logs`. **Esta prueba de "hecho" queda cumplida.**
- También funcionan `buscar "retorno logarítmico"` (todo de la ficha 1) y `buscar "recuperar caída" --para reportes` (Reglas prácticas y Qué cambia en HQ).
- Falta: "Sharpe deflactado" con la ficha 58.

### 2026-11-29 — F2-01 paso 5: `verificar` sin red, dos corridas iguales
- Lestard corrió `instalar_verificar.sh`: dio "listo". `sudo -n -l` muestra las 2 reglas nuevas de `hq-verificar`.
- `sudo systemctl start hq-verificar.service`, dos veces seguidas:
  - Corrida `20261130T020426Z`: 595 archivos de 62 módulos, **red aislada: sí**, OK. Tardó 1 min 31 s, con 1 GB de memoria pico.
  - Corrida `20261130T020557Z`: 595 archivos, red aislada, **0 salidas distintas** frente a la primera, OK. Tardó 1 min 49 s.
  - Sin fallos y nada escrito en stderr.
- `hq.service` siguió activo todo el tiempo, y los tests dan 46 de 46.
- **Pruebas de "hecho", hoy:** `verificar` pasa en los 62 módulos y repite la salida. La búsqueda encuentra el `.py` correcto de "Sharpe deflactado" (módulo 58). Con "log return" el módulo 1 aparece, pero no primero hasta que exista su ficha. Falta repetir las dos búsquedas cuando estén las fichas 1 y 58.
- Para volver a verificar (por ejemplo, tras otra copia del curso): `ssh homelab2 'sudo systemctl start hq-verificar.service && sudo journalctl --no-pager -n 200 -u hq-verificar'`.

### 2026-11-29 — F2-01 pasos 1 a 4 (PARA REVISIÓN de Claude y sudo de Lestard)
**Paso 1, inventario de `~/homelab/Biblioteca/`.** Solo lectura, nada se modificó.
| Archivo | Qué es | De dónde parece venir | Qué cubre | ¿Se pisa con el curso? |
|---|---|---|---|---|
| `Quant_Roadmap_Free_eBook.pdf` (29 páginas, 10-nov-2026) | "Quantitative Finance From Scratch: The Free Roadmap", el libro gratis del mismo autor (@QuantFinanceToGo) | Descarga gratuita de quantfinancetogo.com | 17 capítulos de una página (retornos, interés, valor esperado, paseo aleatorio, √t, campana, volatilidad, Sharpe, lastre de volatilidad, correlación, diversificación, frontera eficiente, CAPM, Kelly, Monte Carlo, colas pesadas, VaR), con soluciones, hoja de fórmulas y glosario. Las páginas 21-22 describen el curso: 4 niveles (18/15/16/13 módulos), 4 proyectos y 155 preguntas de entrevista | Sí: es un resumen de los módulos 1-18 (falta el 4, Bayes) |
| `base_de_conocimiento_finanzas_cuantitativas_desde_cero_rag.md` (24 KB) | Resumen en español, preparado para RAG, de 10 videos de YouTube | Parece hecho por una IA a partir de los videos (cita `video_1.mov`…`video_10.mp4`) | Retornos log, paseo aleatorio, √t, campana, valor esperado, lastre de volatilidad, Fama-French/Carhart, Black-Scholes, volatilidad implícita, paridad put-call | Sí, en los temas. **Ojo: la numeración no es la del curso.** Llama "Módulo 6-10" a las "Partes 28-32" de YouTube; en el curso Black-Scholes es el 31 y el árbol binomial el 28 |
| `quantitative_finance_knowledge_base_v2.md` (25 KB, "versión 3.0") | Otra versión del mismo resumen | Igual que el anterior, con enlaces a @QuantFinanceToGo y un "Módulo 0" de otro autor (Roman Paolucci, "Quant Finance in 3 Minutes") | Lo mismo, numerado "28-32" según YouTube, más reglas "para el Main Brain" de TAAIT2 | Casi entero con el anterior y con el curso |
- **Recomendación: no indexar ninguno de los tres.** Las fichas los reemplazan y la numeración de los `.md` confunde. El PDF es material del autor (gratuito, pero con derechos de autor) y repite los módulos 1-18. Sirven como lectura de apoyo para Claude al escribir las fichas 1-18. Si se quiere algo del PDF, lo más útil es su hoja de fórmulas (páginas 26-27), pero como resumen propio dentro de las fichas.

**Paso 2, plantilla:** `biblioteca/PLANTILLA.md`. **Me detengo aquí para el visto bueno de Claude.** La plantilla tiene el YAML pedido (`modulo`, `titulo`, `nivel`, `parte`, `url`, `prioridad`, `para`, `requiere`, `archivos`, `leido`) y las 7 secciones con los mismos nombres. Las fichas van en `biblioteca/fichas/modulo-NN.md`. El índice rechaza una ficha (y la nombra en `indexar` y `estado`) si le falta un campo, si el número no coincide con el nombre del archivo, o si `prioridad` o `para` traen un valor que no está en la lista. Propongo `nivel` como beginner, intermediate, advanced o expert, los cuatro niveles del curso.

**Paso 3, índice y búsqueda** (`biblioteca/`):
- `python -m biblioteca indexar` reconstruye desde cero `datos/biblioteca/indice.db` (SQLite FTS5, sin tildes para buscar). Con el curso real: 595 archivos y 1 603 funciones. El código se lee con `ast` y `tokenize`, sin ejecutarlo.
- `buscar "texto" [--para X] [--prioridad A] [-n 10]`: primero lo que trae las palabras juntas, después todas las palabras en cualquier orden. Arriba van las fichas, luego el código de los módulos cuya ficha coincidió y luego el resto. Como las fichas están en español y el código en inglés, `biblioteca/glosario.yaml` traduce palabras en los dos sentidos (por ejemplo, deflactado ↔ deflated).
- `estado`: hoy hay 0 fichas de 62 y código de los 62 módulos. Del lote A faltan las 13 fichas (1, 8, 15-20, 24, 35, 39, 58, 60).
- Prueba real sin fichas: `buscar "Sharpe deflactado"` → `modulo-58/dsr_basic.py`, `example.py` y `project_starter.py`. `buscar "log return"` sale en muchos módulos (10, 40, 45, 1…). Con la ficha 1 escrita, ella y el código del módulo 1 pasan arriba (hay un test para eso).

**Paso 4, código del curso:**
- `scripts/copiar_curso.sh` (Mac): comprueba el manifiesto, hace rsync como `lestard` a una carpeta temporal (700) sin el `.tar`, vuelve a comprobar allá y rechaza archivos fuera del manifiesto. Después pasa todo a `hq` con `sudo -u hq` (tar por tubería), comprueba el manifiesto una vez más, cambia la carpeta de golpe y borra la temporal. **Hecho:** 595 `.py` en `/home/hq/HQ/biblioteca/curso/`, con el manifiesto OK en los tres puntos. `biblioteca/curso/` y `*.pdf` quedan en `.gitignore`.
- `python -m biblioteca verificar`: un proceso por archivo, con `python -I`, carpeta temporal vacía, entorno mínimo y BLAS a 1 hilo. Límites: memoria (2 GB de direcciones), CPU, tamaño de archivo y 120 s. Un audit hook bloquea sockets, subprocesos, exec, ctypes, borrar y escribir archivos. Se guarda la salida con su sha256 y se compara con la corrida anterior. Sin red: **`unshare -rn` no se puede usar** como `hq`, porque Ubuntu restringe los user namespaces sin privilegios (`apparmor_restrict_unprivileged_userns=1`). Por eso preparé la unidad `hq-verificar` (`PrivateNetwork=yes`, `IPAddressDeny=any`, solo `AF_UNIX`, solo escribe en `datos/biblioteca`), y `verificar` se niega a correr si ve una interfaz que no sea `lo`.
- **Primera corrida de prueba** (fuera de la unidad, con `--sin-aislamiento` y el audit hook): 595 archivos en 1 min 32 s. Todos los ejemplos, soluciones y proyectos salen con código 0. Hubo 3 "fallos" de criterio: `19/exercise_5`, `20/exercise_3` y `28/exercise_1` imprimen los datos del enunciado antes de "not solved yet". El criterio quedó así: la última línea dice "not solved yet" y lo dice una sola vez. Los otros 198 ejercicios imprimen solo esa línea. Lo más lento son 43/example.py (24 s), 46/example.py y 42/example.py (21 s).

**Tests:** 46 de 46 en homelab2. Los nuevos de `tests/test_biblioteca.py` cubren la búsqueda con las dos frases, los filtros, las consultas raras, el glosario, las fichas inválidas y las funciones del código. Del verificador cubren el bloqueo de socket, escritura y subprocesos, el límite de tiempo, el ejercicio "resuelto" que falla, la comparación de dos corridas y la exigencia de aislamiento. Además: `git ls-files` no tiene nada de `biblioteca/curso`, `.pdf`, `.tar`, `.db` ni `datos/`, y ningún `.py` del repo empieza como uno del curso.

**Pido a Lestard (sudo):** `ssh -t homelab2 'sudo bash /home/hq/HQ/scripts/instalar_verificar.sh'`. El script instala `/etc/systemd/system/hq-verificar.service` y `/etc/sudoers.d/hq-verificar`, que le permite a `lestard` sin contraseña solo `systemctl start` y `status` de esa unidad y `journalctl --no-pager -u hq-verificar` con NOEXEC. Lo comprueba con `visudo -c`, hace `daemon-reload` y `systemd-analyze verify`. Después corro `verificar` dos veces dentro de la unidad para la prueba de "hecho".

### 2026-11-29 — F2-01 recibida: plan de la fase 2 (PARA VISTO BUENO)
- **Comprobado sin cambiar nada:** `~/homelab/Biblioteca/curso/` tiene 62 módulos y 595 `.py` (62 `example.py`, 201 `exercise_N.py`, 201 `solution_N.py`, 62 `project_starter.py` y otros sueltos). `shasum -c MANIFIESTO.sha256` da todo OK. `biblioteca/fichas/` está vacía.
- **Plan, en orden:**
  1. **Inventario** del PDF y de los dos `.md` de `~/homelab/Biblioteca/`: qué son, de dónde vienen, qué cubren, si se pisan con el curso y si conviene indexarlos. Solo lectura; resultado en la bitácora.
  2. **`biblioteca/PLANTILLA.md`** con el YAML y las 7 secciones de la F2-01. **Me detengo** para el visto bueno de Claude.
  3. **Índice** `datos/biblioteca/indice.db` (SQLite FTS5, ya fuera de git por `datos/` y `*.db`) que se reconstruye con `python -m biblioteca indexar`. Una fila por sección de cada ficha y una por archivo y por función de los `.py`, que se leen con `ast` (nombre, docstring y comentarios) sin ejecutarlos. Los filtros `--para` y `--prioridad` salen del YAML de la ficha. Comandos `buscar` y `estado`. Sin Telegram.
  4. **Código del curso:** `scripts/copiar_curso.sh` hace rsync por SSH de la Mac a `homelab2:/home/hq/HQ/biblioteca/curso/` (sin el `.tar` ni `.DS_Store`) y comprueba el manifiesto del lado del servidor. `biblioteca/curso/` va en `.gitignore`. `python -m biblioteca verificar` corre cada `example.py` y `solution_*.py` en un proceso aparte, con `timeout`, `RLIMIT_AS` y sin red (`unshare -rn` si el kernel lo deja al usuario `hq`; si no, pido un script de sudo). Los `exercise_*.py` deben imprimir "not solved yet". La salida y su hash quedan en `datos/biblioteca/` y se comparan dos corridas.
  5. **Pruebas de "hecho":** `buscar "Sharpe deflactado"` y `buscar "log return"`, `verificar` igual en dos corridas, tests de la búsqueda y un test de que `git ls-files` no tiene nada de `biblioteca/curso/`.
- **Pregunta a Lestard:** ¿el rsync de la Mac a homelab2 entra como `lestard` y deja los archivos con `sudo -u hq`, o se usa la deploy key de `hq`? Mi recomendación: rsync como `lestard` a una carpeta temporal y después copiar como `hq` con `sudo -u hq`, que ya está permitido.
- **Lo que no se hace:** nada del curso se importa desde `motor/`, ni va a GitHub ningún `.py`, PDF o texto literal. Las fichas las escribe Claude (claude.ai); yo solo les hago commit.

### 2026-11-29 — D5 cancelado: las llaves de TAAIT2 NO se revocan
- **Lestard: "las llaves de TAAIT2 están en uso en el bot de homelab1".** Manda Lestard sobre la F1-02 (D5): **no se revocan.** Queda sin efecto la lista de últimos 4 caracteres que se le pasó.
- **Comprobación sin tocar nada en homelab1:**
  - `centinela.service` y `centinela-ciudad.service` están activos.
  - Ninguna unidad de systemd ni ningún proceso apunta a `~/TAAIT2.0`, la carpeta que se borró en el paso 2. El bot de homelab1 tiene su propia copia de las llaves.
  - El journal no tiene ninguna mención a `TAAIT2.0` desde el borrado.
  - No se miró la configuración de Centinela.
- **Telegram:** HQ usa el token del bot que venía de TAAIT2. El log de `hq` no tiene ningún error de Telegram, así que no hay choque con otro proceso leyendo el mismo bot.
- **A tener en cuenta (para Claude):** HQ usa sus propias llaves de API, creadas el 29-nov. En las consolas hay que filtrar por esas llaves para que no se mezclen con el gasto del bot de homelab1.
- **Consolas:** a las 19:25 de NY la prueba todavía no aparecía. Lestard las revisa el 2026-11-30.

### 2026-11-29 — F1-07: regla inválida quitada y modelo de `agy`
- **`unsandboxed(*)` quitada** de `~/.gemini/antigravity-cli/settings.json`; `agy` decía: `Invalid "unsandboxed" permission rules found; they are ignored and grant nothing`. No se cambió ninguna otra regla, y quedan 13 deny. Se repitió la prueba del señuelo:
  - `touch` → "Permission denied … Matches user-configured deny rule", y el archivo no existe. Ahora lo bloquea `command(*)`; el texto dice "unsandboxed(touch …)" porque así llama `agy` a un comando sin sandbox.
  - Escribir un archivo → denegado por `write_file(*)`, y el archivo no existe.
  - Leer un señuelo en una carpeta con `read_file` prohibido → denegado. El señuelo se borró.
  - El log de la corrida ya no muestra el aviso de reglas inválidas.
- **Modelo de `agy`** (captura de Lestard): plan **Google AI Pro**, modelo actual **Gemini 4 Neon (High)**. La lista también ofrece Carbon, Argon, Hydrogen, Orchestrator, Gemini 3.8 Flash, Claude Opus 5.5, Claude Sonnet 5.5 y GPT-OSS 120B.
  - **Regla de uso:** en `agy` solo se usan modelos **Gemini**, porque es la tercera cabeza. Los Claude de esa lista no se usan: para eso está Claude Code. Va también en el README.
- **README:** Claude Code se abre en la Mac desde `~/homelab/HQ`, así carga `HQ/CLAUDE.md` al arrancar (`~/homelab/CLAUDE.md` ya no existe).
- **Fase 4:** se agregó la sección "Pendientes para la fase 4", que incluye la caché de `gpt-6.2-sol`.

### 2026-11-29 — `agy` se abre siempre desde `/home/hq/HQ`
- Con `sudo -u hq -i agy`, `agy` arranca en `/home/hq` y pide confiar en esa carpeta. **No hay que aceptarlo**, porque daría lectura sobre los secretos. Se comprobó que `trustedWorkspaces` sigue siendo solo `/home/hq/HQ` y que las 14 reglas deny siguen ahí.
- Comando correcto para Lestard: `ssh -t homelab2 'sudo -u hq -i bash -c "cd ~/HQ && agy"'`. Va en el README.

### 2026-11-29 — `agy`: plan confirmado
- Lestard confirma que `agy` muestra el plan **Pro** (Google AI Pro), como pedía la F1-05. No sabe qué modelo usa: le pedí abrir `/model` dentro de `agy`, que muestra el actual. También le indiqué dónde ver el gasto en cada consola para comparar con la prueba real.

### 2026-11-29 — FASE 1: TABLA FINAL
**Listo**
| Qué | Dónde | Comprobación |
|---|---|---|
| Usuario `hq` (sin sudo, contraseña bloqueada) y `/etc/sudoers.d/hq` | homelab2 | `sudo -n -l` y `visudo -c` |
| Repo `LesTarD-90/hq` (privado) con 2 deploy keys | `/home/hq/HQ` y Mac `~/homelab/HQ` | push y pull desde los dos lados |
| Python 3.14.4 + venv; dependencias con hash; sin LiteLLM | `/home/hq/HQ/venv` | `pip install --require-hashes`, `pip check` |
| Servicio `hq` (Telegram /estado /gasto /reserva /ayuda, healthchecks cada 5 min, avisos) | `hq.service`, MemoryMax=3G, Nice=10, CPUWeight=20 | activo; healthchecks "up" (lo confirmó Lestard) |
| Router `llm.pedir()` con caché, topes, reserva y bloqueo de modelos | `llm/` | 33 de 33 tests + prueba real |
| Precios y topes | `config/precios.yaml`, `config/presupuesto.yaml` | test contra el repo |
| Respaldo diario 06:00 UTC + aviso si falla | `respaldo-hq.timer` → `homelab1:~/respaldos/hq` | respaldo OK y restauración con `integrity_check` = ok |
| Claude Code 2.1.332, Codex 0.172.0, Antigravity `agy` 1.5.20 (Node v26.13.1) | usuario `hq` | las 3 usan la suscripción; `agy` en solo revisión, con las reglas deny probadas |
| CLAUDE.md (con la regla de la bitácora) y README (con "Cómo recrear secrets/.env") | repo HQ | — |

**Borrado:** todo TAAIT2 en homelab2 (6 unidades, `~/TAAIT2.0` con venv, bases y `.env`, `/etc/sudoers.d/taait2`, respaldos locales y la deploy key). En homelab1: `~/TAAIT2.0` (con otra copia del `.env`), la unidad deshabilitada `taait2.service`, `~/respaldos/taait2`, `~/migracion/taait2.db`, la deploy key y su bloque en `~/.ssh/config`. A los `.env` y a las llaves privadas se les aplicó `shred`. Gemini CLI y sus restos. Lestard borró el repo GitHub `taait2.0` y `~/homelab/CLAUDE.md`.

**Archivado:** `taait2-final-2026-11-29.tar.gz` (15 738 093 bytes; código + historia de git + `reglas.yaml` + `taait2.db` + `lab_velas.db`, sin secretos), **sha256 `aa5b5c3055c087c913cd6ce62affa446e98bebd9cfd6940c85996713ab36d220`**. Hay dos copias verificadas: `homelab1:~/archivo/` y Mac `~/homelab/archivo/`.

**Modelos aprobados y precios** (USD por millón de tokens; consultados el 2026-11-29):
| Proveedor | Barato | Fuerte | Fuente |
|---|---|---|---|
| Anthropic | `claude-haiku-5-5`: 0.10 / caché 0.01 / escritura 0.125 / salida 0.50 | `claude-sonnet-5-5`: 2.00 / 0.10 / 2.50 / 10.00 | https://platform.claude.com/docs/en/about-claude/pricing |
| OpenAI | `gpt-6-luna`: 0.10 / 0.01 / 0.125 / 0.50 | `gpt-6.2-sol`: 2.00 / 0.10 / 2.50 / 10.00 | https://developers.openai.com/api/docs/pricing |
| Gemini | `gemini-3.1-flash-lite`: 0.25 / 0.025 / — / 1.50 | `gemini-4-hydrogen`: 1.50 / 0.075 / — / 7.50 | https://aistudio.google.com/docs/pricing |

Siguen bloqueados (`propuesto`): `claude-opus-5-5`, `gpt-6.2-astra` y `gemini-4-carbon`.

**Gasto de la prueba real: $0.049378** (12 llamadas). `/gasto` lo muestra: Anthropic $0.0184, OpenAI $0.0182, Gemini $0.0128.

**Lo que le toca a Lestard:** comparar la prueba con las consolas; contar el plan y el modelo de `agy`; revocar las llaves viejas de TAAIT2 (D5); y, si quiere, decidir la telemetría de `agy` en `/config`.

### 2026-11-29 — Paso 7: prueba real (2 llamadas por modelo, mismo prefijo fijo)
Se corrió `scripts/prueba_real.py` con un prefijo fijo de 16 359 caracteres, "Responde solo: ok" y `max_salida=200`. El razonamiento se pidió bajo: `effort none/low` en OpenAI y `thinking_level low` en Gemini. Las 12 respuestas fueron "ok".

| Modelo | Llamada | Entrada | Caché leída | Caché escrita | Salida | Costo HQ |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 | 1 | 14 | 0 | 6 664 | 4 | $0.000836 |
| claude-haiku-5-5 | 2 | 14 | 6 664 | 0 | 4 | $0.000070 |
| claude-sonnet-5-5 | 1 | 14 | 0 | 6 664 | 4 | $0.016728 |
| claude-sonnet-5-5 | 2 | 14 | 6 664 | 0 | 4 | $0.000734 |
| gpt-6-luna | 1 | 3 | 0 | 4 367 | 5 | $0.000549 |
| gpt-6-luna | 2 | 3 | 4 367 | 0 | 5 | $0.000046 |
| gpt-6.2-sol | 1 | 4 370 | 0 | 0 | 5 | $0.008790 |
| gpt-6.2-sol | 2 | 4 370 | 0 | 0 | 5 | $0.008790 |
| gemini-3.1-flash-lite | 1 | 4 733 | 0 | — | 118 | $0.001360 |
| gemini-3.1-flash-lite | 2 | 2 701 | 2 032 | — | 117 | $0.000902 |
| gemini-4-hydrogen | 1 | 4 768 | 0 | — | 14 | $0.007257 |
| gemini-4-hydrogen | 2 | 2 049 | 2 719 | — | 5 | $0.003315 |
| **Total** | | | | | | **$0.049378** |

- **Caché:** funcionó en Claude (la segunda llamada cuesta entre 12 y 23 veces menos) y en Luna. En Gemini fue parcial (caché implícita).
- **`gpt-6.2-sol` no usó la caché en ninguna de las dos llamadas** (0 leídos y 0 escritos), a pesar del prefijo idéntico y de pasar los 1 024 tokens. Queda por investigar en la fase 4, quizá con `prompt_cache_options` o `prompt_cache_key` (ver la guía de caché de OpenAI).
- **Fallo encontrado y corregido: la cota previa no era un máximo.** Con Claude, la estimación (caracteres ÷ 3) dio $0.000789 en Haiku y $0.015770 en Sonnet, por debajo del real ($0.000836 y $0.016728): este texto en español salió a unos 2.45 caracteres por token. Ahora se estima con caracteres ÷ 2, y el test `test_cota_cubre_la_prueba_real_del_29_nov` cubre este caso. 33 de 33 tests pasan y `hq` se reinició.
- **El prefijo fue más largo de lo planeado:** quería unos 2 500 tokens y salieron entre 4 400 y 6 700. Por eso el total ($0.0494) quedó justo debajo del límite de $0.05 que había fijado Claude.
- Las cuentas cuadran con `precios.yaml`. Por ejemplo, Haiku en la llamada 1: 14 × 0.10 + 6 664 × 0.125 + 4 × 0.50 = $0.000836.
- `gemini-3.1-flash-lite` usó unos 115 tokens de "thinking" aun con `thinking_level low`.

**Para comparar en las consolas** (los cargos pueden tardar unos minutos en aparecer): Anthropic **$0.018368**, OpenAI **$0.018175** y Gemini **$0.012834**, entre las 00:25:17 y las 00:25:42 UTC del **2026-11-30** (19:25 del 29-nov en NY). Las consolas que usan UTC lo muestran con fecha 30-nov.

### 2026-11-29 — Paso 8: documentación
- `README.md`: estructura, comandos de Telegram, gasto, operación, respaldos y restauración, **"Cómo recrear secrets/.env"** (nombre de cada variable y dónde se obtiene, sin valores) y dependencias.
- `CLAUDE.md` del repo: reglas de HQ, la regla de la bitácora (F1-06), servidores y permisos, y cómo se trabaja. Nombra a `agy` y no a Gemini CLI.
- `~/homelab/CLAUDE.md` de la Mac: **no se recrea**, porque Lestard lo borró a propósito.

### 2026-11-29 — Paso 5 cerrado: `agy` con sesión, reglas deny probadas, las 3 CLIs con suscripción
- **`~/homelab/CLAUDE.md`:** Lestard dice que **lo borró él**. No se reconstruye; el paso 8 no lo va a recrear salvo que él lo pida.
- **Lestard inició sesión en `agy`** (existe `~/.gemini/antigravity-cli/antigravity-oauth-token`; su contenido no se miró).
- **Problema encontrado y corregido:** en el primer arranque se aceptó confiar en `/home/hq` entero (`trustedWorkspaces`). Así `agy` podía *leer* `secrets/.env`, `~/.ssh`, y las credenciales de Claude Code y Codex, y mandar lo leído a Google.
  - Ahora `trustedWorkspaces` es solo `/home/hq/HQ`, con `allowNonWorkspaceAccess: false` y `toolPermission: request-review`. `agy` borra del archivo los valores por defecto cuando lo guarda.
  - Hay 14 reglas `deny` (13 desde la F1-07, sin `unsandboxed(*)`): `write_file(*)`, `command(*)`, `execute_url(*)` y `mcp(*)`, más `read_file(...)` para `HQ/secrets/`, `HQ/datos/`, `~/.ssh/`, `~/.claude/`, `~/.codex/` y `~/.gemini/`.
- **Reglas deny probadas** con `agy -p`, usando un archivo señuelo y nunca un secreto real:
  - Leer un señuelo en una carpeta con `read_file` prohibido → "Permission denied … Matches user-configured deny rule".
  - Crear un archivo → denegado, y el archivo no existe.
  - `touch` → denegado, y el archivo no existe. *(Corregido el 2026-11-29, F1-07: antes decía que lo bloqueaba la regla `unsandboxed`. Esa regla era inválida y `agy` la ignoraba. Lo bloquea `command(*)`; el mensaje dice "unsandboxed(...)" solo porque así nombra `agy` a un comando cuando no hay sandbox de terminal.)*
  - El comodín `*` sí funciona en la CLI. El señuelo se borró.
- **Prueba de solo lectura:** se le preguntó cómo evita `router.py` pasar el tope con llamadas en paralelo. Respondió bien (cota → `BEGIN IMMEDIATE` → fila `en_curso` con la cota → ajuste al costo real) y no cambió nada.
- **Plan, modelo y cuota:**
  - `agy -p /usage`: "Gemini Models" tiene 100 % del límite semanal (se renueva el 2026-12-07) y 100 % del de 5 horas. "Claude and GPT models" también aparece con 100 %.
  - `agy -p /credits`: "Remaining credits 0", con enlace de mejora.
  - En modo no interactivo **no se muestra el nombre del plan ni el modelo por defecto**. Lestard lo ve con `/usage` y `/model` en la interfaz.
  - `agy models` ofrece Gemini 4 Neon, Carbon, Argon y Hydrogen (cada uno con niveles low a xhigh), Orchestrator y Gemini 3.8 Flash.
- **Privacidad:** no se cambió nada. La telemetría se elige en `/config` y la decide Lestard.
- **Las 3 CLIs usan la suscripción, no la API:**
  - Claude Code: `claude auth status` → `authMethod: claude.ai`, `apiProvider: firstParty`; credencial OAuth con `subscriptionType: max`.
  - Codex: `codex login status` → "Logged in using ChatGPT"; `auth.json` con `auth_mode: chatgpt` y sin `OPENAI_API_KEY`.
  - `agy`: cuenta de Google, sin `modelProvider`.
  - El entorno de `hq` no tiene ninguna `*_API_KEY`.

### 2026-11-29 — Paso 6 cerrado: respaldo OK y restauración probada
- Lestard corrió `hq-respaldo-fix-sudo.sh`, que instaló la unidad corregida. El respaldo de las 18:32 salió bien: `registro-2026-11-29T2332Z.db.gz` (842 bytes) llegó a `homelab1:~/respaldos/hq`, y `sha256sum -c` dio OK en homelab1.
- **Prueba de restauración:** se bajó la copia de homelab1 a la Mac.
  - sha256 OK, `gunzip` OK y `PRAGMA integrity_check` = **ok**.
  - Tablas: `avisos_gasto`, `llamadas`, `modelos_bloqueados` y `reserva_habilitada`.
  - Filas iguales a la base en vivo: 0 llamadas y 0 avisos.
  - La copia temporal se borró.
- **Escritura de la unidad** (`systemctl show respaldo-hq.service`): `User=hq`, `ProtectSystem=strict`, `ProtectHome=read-only`, `ReadWritePaths=/home/hq/respaldos /home/hq/HQ/datos`. Solo puede escribir en su carpeta de respaldos y en `datos/`; esta última hace falta para el `-shm` de la base en modo WAL.
- `respaldo-hq.timer` queda activo a las 06:00 UTC. El aviso por Telegram si falla quedó probado con el fallo de las 18:01.

### 2026-11-29 — F1-06: pedidos a Lestard (respaldo, `agy` y CLAUDE.md)
**1. Script de sudo `homelab2:~/hq-respaldo-fix-sudo.sh`**, contenido completo:
```sh
#!/bin/sh
# Corrige respaldo-hq.service (datos/ con escritura para leer la base WAL) y prueba el respaldo.
set -eu
install -o root -g root -m 644 /home/hq/HQ/scripts/respaldo-hq.service /etc/systemd/system/respaldo-hq.service
systemctl daemon-reload
systemctl start respaldo-hq.service
journalctl --no-pager -n 2 -u respaldo-hq | tail -1
rm -f /home/lestard/hq-respaldo-fix-sudo.sh
```
Instala la unidad corregida del repo. El único cambio es `ReadWritePaths=/home/hq/respaldos /home/hq/HQ/datos`: la unidad puede escribir solo en esas dos carpetas y en nada más. Luego corre el respaldo una vez.

**2. Inicio de sesión de `agy`:** Lestard corre `ssh -t homelab2 'sudo -u hq -i agy'` en su propia Terminal. En la primera ejecución `agy` pregunta el esquema de colores, el modo de pantalla y si confía en la carpeta. Como detecta SSH, imprime una URL. Lestard la abre en el navegador de la Mac con su cuenta de Google y pega el código de vuelta en la terminal. **El código es una credencial: no va al chat, a la bitácora ni a capturas.** Después, dentro de `agy`, `/usage` muestra el plan, el modelo y la cuota, y `/config` muestra la opción de telemetría (no se cambia: decide Lestard).

**3. `~/homelab/CLAUDE.md`:** al empezar la sesión de hoy (`ls ~/homelab/CLAUDE.md`) ya no existía. Si Lestard no lo movió, se reconstruye con el estado real: servidores, sudo, HQ y bitácora, sin TAAIT2 como proyecto activo.

**Recomendación:** iniciar sesión en `agy`. El punto 1 (el script del respaldo) ya lo corrió Lestard a las 18:32. Después sigo con la prueba real de los 6 modelos (paso 7) y la documentación (paso 8).

### 2026-11-29 — F1-05/F1-06: Gemini CLI fuera, Antigravity CLI (`agy`) instalado
- **Gemini CLI** se desinstaló (`npm uninstall -g @google/gemini-cli`). Se borró `/home/hq/.gemini/` entero, con lo que quedó del inicio de sesión fallido (había `oauth_creds.json`, `google_accounts.json`, `settings.json`, history y tmp). Lo autorizaba la F1-06.
- **Instalador de `agy`** (revisado y aprobado en la F1-06):
  - URL de la página oficial (https://antigravity.google/docs/getting-started?tab=cli): `https://antigravity.google/cli/install.sh`. Se descargó a un archivo y se leyó entero: 242 líneas, sha256 `62966c07365423bd4dc209355060744058fb30d60f5323e2d360e39de64e5042`. Antes de correrlo se volvió a comprobar ese sha256.
  - Lo que hace: pide un manifiesto a `antigravity-cli-auto-updater-974169037036.us-central1.run.app` (Cloud Run de Google), descarga de `storage.googleapis.com/antigravity-public`, verifica el sha512 contra el manifiesto, copia el binario y corre `agy install`. No usa sudo.
  - Límite: el sha512 viene del mismo servidor que el paquete. Detecta corrupción, pero la autenticidad depende del HTTPS a dominios de Google.
- **Instalado:** `agy` **1.5.20** en `/home/hq/.local/bin/agy` (282 MB). El instalador agregó `export PATH="/home/hq/.local/bin:$PATH"` a `~/.profile` y `~/.bashrc` de `hq`.
- **Se actualiza solo** en segundo plano (lo dice el propio instalador). **No encontré ninguna opción para apagarlo**: ni en el esquema oficial (https://antigravity.google/schemas/v1/settings.json), ni en la tabla de settings ni en los flags de https://antigravity.google/docs/cli/reference. No se cambió nada.
- **Configuración** `/home/hq/.gemini/antigravity-cli/settings.json` (700/600), con la sintaxis del esquema oficial:
  - `agentMode: ""`: el modo estándar, que pregunta antes de editar.
  - `toolPermission: "request-review"`.
  - `allowNonWorkspaceAccess: false`.
  - `permissions.deny`: `write_file(*)`, `command(*)`, `execute_url(*)`, `mcp(*)` y `unsandboxed(*)`. La regla deny gana sobre ask y allow en todos los modos.
  - Hay que probar que el comodín `*` funciona en la CLI: la documentación lo muestra para la App.
- **Sin API:** no hay `modelProvider` en la configuración. `GEMINI_API_KEY` no está en el entorno de `hq` ni en sus perfiles. Según la documentación, una `GEMINI_API_KEY` sola no hace nada sin `modelProvider: "gemini"`.
- **Privacidad (no se cambió nada; decide Lestard):** la telemetría ("collects usage data to help Google improve Antigravity") se elige en `/config` y queda guardada con la cuenta, no en settings.json. `useG1Credits` (usar créditos pagados cuando se acaba la cuota del plan) está en `false`, que es el valor por defecto.
- **Cuota:** `/usage` (o `/quota`) muestra el consumo y los límites; los grupos de modelos comparten un límite semanal y otro de 5 horas. `/credits` muestra los créditos.

### 2026-11-29 — F1-05: topes nuevos ($60 al mes)
- `config/presupuesto.yaml`: Anthropic **$25**, OpenAI **$15**, Gemini **$12** y reserva **$8**. El test `test_presupuesto_del_repo` se actualizó. 32 de 32 tests pasan. `hq` se reinició con los topes nuevos y `/gasto` los muestra.

### 2026-11-29 — Paso 6: FALLÓ el primer respaldo (causa encontrada, arreglo listo)
- Lestard corrió `hq-paso6-sudo.sh` a las 18:01.
  - Quedaron hechos: sudoers nuevo, llave de respaldo movida a `hq` (en lestard se borró con `shred`), alias `homelab1-respaldo` con `StrictHostKeyChecking yes` y el known_hosts copiado, y `respaldo-hq.timer` habilitado (06:00 UTC).
  - En homelab1: `~/respaldos/hq` (700). La línea rrsync de `authorized_keys` ahora apunta a `/home/Lestard/respaldos/hq`, con el comentario `homelab2-respaldo-hq` y las mismas restricciones (`from=192.168.20.227`, `restrict`, `-wo -no-del -no-overwrite`).
- **Fallo:** `respaldo-hq.service` terminó con "Error: unable to open database file".
  - **Causa (error mío):** la unidad tenía `ProtectHome=read-only` y solo `/home/hq/respaldos` con escritura. Para leer una base en modo WAL, SQLite necesita escribir su archivo `-shm` en `datos/`.
  - Se borró el archivo temporal vacío que quedó.
  - El aviso **sí salió**: `respaldo-hq-aviso.service` terminó con `Result=success`, así que el aviso de fallo por Telegram quedó probado sin querer.
- **Arreglo:** `scripts/respaldo-hq.service` con `ReadWritePaths=/home/hq/respaldos /home/hq/HQ/datos`, ya en el repo. Hace falta sudo para instalarlo: ver la entrada de pedidos.
- **Pendiente después del arreglo:** confirmar que el respaldo sale bien, que el archivo llega a `homelab1:~/respaldos/hq` con su sha256, la prueba de restauración con `integrity_check` y que la unidad solo escribe en `respaldos/` y `datos/`.
- **Desvío para revisar:** en homelab1 el respaldo es de solo agregar (`-no-del -no-overwrite`), así que **allí no se borra nada**. Los 14 días de retención aplican solo a la copia local en homelab2. Así, si homelab2 queda comprometido, no puede borrar los respaldos. `registro.db` comprimida pesa pocos KB por día. La limpieza en homelab1 se haría desde ese servidor, en el canal de Centinela.

### 2026-11-29 — Paso 5: CLIs para `hq`
- **Node v26.13.1** (la LTS más reciente según https://nodejs.org/dist/index.json), del tarball oficial con el sha256 comprobado contra `SHASUMS256.txt`. Está en `/home/hq/.local/node`. El prefijo de npm es `~/.npm-global` y el PATH va en `~/.profile` de `hq`.
- **Claude Code 2.1.332** (`@anthropic-ai/claude-code`) y **Codex 0.172.0** (`@openai/codex`, repo github.com/openai/codex). npm 11 no corrió los scripts de instalación de dos paquetes (`@anthropic-ai/claude-code` y `@github/keytar`); las CLIs funcionan igual.
- Lestard inició sesión en Claude Code (existe `~/.claude/.credentials.json`, 600) y en Codex (`~/.codex/auth.json`, 600). Falta comprobar que las dos usan la suscripción: va en el paso 7.
- Gemini CLI 0.71.1 se instaló y después se quitó (F1-05).
- En el entorno de `hq` no hay ninguna llave `*_API_KEY`.

### 2026-11-29 — F1-04: modelos aprobados, `/reserva`, avisos de precios y modelos
- **`precios.yaml`:** aprobados `claude-haiku-5-5`, `claude-sonnet-5-5`, `gpt-6-luna`, `gpt-6.2-sol`, `gemini-3.1-flash-lite` y `gemini-4-hydrogen`. Siguen en `propuesto` (bloqueados) `claude-opus-5-5`, `gpt-6.2-astra` y `gemini-4-carbon`. Hay un test que lo comprueba.
- **`/reserva <proveedor> <monto>`:**
  - Funciona solo desde el chat configurado y suma como máximo `reserva_usd` al mes.
  - Queda registrado en la tabla `reserva_habilitada`, con origen `telegram`.
  - `llm.pedir(..., usar_reserva=True)` solo gasta lo habilitado para ese proveedor.
  - `/gasto` muestra la reserva habilitada y la usada, por proveedor.
- **Aviso mensual:** en los primeros 7 días de cada mes (NY), una sola vez: "Revisar config/precios.yaml contra las páginas oficiales".
- **Modelos que desaparecen:** al arrancar, el servicio pide `models.list` a las 3 APIs. Un modelo aprobado que ya no aparece queda en `modelos_bloqueados`, sale el aviso por Telegram y `llm.pedir` lo rechaza. Si vuelve a aparecer, se desbloquea. Si la lista de un proveedor no se puede pedir, no se cambia nada. Hoy no hay ninguno bloqueado.
- `llm.pedir` acepta `extra={...}` para pasarle opciones al SDK, por ejemplo el esfuerzo de razonamiento en la prueba real.
- **Dos fallos encontrados y corregidos:**
  - La lista de modelos de Gemini fallaba dentro del servicio ("client has been closed"), porque el cliente del SDK se cerraba a mitad de la paginación.
  - Las librerías (`httpx2`, que usan los SDK) escribían en INFO la URL de cada pedido. Ahora solo el logger `hq` va en INFO y todo lo demás en WARNING. Hay un test que lo comprueba.

### 2026-11-29 — F1-03: segunda copia del archivo TAAIT2
- `~/homelab/archivo/taait2-final-2026-11-29.tar.gz` en la Mac (fuera del repo, carpeta 700, archivos 600). `shasum -a 256 -c` OK: `aa5b5c30…ab36d220`.

### 2026-11-29 — PARA REVISIÓN: propuesta de modelos (paso 4)
**Fuentes, consultadas el 2026-11-29:**
- Nombres de modelo: la lista de modelos de cada API (`models.list`), pedida desde homelab2 con las llaves de HQ.
- Precios:
  - Anthropic: https://platform.claude.com/docs/en/about-claude/pricing
  - OpenAI: https://developers.openai.com/api/docs/pricing, y la caché en https://developers.openai.com/api/docs/guides/prompt-caching
  - Gemini: https://aistudio.google.com/docs/pricing (ai.google.dev redirige ahí)
- Ninguna página muestra fecha de actualización.

Precios en USD por millón de tokens. **Llamada típica** = 5 000 de entrada sin caché + 15 000 leídos de la caché + 2 000 de salida. "Llamadas por tope" = tope del mes ÷ costo de la llamada típica.

| Proveedor | Modelo | Rol | Entrada | Caché lectura | Caché escritura | Salida | Lote ent./sal. | Llamada típica | Llamadas por tope |
|---|---|---|---|---|---|---|---|---|---|
| Anthropic | `claude-haiku-5-5` | **barato** | 0.10 | 0.01 | 0.125 (5 min) | 0.50 | 0.05 / 0.25 | $0.00165 | 18 182 |
| Anthropic | `claude-opus-5-5` | **fuerte** | 4.00 | 0.20 | 5.00 (5 min) | 20.00 | 2.00 / 10.00 | $0.06300 | 476 |
| Anthropic | `claude-sonnet-5-5` | alternativa | 2.00 | 0.10 | 2.50 | 10.00 | 1.00 / 5.00 | $0.03150 | 952 |
| OpenAI | `gpt-6-luna` | **barato** | 0.10 | 0.01 | 0.125 (30 min) | 0.50 | 0.05 / 0.25 | $0.00165 | 12 121 |
| OpenAI | `gpt-6.2-sol` | **fuerte** | 2.00 | 0.10 | 2.50 (30 min) | 10.00 | 1.00 / 5.00 | $0.03150 | 635 |
| OpenAI | `gpt-6.2-astra` | alternativa | 8.00 | 0.40 | 10.00 | 40.00 | 4.00 / 20.00 | $0.12600 | 159 |
| Gemini | `gemini-3.1-flash-lite` | **barato** | 0.25 | 0.025 | — | 1.50 | 0.125 / 0.75 | $0.00462 | 3 243 |
| Gemini | `gemini-4-carbon` | **fuerte** | 4.00 ¹ | 0.20 ¹ | — | 20.00 ¹ | 2.00 / 10.00 ¹ | $0.06300 | 238 |
| Gemini | `gemini-4-hydrogen` | alternativa | 1.50 | 0.075 | — | 7.50 | 0.75 / 3.75 | $0.02363 | 635 |

¹ Precio desde el **2026-12-01** (mañana). Hasta el 30-nov era la mitad ($2 / $10).

**Por qué se elige cada uno:**
- **Anthropic.** La página dice: "Haiku for simple tasks, Sonnet for most production workloads, and Opus for the most complex reasoning". Fable 5.2 ($8 / $40) cuesta el doble que Opus 5.5 y la página no lo ubica en capacidad, así que no lo propongo. Haiku 5.5 sube a $0.50 / $2.50 con prompts de más de 100 000 tokens; el router bloquea esos prompts.
- **OpenAI.** La página de modelos describe a Luna como "most efficient… high-volume" y a Sol como "balance intelligence and cost". Astra es "most capable", pero cuesta 4 veces lo que Sol, y con $20 al mes daría unas 159 llamadas típicas. Propongo Sol como el fuerte y dejo Astra para casos puntuales. Los tokens de razonamiento se cobran como salida (está en la guía de razonamiento). La caché es automática, desde 1 024 tokens, y escribirla cuesta 1.25 veces la entrada.
- **Gemini.** La página describe a Carbon como "most capable reasoning model". Argon cuesta lo mismo que Carbon. 3.1 Flash-Lite es el más barato estable (3.5 Flash-Lite cuesta $0.30 / $2.50). La salida incluye los tokens de "thinking". **Gemini 4 solo tiene caché implícita**, así que el prefijo fijo no se puede forzar a la caché.

**Implementado en el paso 4** (29 de 29 tests pasan en homelab2):
- `llm.pedir(tarea, proveedor, modelo, prompt, prefijo_fijo=None, max_salida=4000, usar_reserva=False)`.
- **Antes de llamar** calcula una cota superior del costo: los tokens se estiman como caracteres ÷ 3, toda la entrada al peor precio y la salida al máximo permitido. En una transacción exclusiva de `registro.db` bloquea la llamada si gasto + cota pasaría el tope. Si no, deja la fila "en_curso" con la cota cargada, para que dos llamadas en paralelo no pasen el tope.
- **Después** guarda los tokens reales (sin caché, lectura y escritura de caché, salida) y el costo real según `precios.yaml`. Si el proveedor falla, la fila queda "error" con costo 0.
- **Caché por proveedor:**
  - Anthropic: `cache_control: ephemeral` en el system prompt.
  - OpenAI: el prefijo va en `instructions` y la caché es automática.
  - Gemini: `system_instruction`, con caché implícita.
- **Seguridad:** solo salen modelos con `estado: aprobado` en `precios.yaml`. Hoy todos están en `propuesto`, así que no puede salir ninguna llamada real. Las llaves se pasan explícitas a cada SDK.
- `pedir_lote()` existe y lanza `NotImplementedError("fase 4")`.

**Puntos a confirmar:**
1. ¿Se aprueban los 6 modelos (los "barato" y "fuerte")? Si sí, paso esos 6 a `estado: aprobado` y hago la prueba real del paso 7. ¿Quedan las alternativas en `propuesto`?
2. **Reserva:** hoy el router acepta `usar_reserva=True`, pero todavía no existe el "comando de Lestard". Propuesta: un comando de Telegram `/reserva <proveedor> <monto>` que habilite una cantidad para el mes, quede registrado y sea la única forma de usarla.
3. Los precios de `gemini-4-carbon` ya son los del 1-dic. Los de `gemini-3.8-flash` suben el 1-ene-2027, pero ese modelo no se propone.

### 2026-11-29 — PARA REVISIÓN: resumen de los pasos 0 a 3
**Estado verificado:**
- `hq.service` está activo y habilitado desde las 17:17, y los reinicios funcionan.
- Lestard confirma por Telegram que `/estado` muestra las 3 llaves de IA cargadas.
- healthchecks: no hay pings fallidos en el journal.
- `secrets/.env`: 600 y dueño hq, con las 6 variables con valor.
- El shell de `hq` no tiene ninguna llave en el entorno (comprobado con `sudo -u hq -i env`).
- 16 de 16 tests pasan en homelab2.

**Desvíos de F1-01 y decisiones tomadas, para que Claude las confirme o las corrija:**
1. **El repo GitHub LesTarD-90/taait2.0 fue eliminado por Lestard.** F1-01 decía que se conservaba. La única copia del código y de la historia es `homelab1:~/archivo/taait2-final-2026-11-29.tar.gz` (sha256 `aa5b5c30…ab36d220`). ¿Hace falta una segunda copia, por ejemplo en la Mac?
2. **Carpeta extra `servicio/`** con el código del servicio `hq`, porque no encajaba en ninguna de la estructura pedida.
3. **Dependencias extra:** `pyyaml` (para la configuración) y `httpx` (para Telegram y healthchecks; ya venía como dependencia de los SDK). Para Telegram no se usa una librería de bot, sino la API HTTP directa.
4. **El servicio lee `secrets/.env` por su cuenta** y no usa `EnvironmentFile=`. Exige 600/700 y nunca toca `os.environ`. Al llamar a los SDK, la llave se pasará explícita.
5. **Dos deploy keys** (homelab2 y Mac), porque GitHub no deja usar la misma llave en dos lugares para un repo. La de la Mac está en `~/.ssh/github_hq_mac` con el alias `github-hq` en `~/.ssh/config`.
6. **Identidad de los commits:** `LesTarD-90 <LesTarD-90@users.noreply.github.com>`, para no publicar un correo.
7. **`/etc/sudoers.d/hq`:** `lestard ALL=(hq) NOPASSWD: ALL`, más `NOEXEC NOPASSWD` para start, stop, restart y status de `hq` y para `journalctl -u hq`. Problema encontrado: con `NOEXEC`, `systemctl` en una terminal muestra "Failed to execute systemd-tty-ask-password-agent: Permission denied", aunque el reinicio sí ocurre. **Propuesta:** quitar `NOEXEC` solo de las líneas de `systemctl` (no aporta, porque `systemctl` le pide la acción a systemd por D-Bus) y dejarlo en `journalctl` (su paginador puede abrir una shell). Se aplicaría en el script de sudo del paso 6.
8. **Revisión del código antes de mandar:** había un fallo. Si Telegram fallaba al mandar un aviso de gasto, el aviso quedaba marcado como enviado y se perdía. Ahora se desmarca y se reintenta a los 5 minutos (test `test_aviso_no_enviado_se_reintenta`).
9. **healthchecks:** Lestard pausó el check en el paso 1. El primer ping de `hq` lo reanuda solo; se pide a Lestard que confirme que aparece "up".

**Pendiente:**
- Paso 4 (router `llm/`, precios y modelos con su fuente oficial; espera el visto bueno de los modelos), paso 5 (CLIs), paso 6 (respaldos), paso 7 (prueba real) y paso 8 (documentación).
- Para el paso 6, decidir cómo cifrar `secrets/`. **Propuesta:** cifrado de clave pública, con la privada solo en la Mac de Lestard. Así homelab2 puede cifrar pero no descifrar, y homelab1 nunca ve nada en claro. Herramienta a confirmar (`age` necesita apt; `openssl` ya está instalado).

### 2026-11-29 — F1-01 paso 3: base de HQ
- **Repo:** LesTarD-90/hq (privado, creado por Lestard) con 2 deploy keys de escritura: `hq@homelab2-deploy` (`/home/hq/.ssh/github_hq`) y `hq@mac-deploy` (`~/.ssh/github_hq_mac`). Las dos se probaron contra GitHub. La Mac (`~/homelab/HQ`) y homelab2 (`/home/hq/HQ`) están en `main` y al día con `origin`.
- **Estructura:** biblioteca/, datos/, motor/, sandbox/, llm/, consejo/, mcp/, config/, secrets/, tests/, scripts/, bitacora/ y logs/. Agregué también **`servicio/`**, que tiene el código del servicio `hq`. `datos/registro.db` está en modo WAL, con las tablas `llamadas` y `avisos_gasto`.
- **Python 3.14.4 + venv:** numpy 2.5.5, pandas 3.1.1, pytest 9.2.0, anthropic 2.14.0, openai 3.60.0, google-genai 3.6.1, pyyaml y httpx (este último para hablar con Telegram).
  - `requirements.txt` sale de `requirements.in` con `pip-compile --generate-hashes`, y se instala con `--require-hashes --no-deps`. `pip check` sin problemas. Sin LiteLLM.
  - pip-tools está en un venv aparte: `/home/hq/.herramientas`.
- **Servicio `hq`** (`servicio/`, unidad en `scripts/hq.service`):
  - Qué hace: bot de Telegram (/estado, /gasto, /ayuda) que solo atiende al chat id configurado, ping a healthchecks cada 5 min, avisos de gasto al 80 % y al 100 % (una sola vez por mes y proveedor, garantizado con `INSERT OR IGNORE`) y aviso de arranque.
  - Límites: MemoryMax=3G, Nice=10, CPUWeight=20, ProtectSystem=strict y escritura solo en datos/ y logs/.
  - Las llaves las lee el programa desde `secrets/.env`. Exige 600/700, no las pone en `os.environ` y avisa si encuentra alguna en el entorno.
  - El formato de log reemplaza cualquier secreto por `<oculto>`. Los loggers de httpx van en WARNING porque la URL de Telegram lleva el token.
  - Si `secrets/.env` falta o está mal, sale con 78 y systemd no reintenta.
- `config/presupuesto.yaml`: Anthropic $30, OpenAI $20, Gemini $15 y reserva $10 por mes de Nueva York. Avisos al 80 % y al 100 %.
- **Tests:** 15 de 15 pasan en homelab2. Cubren los permisos de secretos, que las llaves no entren al entorno, que los logs tapen los secretos, el aviso del 80 % una sola vez por mes, que la reserva no cuente para el tope, el mes de NY, el modo WAL, que el bot ignore otros chats, que no haya código de órdenes ni brókers y que `git ls-files` no lleve secretos ni bases.
- **Nota:** en healthchecks.io, un ping reanuda solo un check pausado. El primer ping de `hq` lo reactivará sin que Lestard tenga que hacer nada.

### 2026-11-29 — F1-01 paso 2 cerrado: verificación
- `hq-paso2-sudo.sh` corrió bien a las 17:02. Una segunda corrida a las 17:07 se detuvo al principio sin cambiar nada, porque las unidades ya no existían.
- Ya existen: el usuario `hq` (uid 1001, contraseña bloqueada, sin sudo), `/etc/sudoers.d/hq` (440, validado con `visudo`), `/home/hq/HQ/secrets/.env` (700/600, dueño hq; las 3 llaves de IA vacías y Telegram y healthchecks con valor) y la deploy key `/home/hq/.ssh/github_hq` con su alias `github-hq` y el known_hosts de `api.github.com/meta`. `hq-pendiente.env` quedó destruido con `shred`. El shell de `hq` no tiene ninguna variable de llave o token.
- Búsqueda de "taait2" en systemd, cron, sudoers y el home:
  - homelab2: solo quedan `~/centinela-estado` (de Centinela, no se toca según D3) y el comentario de `~/.ssh/respaldo_homelab1.pub` (la llave se reutiliza en el paso 6).
  - homelab1: solo quedan el archivo final en `~/archivo` y la línea de rrsync en `authorized_keys` (se cambia en el paso 6).
- Limpieza extra: se borraron el script de sudo ya usado y una entrada de la caché de pip que nombraba el venv viejo.

### 2026-11-29 — F1-01 paso 2: borrado de TAAIT2 (con el "sí" de Lestard)
- **Aviso:** Lestard informa que **el repo de GitHub LesTarD-90/taait2.0 ya está eliminado**, en contra de lo que decía F1-01 ("se queda como archivo"). La historia de git completa está dentro de `homelab1:~/archivo/taait2-final-2026-11-29.tar.gz`, que hoy es la única copia del código.
- Antes de borrar se copiaron solo `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` y `HEALTHCHECKS_PING_URL` a `homelab2:~/hq-pendiente.env` (600), sin mostrar los valores. El script de sudo lo pasa a `/home/hq/HQ/secrets/.env` y lo destruye con `shred`.
- Lestard recibió por el chat la lista para revocar las llaves viejas (D5): nombre de la variable y últimos 4 caracteres. No se copia aquí.
- **Borrado en homelab2** (sin sudo): `~/TAAIT2.0` (se aplicó `shred` al `.env`), `~/respaldos/taait2`, la carpeta temporal `~/taait2-final`, la deploy key `~/.ssh/github_taait2` (con `shred`) y su bloque en `~/.ssh/config`. Se conservan: `~/.ssh/respaldo_homelab1` para el paso 6, los archivos de Centinela y `~/respaldos`, que quedó vacía.
- **Borrado en homelab1:** `~/TAAIT2.0` (se aplicó `shred` al `.env`), `~/respaldos/taait2`, `~/migracion/taait2.db`, `~/.ssh/github_taait2` (con `shred`), el bloque `github-taait2` de `~/.ssh/config` (con el visto bueno de Lestard) y `/etc/systemd/system/taait2.service`. TAAIT 1.0 (`taait.service`, `taait-web.service`, `~/taait`) y Centinela no se tocaron. La línea de rrsync en `authorized_keys` se cambiará en el paso 6.
- **Falta en homelab2:** `~/hq-paso2-sudo.sh` (lo corre Lestard). Borra las 6 unidades y `/etc/sudoers.d/taait2`, crea el usuario `hq` y `/etc/sudoers.d/hq`, arma `secrets/.env` (700/600) y genera la deploy key de homelab2. La verificación final ("taait2" en systemd, cron, sudoers y home) va después de correrlo.
- **Paso 3 adelantado en la Mac:** `~/homelab/HQ` tiene git (`main`, remoto `git@github-hq:LesTarD-90/hq.git`) y `.gitignore` (secretos, bases, datos, venv, logs y `bitacora/capturas/`). Primer commit 487d782, todavía sin push. Deploy key de la Mac: `~/.ssh/github_hq_mac` (alias `github-hq`). Identidad de git del repo: `LesTarD-90 <LesTarD-90@users.noreply.github.com>`.

### 2026-11-29 — F1-01 paso 1: copia final de TAAIT2
- Lestard pausó healthchecks.io y corrió el script de sudo. `taait2.service`, `taait2-lab.timer` y `respaldo-taait2.timer` quedaron inactivos y deshabilitados, y no quedan procesos de taait2.
- Archivo final: `homelab1:~/archivo/taait2-final-2026-11-29.tar.gz` (15 738 093 bytes, chmod 600, carpeta 700).
  - **sha256 `aa5b5c3055c087c913cd6ce62affa446e98bebd9cfd6940c85996713ab36d220`**, igual en homelab2 y en homelab1 (`sha256sum -c` OK).
  - Contenido: todos los archivos de git y `.git` con la historia (commit 661cb27), `reglas.yaml`, `data/taait2.db` y `data/lab_velas.db`. Las dos bases se copiaron con `.backup` y las dos dieron `integrity_check` = ok, también después de descomprimir en homelab1.
  - Quedó fuera: `.env`, `secrets/`, `venv/`, `logs/` y `.pytest_cache`.
  - Revisión de secretos: ningún valor de llave o token del `.env` aparece en los archivos ni en ningún commit de la historia. El único valor que coincide es `WEBULL_ENV` (7 caracteres, el nombre del entorno, no es un secreto). El `.env` y `secrets/` nunca estuvieron en git.
- El repo LesTarD-90/taait2.0 queda en GitHub como archivo, igual a `origin/main`.

### 2026-11-29 — F1-02: qué cubre `lab_velas.db` (D1, para la fase 3)
- Fuente: Alpaca, feed SIP (según `taait2/lab.py`). Descargado entre el 2026-11-26 y el 2026-11-29 (UTC).
- Velas diarias (`1Day`): EFA, IWM, QQQ, SPY, XLF, XLK y XLV, del 2016-01-04 al 2026-11-27. Son 2742 velas por símbolo (19 194 en total).
- Velas de 5 minutos (`5Min`): IWM, QQQ y SPY, del 2016-01-04 09:30 al 2026-11-27 12:55 (NY). Unas 213 070 velas por símbolo (639 207 en total).
- 2026 está marcado como incompleto en la tabla `descargas`, porque el año no ha terminado.
- Tamaño: 57 MB. Esquema: `velas(simbolo, marco, inicio, o, h, l, c, v)` y `descargas(simbolo, marco, anio, completo, descargado_en, filas)`.

### 2026-11-29 — F1-01 paso 0: inventario de TAAIT2 (solo lectura)

**homelab2** (Ubuntu, Python 3.14.4 del sistema, usuario `lestard`)

| Qué es | Dónde | Propuesta | Por qué |
|---|---|---|---|
| Servicio del bot (activo, habilitado) | `/etc/systemd/system/taait2.service` | Borrar | Es TAAIT2; HQ tendrá su servicio `hq` |
| Lab semanal (servicio + timer, dom 08:00 NY) | `taait2-lab.service/.timer` | Borrar | TAAIT2 |
| Respaldo diario (servicio + timer 06:00 UTC + aviso por fallo) | `respaldo-taait2*.service/.timer` | Borrar (el diseño se reutiliza en el paso 6) | Lo reemplaza el respaldo de HQ |
| Código + venv (392 MB; venv 325 MB) | `~/TAAIT2.0` | Archivar el código y borrar | Repo git limpio y al día con `origin/main` (661cb27) |
| Bases | `~/TAAIT2.0/data/taait2.db` (4 MB + WAL), `lab_velas.db` (57 MB) | Archivar ambas y borrar | `lab_velas.db` son velas históricas que la fase 2 puede querer |
| `.env` (600) | `~/TAAIT2.0/.env` | Copiar a HQ solo Telegram (token + chat id) y healthchecks; luego borrar | Tiene llaves de Webull, Alpaca, Anthropic y OpenAI |
| `secrets/` | `~/TAAIT2.0/secrets` | Borrar | Está vacía |
| Regla de sudo | `/etc/sudoers.d/taait2` | Borrar (se necesita sudo) | Se reemplaza por la regla de `hq` |
| Respaldos locales (14 días, 3.9 MB) | `~/respaldos/taait2` | Borrar | Los cubre el archivo final |
| Deploy key de GitHub | `~/.ssh/github_taait2` + bloque en `~/.ssh/config` | Borrar | HQ tendrá su propia deploy key |
| Llave de respaldo a homelab1 | `~/.ssh/respaldo_homelab1` | Reutilizar para HQ | El paso 6 la apunta a `~/respaldos/hq` |
| Cron | — | — | No hay cron de taait2 |
| healthchecks.io | la URL está en `.env`; el ping lo hace `taait2.core` | Reutilizar la misma URL en HQ | Al detener taait2 el check se cae hasta que arranque HQ |
| Bot de Telegram | token en `.env` | Reutilizar en HQ | Lo pide F1-01 |
| Script de estado de Centinela | `~/centinela-estado` (revisa `systemctl is-active taait2`) | **No tocar**; avisar | Es de Centinela: va a reportar taait2 como caído |

**homelab1** (Ubuntu 26.04.1, usuario `Lestard`)

| Qué es | Dónde | Propuesta | Por qué |
|---|---|---|---|
| Respaldos diarios (5 .gz + sha256, 3.9 MB) | `~/respaldos/taait2` | Borrar después del archivo final | Lo pide F1-01 |
| Base de la migración (144 KB) | `~/migracion/taait2.db` | Borrar | Copia vieja del 25-nov |
| Llave rrsync restringida | `~/.ssh/authorized_keys` (desde .227, `-wo -no-del -no-overwrite`, apunta a `~/respaldos/taait2`) | Reutilizar y cambiar la ruta a `~/respaldos/hq` | Lo pide el paso 6 |
| Carpeta del archivo | `~/archivo` | Crear | No existe |
| Instalación deshabilitada de TAAIT2 (332 MB, commit 94e9857 del 25-nov, más vieja) | `~/TAAIT2.0` + `/etc/systemd/system/taait2.service` (disabled) | Propuesta: borrar (D2) | Tiene **otra copia del `.env` con todas las llaves**; el código ya está en GitHub y en el archivo final |
| Deploy key de TAAIT2 | `~/.ssh/github_taait2` | Propuesta: borrar (D2) | Ya no se usa |
| TAAIT 1.0 (`~/taait`, `taait.service`, `taait-web.service`) y Centinela | — | No tocar | Están fuera de alcance |

**Decisiones pendientes de Lestard:**
- D1: ¿se incluye `lab_velas.db` (57 MB) en el archivo final?
- D2: ¿se borra la instalación vieja de TAAIT2 en homelab1 (`~/TAAIT2.0`, su unidad y la deploy key)? Está fuera de las rutas permitidas y hace falta sudo para la unidad.
- D3: Centinela: ¿se cambia `centinela-estado` para que revise `hq` en vez de `taait2`? Es una tarea de Centinela, no de HQ.
- D4: ¿se pausa el check de healthchecks.io mientras dura el cambio?
- D5: llaves de Webull, Alpaca, Anthropic y OpenAI: se recomienda revocarlas en cada proveedor y crear llaves nuevas para HQ.
