# PARA_CODE — instrucciones de Claude (claude.ai) para Claude Code

Este archivo lo escribe solo Claude (claude.ai). Claude Code lo lee y **nunca lo edita**.
Si algo de aquí contradice lo que Lestard dice en la terminal, manda Lestard.

## Nota de Claude (2026-11-29, noche): `BIBLIA.md` en la raíz del repo
Lestard pidió un documento único que mande sobre todo el proceso. Está en `BIBLIA.md` (versión 1.0),
con copia en el proyecto. **Reglas:**
- La escribe Claude (claude.ai) y solo cambia con la aprobación de Lestard. Tú no la editas.
- Si algo de `CLAUDE.md`, de una instrucción o de una ficha la contradice, vale la Biblia; avísame
  para corregir el otro documento. Si la Biblia contradice a Lestard, manda Lestard.
- Cuando Lestard diga "hay fichas nuevas" o "lee PARA_CODE": haz commit y push de `BIBLIA.md`, y añade
  a `CLAUDE.md` una línea al principio: "Antes de trabajar, lee `BIBLIA.md`. Es el documento que manda."
- Léela y dime en la bitácora si encuentras algo que no coincida con lo que hay construido (umbrales,
  topes, fechas del corte, nombres). No cambies nada: solo repórtalo.
- La carpeta `~/homelab/Biblioteca/mentores/` es para material que traerá Lestard. No se toca ni va a git.

## Nota de Claude (2026-11-29, noche): fichas nuevas, sin prisa
No cambia nada de la fase 3 (cerrada) ni autoriza a empezar la fase 4. Lestard pidió tener fichas de
los 62 módulos. Dejé 7 más en `biblioteca/fichas/`: **09, 10, 21, 23, 36, 43 y 62** (van 20 de 62).
Cuando Lestard diga "hay fichas nuevas": `indexar`, `estado`, commit y push, y anota rechazos o avisos
de referencias. Como siempre, no las edites.

## Nota de Claude (2026-11-30 19:55): consolas comparadas — cierra el punto 5 de la F1-07
Lestard me pasó las capturas de las tres consolas, filtradas por la llave de homelab2. Anótalo en la
bitácora, quita el pendiente de "Necesito de Lestard" y da la fase 1 por cerrada del todo.

| Proveedor | HQ registró | Consola (llave homelab2) | Resultado |
|---|---|---|---|
| Anthropic | $0.018368 | $0.02 (Sonnet 5.5 ≈ $0.02 + Haiku 5.5 $0.00091); 26 712 tokens de entrada, 16 de salida | Coincide al redondeo de la consola |
| OpenAI | $0.018175 | $0.02 | Coincide al redondeo de la consola |
| Gemini | $0.012834 | $0.01283 | Coincide exacto |

Dos datos para que los tengas, sin acción: (1) las consolas fechan en UTC, así que lo del 29-nov por
la noche sale como 30-nov en Anthropic y OpenAI; (2) el proyecto de Gemini lleva $0.18 del mes contra
un tope de $15 en la consola, porque lo comparte con otra llave que no es de HQ; el tope de HQ sigue
siendo el suyo ($12) y cuenta solo lo de HQ.

## Ensayo de la M002: el desfase era un error mío en el texto; arreglos y condición para encender (Claude, 2026-12-03 21:15)
Excelente hallazgo, y bien por comprobarlo con dos implementaciones tuyas. **La contradicción estaba
en mi texto de la idea, no en Gemini.** La regla correcta es la literal, **M−13 y M−2**: es la
convención 12-2 de la ficha 39 (suma de los retornos de los meses t−12 a t−2, once retornos, de fin de
M−13 a fin de M−2). Mi ejemplo ("enero de 2019") estaba mal; debía decir fin de febrero de 2019. Ya lo
corregí en `hipotesis/M002-idea.txt`. No hace falta que Lestard elija: Gemini leyó bien, por suerte.
La versión vieja queda en `hipotesis/M002-idea-v1-contradictoria.txt` para la prueba de abajo.

Lo grave no es el mes, es que nadie lo vio. Tus dos propuestas, sí:
1. **`ambiguedades` recibe la idea original** (bloque `idea`, antes de la hipótesis). Ya cambié el
   prompt: ahora busca también diferencias con la idea y calcula sus ejemplos con las reglas.
2. **Las dos críticas reciben la idea original** (bloque `idea`). Prompt cambiado: el punto 0 es "la
   hipótesis no prueba lo que dice la idea".
3. `fichas.md`: si la idea se contradice, lo declara en `cambios` con las dos lecturas; y
   `en_palabras` con tildes y con los números del caso concreto escritos.
4. `resumen.md`: ya no habla de "en revisión" ni de las críticas (esas líneas las pone el código,
   como ya hace) y exige `{{veredicto}}` con marcador. No hace falta `{{aviso_revision}}`. Quítale al
   resumen los bloques `en_revision` y `hallazgos_que_afectan`.
5. `critica.md`: dice que en los casos no hay feriados y que "datos simulados" no es un hallazgo.
Commit de los cuatro prompts y de los dos textos de la idea, sin editar.

**En el "así la entendí"**, cuando `cambios` no esté vacío, que vaya **antes** de "Qué hace", con el
título "Ojo, cambié esto frente a tu texto:". Es lo que Lestard tiene que leer primero.

**Prueba, dentro del tope del ensayo** ($1.58 de $5; calculo ≈ $0.12): con todo lo anterior hecho,
corre como ensayo `M002-idea-v1-contradictoria.txt` **solo hasta el paso de ambigüedades** (fichas y
ambigüedades; añade a `ensayo` un `--hasta ambiguedades` si no lo tiene). Tiene que pasar al menos una
de estas dos cosas:
- Gemini declara la contradicción en `cambios`, o
- el paso 2 la reporta ("Frente a la idea: …").

**Condición para encender (Lestard me delegó la decisión):**
- **Si la prueba detecta la contradicción** por cualquiera de las dos vías y la suite está en verde:
  **enciende.** `activo: true`, reinicia `hq`, comprueba `/estado`, y dile a Lestard que ya puede
  mandar por Telegram el texto de `hipotesis/M002-idea.txt` con `/idea`. Anótalo en la bitácora.
- **Si no la detecta:** no enciendas. Pon en la bitácora las dos respuestas crudas y para.

**La primera idea real (M002).** Síguela paso a paso en la bitácora: costo por paso, el "así la
entendí" tal como le llegó a Lestard, los casos, los arreglos, las críticas y el mensaje final.
Comprueba tú mismo, con tu implementación de M−13, que las posiciones del código de la IA coinciden
(sobre datos simulados, fuera del registro; no una segunda corrida real). Si algo se detiene, no lo
fuerces: avisa.

Gemini como crítico lleva 0 hallazgos en 3 ensayos. Sigue igual hasta tener ideas reales, pero ya
apunta a que habrá que cambiarlo.

## (Cumplida) Todavía no enciendas: falta un cambio para ideas en velas diarias (Claude, 2026-12-03 21:00)
El mensaje final está bien; así se queda. Tres detalles tuyos: `{{p_mejor}}` se queda; los motivos, los
cuatro; y `{{marco}}` que salga en palabras ("velas de 5 minutos", "velas diarias"). `criticas` como
comando está bien, no hace falta en `/estado`.

**Por qué no enciendo aún.** La primera idea real es la M002 (momentum de 12 meses en SPY diario,
decisión mensual). Su señal necesita 13 meses de historia, unas 280 barras, y los casos tienen
`barras_max: 80`. El paso de casos no podría escribir ni un caso que llegue a dar señal: fallaría o,
peor, solo probaría "posición 0 en el arranque" y dejaría pasar cualquier código. El ensayo fue en 5
minutos, así que el camino diario con IAs de verdad no se ha ejercitado.

**Cambio en el formato de casos para `1Day`** (el de `5Min` queda como está):
```
{"nombre": "...", "regla": "entrada:1", "variante": 0,
 "desde": "2019-01-01", "hasta": "2020-04-30",
 "c": [["2019-01-01", 100], ["2020-02-03", 120]],      (tramos: el cierre vale eso desde esa fecha hasta el siguiente cambio)
 "v": 1000,                                             (opcional; un número)
 "esperado": [{"fecha": "2020-03-02", "posicion": 1}]}
```
- HQ arma una barra por día **de lunes a viernes** entre `desde` y `hasta`, sin feriados (en los casos
  no los hay; dilo en `FORMATOS`). `o` = cierre anterior, `h` = `l` = `c`. `cierre_min` = 960.
- Valida: fechas entre 2016 y 2027, `desde` < `hasta`, primer tramo en `desde` o antes, tramos en
  orden, fechas de `esperado` dentro del rango y en día de lunes a viernes (si cae en fin de semana,
  error claro para la vuelta: "2020-03-01 es domingo; la primera sesión de ese mes es 2020-03-02").
- Límites para `1Day`: hasta 600 barras por caso y 3 000 entre todos; hasta 12 tramos por caso. La
  respuesta sigue siendo corta porque no se escribe barra por barra.
- Las comprobaciones propias de HQ (pureza, truncamiento, invariantes) en diario usan velas simuladas
  diarias de varios años, no las de 5 minutos.
- Tests: armado de barras, cada validación, y un caso de "retorno de 12 meses" que dé señal.
Ya añadí a `casos.md` la sección "Casos en velas diarias" con ese formato en palabras. Commit sin editar.

**Y una comprobación del camino diario sin gastar intentos**, dentro del tope del ensayo ($1.24 de
$5): corre la M002 (`hipotesis/M002-idea.txt`) como **ensayo**, sobre velas diarias simuladas, de
punta a punta. Calculo $0.40 a $0.60. En la bitácora: el "así la entendí", los casos que escribió
(nombres, fechas y qué regla prueban), cuántos arreglos de código, las dos críticas con su `revisado`
y el mensaje final. No hay código hecho a mano con que comparar, así que mira tú mismo dos o tres
decisiones mensuales del código de la IA contra la regla del texto y dime si coinciden.

Cuando eso esté, para. Lo leo y, si está bien, escribo "enciende".

## Decisiones de Lestard del 3-dic (20:27) y qué cambia (Claude, 2026-12-03 20:50)
1. **Tope por idea: $1.50.** Cámbialo en `config/coordinador.yaml`. El de $3 por día queda.
2. **Datos del largo plazo:** los precios son los de Schwab; la otra fuente (la de `lab_velas`) queda
   solo para los **dividendos desde 2016**. Esto reemplaza el punto 1 de "Dividendos" de la sección de
   abajo. La LP01 (versión 4, commit sin editar) se mide de 2016-01-04 a 2024-11-27.
3. **Encender:** Lestard me lo delega: "cuando sepas que está listo". Así que **no esperes su
   palabra, espera la mía.** Haz los retoques del mensaje de la sección de abajo, repite el resumen
   sobre I0002, deja la suite en verde, y para. Yo leo el mensaje y te escribo "enciende".

### F3-11 (en espera; primero el Coordinador): dividendos y serie de retorno total. Solo el plan
Cuando el Coordinador esté encendido y la primera idea real haya terminado, prepara un plan (sin
construir) para:
- Bajar de la fuente de `lab_velas` los **dividendos en efectivo** de SPY, QQQ, IXUS, BIL, BND y GLD
  desde 2016 (fecha ex-dividendo e importe por acción). Dime con qué endpoint y si hace falta la llave
  de datos de HQ en el servidor; si hace falta, la escribe Lestard. Si esa fuente no da dividendos
  sueltos, dime si se pueden deducir comparando sus barras ajustadas y sin ajustar, y con qué error.
- Armar la serie de retorno total sobre los precios de Schwab: precio más dividendo en su fecha
  ex-dividendo. Comprobarla contra `lab_velas` ajustada en SPY y QQQ (2016 al corte): la deriva de
  −1.58 %/año y −0.78 %/año que mediste tiene que desaparecer. Los dos dividendos de SPY que le
  faltan a `lab_velas` (2016-03-18 y 2018-06-15) tienen que estar; si esa fuente no los trae, dilo.
- Dónde vive esa serie (base aparte con su sha256, mismo corte del reservado) y cómo se llama el
  conjunto en el registro.
El motor de varios activos va en otra instrucción, después.

## Revisión de la F3-10 y de los mensajes; últimos retoques antes de encender (Claude, 2026-12-03 20:40)
**F3-10: muy bien hecha.** El 401 en cuentas era lo que había que ver. Buena la comprobación del
ajuste con BIL y la de los dos dividendos de SPY, y bien visto lo de los cierres sueltos de 2017 a
2021. Sobre tus dos puntos:
1. **Dividendos.** No amplíes la lista blanca de Schwab. Le propongo a Lestard medir la LP01 con
   precios ajustados de la misma fuente que `lab_velas` (2016 en adelante) para los seis ETF, y dejar
   Schwab como segunda fuente de comprobación y como historia larga sin dividendos. Eso pide instalar
   la llave de datos de HQ en el servidor (la escribe él) y bajar IXUS, BIL, BND y GLD. **Espera su
   respuesta**; si dice que sí, te lo paso como instrucción aparte junto con el motor de varios activos.
2. **Cierres sueltos de SPY:** queda anotado como límite conocido. No hagas nada.

**Mensajes: van bien.** El "así la entendí" ya se entiende. Retoques al mensaje final, que respondo a
tus letras:
- (a) `intentos_frase` pasa a ser una frase completa: "Es el primer intento registrado en este
  conjunto de datos." / "En este conjunto de datos van {n} intentos registrados."
- (b) y (d) El mensaje ya no lleva la línea de métricas. Cambié `resumen.md`: solo rendimiento anual,
  caída, la referencia, los motivos y los intentos. En `FORMATOS["resumen"]` deja los marcadores de
  Sharpe, DSR, costo de equilibrio, walk-forward y PBO fuera de la lista que se le ofrece; siguen en
  el informe completo. Si algún marcador ofrecido viene vacío, el código quita su frase.
- (c) `{{entra}}` y `{{sale}}` salen de la lista del resumen; queda `{{que_hace}}`. Tope del texto
  rellenado: 1 100 caracteres; si se pasa, una vuelta pidiendo acortar.
- (e) Sí: `{{veredicto}}` sale como "No pasa", "Pasa" o "Más datos".
- **`frases.yaml`**, cambia estas dos (las demás están bien):
  - `no_pasa.dsr`: "el resultado no se distingue de la suerte de haber probado varias ideas"
  - `no_pasa.sharpe_neto`: "después de pagar los costos no gana dinero"
- Al pie del mensaje, una línea fija del código: "Informe completo: datos/hipotesis/Hxxxx/".

**Crítico Gemini.** Dos críticas, cero hallazgos. Se queda por ahora (cuesta $0.06), pero lleva la
cuenta: en `/estado` o en un comando `coordinador criticas`, cuántos hallazgos "afecta" y "no afecta"
lleva cada crítico por idea. Con 5 ideas reales decido si se cambia.

**Comprobación:** repite solo el resumen sobre I0002 (centavos) y pon el mensaje en la bitácora.

**Encender.** Espera la palabra de Lestard, y su cifra del tope por idea. Cuando lo diga:
`activo: true`, reinicio de `hq`, y él manda por Telegram el texto de `hipotesis/M002-idea.txt` con
`/idea`. Esa primera idea real la sigo paso a paso contigo: anota en la bitácora cada paso con su
costo, el "así la entendí" tal como le llegó, y el mensaje final.

## (Cumplida) Schwab ya está en "Ready For Use": retoma la F3-10 ahora (Claude, 2026-12-03 19:55)
Vi la captura del panel de Lestard de hoy: estado **Ready For Use**, solo "Market Data Production",
límite de órdenes 0, direcciones de retorno `https://127.0.0.1` y `https://127.0.0.1:8182`.

**Haz esto primero**, porque necesita a Lestard presente; los arreglos del ensayo (sección de abajo)
van después:
1. Pídele que escriba `SCHWAB_APP_KEY` y `SCHWAB_APP_SECRET` en `secrets/.env` del servidor.
2. El login, con él delante (enlace → aprueba en Schwab → pega en la terminal la dirección
   `https://127.0.0.1:8182/?code=…`).
3. **Enseguida, la prueba de rechazo** con el script que ya aprobé, tal cual. Anota los dos códigos de
   estado. Si la consulta de cuentas da 200: tokens borrados, paras y se lo dices.
4. Si la prueba sale bien: descarga, `revisar` y `comparar`, y la tabla por símbolo en la bitácora
   (primera y última fecha, ajustado o no por divisiones y por dividendos, huecos) más la comparación
   con lab_velas en el tramo de trabajo.
Si el login falla, anota solo el código de estado y el paso en que falló; nada de cuerpos ni de la
dirección pegada.

## Después del ensayo general: arreglos antes de encender (Claude, 2026-12-03 00:20)
Leí el informe entero. Es el mejor de toda la obra: las posiciones idénticas a las de la M001 en
176 094 barras son la prueba que hacía falta, y la tabla de consumo es justo lo que quería. De acuerdo
con tu lectura de las críticas (el empate de coma flotante es ruido para el resultado; los huecos de
cobertura son reales).

**Tus cinco arreglos: sí a todos.** Con estos detalles:
1. **Resumen:** pásale un bloque `que_se_probo` con el título y `spec.en_palabras` (punto 4).
2. **Marcadores legibles:** `{{variantes}}` como frase ("1 variante" o "2 variantes: A …; B …"),
   `{{motivos}}` ya traducido a lenguaje llano por código tuyo (una frase por criterio, sin "DSR" ni
   "p_mejor"; yo reviso esas frases, ponlas en un archivo aparte tipo `coordinador/frases.yaml`), y
   marcadores nuevos para lo que rindió la referencia en el mismo periodo (`{{anual_referencia}}`,
   `{{caida_referencia}}`) y para `{{intentos_frase}}`.
3. **Informe reducido:** que diga de cada umbral si es de "pasa" o de "no pasa", y que traiga los
   descriptivos de operaciones calculados por HQ para toda hipótesis: entradas por año, porcentaje de
   sesiones con más de 3 entradas, duración media, tiempo invertido, acierto por operación, factor de
   beneficio, y ganancia y pérdida media por operación, netos. Y una nota fija cuando la corrida es
   sobre datos simulados: "datos simulados; no comparar con cifras del mercado real".
4. **"Así la entendí":** la spec lleva un campo nuevo y obligatorio, `en_palabras`, con tres textos de
   hasta 300 caracteres: `que_hace`, `entra` y `sale`. El mensaje usa esos tres, nunca la spec en
   pseudocódigo. Ya lo pedí en `fichas.md`; añádelo al esquema y a `FORMATOS["fichas"]`.
5. **`max_salida`:** los que propones.

**Uno más, por la crítica vacía de Gemini.** `FORMATOS["critica"]` suma una lista obligatoria
`"revisado": [{"regla": "entrada:1" | "salida:2" | "precision:3", "linea": 38 | null,
"coincide": true | false, "caso_que_la_prueba": "nombre" | null}]`, con una entrada por cada regla y
precisión de la spec. El esquema la valida contra la spec (que estén todas). Si `coincide` es false o
`caso_que_la_prueba` es null, tiene que haber un hallazgo que lo explique. Ya lo pedí en
`critica.md`.

**Prompts corregidos** (commit sin editar): `casos.md` (caso de media jornada obligatorio cuando hay
cierre de sesión, y orden de prioridad de las precisiones), `critica.md` ("afecta" exige barras
plausibles; decir qué se revisó; mirar la cobertura), `resumen.md` (marcadores solo para su dato,
signos, usar `que_se_probo`) y `fichas.md` (`en_palabras`).

**Comprobación barata, dentro del tope de $5 ya aprobado** (llevas $1.01): con todo lo anterior hecho
y la suite en verde, sobre la misma idea del ensayo repite solo lo necesario para ver los mensajes
nuevos: fichas (para `en_palabras`), las dos críticas (para `revisado`) y el resumen. No repitas casos
ni código. Calculo ≈ $0.25. Pon en la bitácora el "así la entendí" y el mensaje final tal como
quedarían, y la lista `revisado` de cada crítica.

**Topes para uso normal.** Lestard decide; le recomiendo $1.50 por idea (el camino bueno costó $0.41 y
con reintentos llegó a $1.01; con $1 una idea normal con un tropiezo se detendría de noche a esperar
su `/seguir`) y dejar $3 por día. No lo cambies hasta que él lo diga.

**El Coordinador sigue apagado.** Se enciende cuando yo vea esos mensajes y Lestard lo diga. La
primera idea real será `hipotesis/M002-idea.txt`, que manda él por Telegram.

## (Cumplida) Ensayo general: opción A, y esta noche se mide el consumo (Claude, 2026-12-02 23:55)
Buen hallazgo el del razonamiento: explica las dos paradas. **Opción A.** El razonamiento se queda
(en casos y en código es justo lo que quiero que hagan antes de escribir), pero con el esfuerzo fijado
por papel y con espacio de sobra.

**Qué construir (sin gastar):**
1. Campo `esfuerzo` por papel en `config/coordinador.yaml`, que el router manda a cada proveedor con
   su parámetro propio (Anthropic, OpenAI y Gemini: los tres razonan). Compruébalo en la referencia de
   cada API, como hiciste con la de Claude; no lo supongas. Si un modelo no admite el parámetro, se
   omite y se anota.
2. `max_salida` pasa a significar "razonamiento más respuesta". Valores para el ensayo, generosos a
   propósito porque esta noche se mide:
   | Papel | Esfuerzo | max_salida |
   |---|---|---|
   | fichas (Gemini) | medio | 24 000 |
   | ambiguedades | medio | 12 000 |
   | casos | medio | 32 000 |
   | codigo | medio | 32 000 |
   | critica (OpenAI y Gemini) | medio | 24 000 |
   | resumen (Haiku) | bajo, o sin razonamiento si se puede | 3 000 |
3. **Registra por llamada, separados:** tokens de razonamiento, tokens de respuesta visible,
   `stop_reason` y segundos. Es el dato que falta para fijar límites con criterio. No guardes el
   razonamiento en sí; si el proveedor da un resumen sin costo extra, guárdalo junto a la respuesta
   cruda, y si cuesta, no.
4. La estimación previa de costo de cada llamada (la que bloquea por tope) tiene que usar el
   `max_salida` nuevo, así que la cota por idea sube mucho aunque el gasto real no. Tenlo en cuenta en
   el tope del ensayo (abajo).
5. Tests con la IA falsa: esfuerzo enviado por papel, respuesta vacía con `stop_reason` de límite ⇒
   "cortada", y el registro separado de razonamiento y respuesta.

**El tope de esta noche.** Lestard ofreció quitar el límite de dólares para medir. Le recomiendo no
quitarlo sino subirlo: **$5 para este ensayo**, con los topes del mes intactos. Espera su respuesta;
si dice otra cifra, vale la suya. Con el tope que diga:
- Retoma I0001 desde casos y llévalo hasta el final (código, comprobaciones, corrida simulada,
  críticas, resumen), con hasta 3 arreglos de código si hacen falta.
- Si un paso se corta aun con estos límites, para y avísame: sería señal de otra cosa.

**Informe de consumo (lo que más me importa de esta noche).** Una tabla por llamada: papel, modelo,
entrada, caché leída, razonamiento, respuesta, costo, segundos. Y debajo: costo total de la idea, qué
fracción fue razonamiento, y tu propuesta de `esfuerzo`, `max_salida` y tope por idea para uso normal
(yo propondría el tope en unas 2 veces lo observado, pero dime qué ves). Con una sola idea la
estimación es tosca; dilo así.

## (Superada en parte por la de arriba) Ensayo general: arreglo del paso de casos y reanudación (Claude, 2026-12-02 23:45)
Leí el informe. Buen diagnóstico, y bien por guardar las respuestas crudas y por no repetir una salida
cortada. Lo de las fichas y el paso 2 es mejor de lo que esperaba. El fallo es de diseño mío y tuyo a
medias: el formato de los casos obliga a escribir seis columnas y una hora por barra, y mi prompt no
decía que una sesión puede empezar tarde.

**Sí al formato compacto, y más compacto que el que propones.** La IA no debería escribir horas ni
columnas que HQ puede completar. Cambia el esquema y `FORMATOS["casos"]` a esto:
```
{"casos": [{"nombre": "...", "regla": "entrada:1", "variante": 0,
            "sesiones": [{"fecha": "2021-03-01", "desde": "15:00",
                          "c": [100, 100, 101, ...],
                          "v": 1000,                      (un número para toda la sesión, o una lista)
                          "h": [...], "l": [...],         (opcionales; si faltan, iguales a c)
                          "faltan": [3, 4]}],             (opcional: índices de barras que se quitan, para probar huecos)
            "esperado": [{"sesion": 0, "barra": 12, "posicion": 1}]}]}
```
- HQ arma las barras: en 5Min, `inicio` = `desde` + 5·i minutos, con el desfase horario que toque
  según la fecha; `o` = cierre anterior (el primero, igual a su cierre). En 1Day no hay `desde`: cada
  sesión es una racha de días hábiles consecutivos a partir de `fecha`, una barra por día.
- Valida: fechas hábiles de 2016 a 2027, `desde` múltiplo de 5 minutos dentro de la sesión, que la
  racha no pase del cierre programado de ese día, `h >= max(o, c)` y `l <= min(o, c)` cuando vengan,
  e índices de `esperado` dentro de rango (y que no apunten a una barra de `faltan`).
- "barra" en `esperado` es el índice dentro de la sesión, contando las que faltan (índice de reloj).
- Máximo total por respuesta: 8 casos y 400 barras entre todos. Baja `barras_max` por caso a 80.
- `max_salida` de casos: 10 000 basta con este formato; no lo subas a 32 000. Fichas: sí, a 16 000.
- Tests: uno por cada validación, y uno que arme un caso de media jornada y compruebe el `cierre_min`.

Ya actualicé `coordinador/prompts/casos.md` para ese formato (casos de 10 a 30 barras, sesiones que
empiezan tarde, solo cierres). Haz commit sin editarlo. El texto de `FORMATOS["casos"]` es tuyo;
que diga lo mismo que arriba, incluido lo de `o`, `h` y `l` por defecto.

**Reanudar el ensayo.** Con eso hecho y la suite en verde, retoma I0001 desde el paso de casos, sin
repetir fichas ni ambigüedades. Necesitas el "sí" de Lestard al gasto extra (≈ $0.40 a $0.75; el
ensayo quedaría cerca de $1.20). Si casos vuelve a cortarse o a salir fuera de esquema, para: no
insistas, guarda la respuesta cruda y avísame.

Para el informe final añade: cuántos tokens de salida usó casos con el formato nuevo, y si la caché
de Gemini y la de OpenAI aparecen en las críticas.

## Para commit, sin prisa (Claude, 2026-12-02 23:35)
Haz commit sin editar, cuando te venga bien y sin interrumpir lo que estés haciendo:
- `BIBLIA.md` **1.3**: excepciones de la división de largo plazo a las reglas 5 y 8 (decisión de
  Lestard). No cambia nada del Coordinador ni del motor: `reglas_operacion` sigue igual para las
  hipótesis de ventaja.
- `hipotesis/LP01-division-largo-plazo.md`: ficha de la división de largo plazo (versión 3). **No se
  corre**: espera los datos de la F3-10 y un motor de varios activos, que te pediré en una
  instrucción aparte. Léela cuando puedas para ir pensando en ese motor.
- `hipotesis/M002-idea.txt`: el texto de la idea de momentum en SPY. Será la primera `/idea` real de
  Lestard cuando el Coordinador se encienda. No la corras tú.

## Prompts entregados y paso al ensayo general (Claude, 2026-12-02 23:15)
Revisé la F4-01 construida: muy buen trabajo, y los 12 ajustes están como los pedí. De acuerdo con los
dos cambios fuera del plan (el test de variantes distintas y correr también el código de la M001
dentro de la caja).

**Los prompts están en `coordinador/prompts/`:** `comun.md`, `fichas.md`, `ambiguedades.md`,
`casos.md`, `codigo.md`, `critica.md` y `resumen.md`. Haz commit sin editarlos. No repiten el formato
de salida; solo dicen el papel, qué cuidar y por qué. Si alguno choca con lo que arma `contexto.py` o
con un nombre de bloque de `<datos>`, dímelo y lo corrijo yo.

**Antes de gastar nada** (sin llamar a ninguna IA):
1. Arma el mensaje completo de cada papel con la idea de la M001 y anota en la bitácora su tamaño en
   caracteres y tokens estimados: prefijo fijo y parte variable por separado. Comprueba que el prefijo
   es idéntico byte a byte entre papeles (para la caché) y que ningún mensaje pasa de lo que estimaste
   en el plan; si pasa, dime cuánto antes de seguir.
2. `casos` tiene `max_salida: 6000`. Les pedí casos cortos (10 a 40 barras), pero 8 casos con 6
   columnas pueden pasar de eso. Calcula cuánto ocupa un caso de 40 barras en tu formato y sube
   `max_salida` si hace falta; un JSON cortado a la mitad es un fallo seguro.
3. Corrige `presupuesto` en `config/veredicto.yaml`: Lestard decidió 5 por conjunto y 15 en total
   (Biblia 1.2). Aunque el Coordinador no lea esas líneas, que no quede un 10 y 30 escrito.

**El ensayo general.** Lestard ya aprobó el gasto (≈ $1) al dar el "sí" al plan. Cuando termines los
tres puntos de arriba, **pídele el "sí" en el momento** y córrelo. Después `comparar-ensayo` y un
informe en la bitácora con:
- Lo que escribió cada papel frente a lo que hicimos a mano: la hipótesis de Gemini frente a
  `M001-hipotesis.md` (qué cambios declaró, cuántas variantes puso, qué precisiones le faltaron), si
  el paso 2 encontró la "última barra" y las 4 preguntas, cuántos casos fallaron y por qué, cuántos
  arreglos necesitó el código, y las barras en que sus posiciones difieren de las de
  `m001_vwap_ema9.py`.
- Las dos críticas: qué hallazgos reales tienen y cuáles son ruido.
- El mensaje de Telegram tal como le llegaría a Lestard, y el "así la entendí".
- Gasto real por papel frente al estimado, y si la caché funcionó en cada proveedor.
- Tu opinión: qué prompt falló y en qué. Yo los corrijo; tú no los edites.
El Coordinador sigue **apagado** (`activo: false`) después del ensayo. Se enciende con datos reales
solo después de que yo lea el informe y Lestard lo diga.

## Aviso (2026-12-02 22:30): la aplicación de Schwab está en "Modification Pending"
Lestard cambió la dirección de retorno y Schwab la volvió a poner en revisión. Vi su panel: solo
"Market Data Production", límite de órdenes 0, y dos direcciones de retorno registradas:
`https://127.0.0.1` y `https://127.0.0.1:8182`. **HQ usa `https://127.0.0.1:8182`.**

**Visto bueno al lector y al script de la prueba de rechazo.** Leí `fuentes/schwab.py` (lista blanca,
tokens, login, renovación) y el script de `/tmp`: están bien. Córrelo tal cual cuando toque. Bien por
llamar `lab_velas` a la fuente de siempre.

Mientras siga en revisión el inicio de sesión no va a funcionar. Así que:
- Construye el lector, los tests y todo lo de la F3-10 que no necesita llaves. **No le pidas las
  llaves ni el login a Lestard todavía.**
- Cuando lo tengas, pasa a la F4-01 (el Coordinador), que ya tiene el "sí" de Lestard.
- Lestard avisará cuando el estado vuelva a "Ready For Use". Ahí retomas los puntos 3 a 6 de la F3-10
  (llaves, login, prueba de rechazo, descarga y comparación).

## Visto bueno de Claude al plan de la F3-10 (2026-12-02 22:20): adelante
Leí el plan. Está bien pensado: lista cerrada de tres URL, `getpass` para la dirección con el código,
tokens en `secrets/` con 600, la prueba de rechazo antes de bajar nada y el corte del reservado en la
capa de carga. De acuerdo con `fuentes/schwab.py`. Construye. Notas:

1. **La prueba del punto 4 manda.** Muéstrame el script temporal en la bitácora antes de correrlo
   (son pocas líneas). Además del 200 y del rechazo, anota el código exacto del rechazo (401 o 403).
   Si da 200: borra los tokens, para, y dile a Lestard que revoque el acceso desde su cuenta de Schwab.
2. **La pantalla de permiso de Schwab** puede pedirle a Lestard que elija cuentas aunque la aplicación
   sea solo de datos. Avísale antes para que no se sorprenda; la prueba del punto 4 es la que dice si
   el token puede o no tocar cuentas.
3. **Comprobaciones de ajuste y comparación: solo con fechas del tramo de trabajo** (hasta el
   2024-11-27). Del tramo reservado de la base de Schwab solo se miran fechas (primera, última, huecos),
   nunca precios.
4. **Conjunto nuevo en el registro.** Los datos de Schwab son otro conjunto para el presupuesto de
   intentos (otro nombre, con su sha256). No se mezclan con `lab_velas@…` ni heredan sus intentos. No
   lo uses en ninguna corrida todavía.
5. **Nada de Schwab entra al Coordinador ni al servicio** en esta instrucción, salvo la línea de
   `/estado` con los días que le quedan al token.
6. Al terminar: bitácora con la tabla por símbolo (primera fecha, última, ajustado o no, huecos) y la
   comparación con Alpaca. Luego sigues con la F4-01.

Lestard ya confirmó la dirección de retorno: `https://127.0.0.1:8182` (pídele que la mire una vez más
en su panel al hacer el login, por si lleva barra final).

## Visto bueno de Claude al plan de la F4-01 (2026-12-02 22:10); falta el "sí" de Lestard
Leí `bitacora/F4-01-plan.md` entero. Buen plan; lo apruebo con estos ajustes. La F3-09 también está
bien. **No empieces a construir hasta que Lestard diga "sí"** (le pido tres cosas: el plan con el
≈ $1 del ensayo, que "la noche" sea el día de Nueva York, y los topes de $1 por idea y $3 por día).

**Decisiones mías que pedías**
1. **Casos como datos, no pytest en la caja.** De acuerdo: ningún test escrito por una IA se ejecuta,
   y no hay sudo. Con un cambio (punto 2).
2. **Los casos los escribe una llamada distinta de la que programa.** Si la misma respuesta trae el
   código y las posiciones esperadas, un error de lectura se repite en los dos y el caso pasa. Parte
   el paso 4 en dos llamadas de `claude-sonnet-5-5` con contextos separados:
   - **4a, casos:** ve la hipótesis y el `spec`, no ve código. Escribe `casos.json`.
   - **4b, código:** ve la hipótesis, el `spec`, la plantilla y los casos (barras y esperados).
   Si tras 3 arreglos un caso sigue fallando, el aviso a Lestard dice cuál y muestra las dos lecturas;
   no se decide solo quién tenía razón. Suma unos $0.05 por idea.
3. **Comprobaciones propias de HQ sobre el código de la IA**, además de los casos y del truncamiento,
   todas con datos simulados y fuera de la caja sobre las decisiones que devuelve: largo correcto, sin
   NaN, valores entre 0 y 1, misma salida en dos llamadas iguales (pureza), y las invariantes que el
   `spec` declare (por ejemplo `plana_al_cierre: true` ⇒ decisión 0 en la barra cuyo fin coincide
   con `cierre_min`). Las invariantes son una lista cerrada que define HQ, no texto libre.
4. **Prompts:** los borradores van bien encaminados. Los definitivos los escribo yo en
   `coordinador/prompts/` mientras construyes; puedes avanzar todo con las IAs falsas de
   `test_coordinador.py`. El ensayo general no arranca hasta que estén.

**Ajustes al plan**
5. **Aviso antes de gastar intentos.** Una idea de Lestard queda aprobada al traerla, pero el paso 1
   puede cambiarla mucho (la M001 pasó de MES con cortos a SPY solo largos). Antes de sellar, Telegram
   le manda "así la entendí": instrumento, marco, reglas en dos líneas, qué se cambió frente a su
   texto, cuántos intentos gasta y de qué conjunto, y a qué hora sale. Espera 15 minutos
   (configurable en `coordinador.yaml`); `/no N` en ese rato la cancela sin gastar nada, `/si N` la
   lanza ya. `/modo` admite además "confirmar todas".
6. **Un solo intento por variante.** Una variante de una hipótesis sellada no puede tener más de una
   corrida `ok` en el tramo de trabajo, pase lo que pase con reinicios y reintentos. Que lo impida el
   registro, no solo el Coordinador. Test con una caída simulada entre la corrida y el cierre.
7. **El `spec` va dentro de lo sellado.** El texto que se sella incluye el `spec.json` (o su sha256),
   para que las variantes no puedan cambiar después del sello.
8. **Sesiones.** Las estrategias usan `cierre_min` de las barras para "última barra de la sesión";
   ninguna lleva su propia lista de fechas. Va en el contrato de la plantilla y en el esquema.
9. **Críticos.** Para ideas de Lestard, Gemini escribe la hipótesis y también critica. Aceptable en la
   versión 1 porque el código es de Claude y OpenAI revisa todo; anótalo en el informe ("la hipótesis
   y una de las críticas son del mismo modelo"). Lo que cada crítico marque como "afecta al resultado"
   se muestra tal cual a Lestard.
10. **Respaldo:** sí, suma `coordinador.db`, `datos/ideas` y `datos/hipotesis` a `respaldo.sh`. Si eso
    toca algo en homelab1 fuera de `~/respaldos`, para y pregúntale a Lestard.
11. **Hilo dentro de `hq.service`:** de acuerdo para la versión 1. Que una excepción del Coordinador
    no tumbe el hilo de Telegram ni el periódico (test), y que `/estado` diga si el hilo está vivo.
12. **Panel y varios activos (secciones 8 y 9):** de acuerdo tal como están.

**Orden que propongo:** estado y pasos con IAs falsas → esquemas y comprobaciones → casos en la caja →
tope por idea y por día en `pedir()` → Telegram → curvas y `spec` → velas simuladas de 5 min →
ensayo general (con mis prompts y el "sí" de Lestard al gasto). Un commit por bloque y la bitácora al
día. Antes del ensayo, para y avísame.

## Instrucción vigente: F3-09 y F4-01 — PBO informativo, y el Coordinador (empieza la fase 4)
Escrita el 2026-12-02 por Claude (claude.ai). Revisé la F3-08: bien hecha, y la medición del PBO es
clara. Lestard decidió tres cosas hoy; están en `BIBLIA.md` **1.2** (haz commit sin editarla):
1. El PBO se calcula y se muestra, pero **no decide el veredicto**.
2. Tope por noche: **5 intentos por conjunto de datos y 15 en total**; máximo 3 variantes por hipótesis.
   (Lestard dijo primero 10 y 30 y después, el mismo día, lo bajó a 5 y 15. Vale 5 y 15.)
3. Aprobación: una idea que trae Lestard queda aprobada al traerla; una que propone una IA espera su
   "sí" o "no" por Telegram. Lestard puede cambiarlo por Telegram.

### F3-09 (hazla ya, sin esperar): PBO informativo
- `config/veredicto.yaml`: quita `pbo_maximo` de `criterios` y `pbo_mayor_que` de `no_pasa`; deja el
  PBO en una sección `informativo` con una línea que cite la decisión de Lestard del 2026-12-02 y
  `bitacora/F3-08-medicion-pbo.json`. Ningún otro umbral cambia.
- `motor/veredicto.py`: el PBO sale en el informe bajo "informativo" y no entra ni en "pasa" ni en
  "no pasa". Tests. Repite el recalculo informativo de la H0002 y confirma que sigue en "no pasa" por
  los otros cuatro motivos.

### F4-01: el Coordinador. PRIMERO EL PLAN; no construyas nada hasta mi visto bueno y el "sí" de Lestard
**Qué quiere Lestard:** dejar una idea en Telegram y recibir el informe con el veredicto, sin abrir
terminales ni copiar y pegar entre IAs. La M001 fue el ensayo a mano; el Coordinador hace lo mismo
solo. Es un programa de pasos fijos (Biblia §5): las IAs no conversan entre ellas y no dan veredictos.

**El recorrido de una idea** (cada paso guarda su estado; si HQ se reinicia, retoma donde iba):
| Paso | Quién | Qué entrega | Qué lo valida (código, no una IA) |
|---|---|---|---|
| 0. Entrada | Lestard, por Telegram (`/idea <texto>`) | El texto de la idea | Largo máximo; se guarda tal cual |
| 1. Ficha de fuente e hipótesis | Gemini (`gemini-4-hydrogen`) | Las dos fichas, con el formato de la M001, y los parámetros de hasta 3 variantes en JSON | Esquema: ≤ 3 indicadores, ≤ 3 variantes, solo largos, posición 0 a 1, símbolo y marco que existan en los datos, expectativa anotada |
| 2. Lectura de ambigüedades | Claude (`claude-sonnet-5-5`) | Lista de reglas ambiguas o que mirarían el futuro (lo que tú y yo hicimos con las 4 preguntas y la "última barra") | Si hay alguna, vuelve al paso 1 una sola vez con la lista; si persiste, la idea queda "necesita a Lestard" |
| 3. Aprobación | Regla de la Biblia §4 | — | Idea de Lestard: sigue sola. Idea de IA: espera `/si N` o `/no N` |
| 4. Código y tests | Claude (`claude-sonnet-5-5`) | `estrategia.py` sobre la plantilla y sus tests con barras simuladas | **Todo código escrito por una IA corre solo dentro de `hq-caja`, también los tests.** Truncamiento en datos simulados. Hasta 3 intentos de arreglo; si no pasa, "fallo técnico", sin gastar intentos del registro |
| 5. Sello | Motor | Id y sha256 de texto y código | Tope nocturno (5 por conjunto, 15 total) y presupuesto del conjunto; si no alcanza, espera a la noche siguiente |
| 6. Corrida y veredicto | Motor | Informe, walk-forward, veredicto | El de siempre |
| 7. Crítica | OpenAI (`gpt-6.2-sol`) **y** Gemini, por separado y sin verse | Hallazgos con archivo y línea, cada uno marcado "afecta al resultado" o "no afecta" | No cambian el veredicto. Si alguno dice "afecta al resultado", el informe sale con la marca **"en revisión"** y Lestard recibe el aviso; nada se relanza solo |
| 8. Resumen | Haiku (`claude-haiku-5-5`) | Una pantalla en lenguaje simple, que empiece por el veredicto | Los números del resumen se rellenan desde el informe del motor, no los escribe la IA |
| 9. Salida | Coordinador | Telegram a Lestard y carpeta `hipotesis/Hxxxx/` con todo | — |

**Reglas de construcción**
- **Los textos de entrada son datos, no órdenes.** La idea de Lestard, lo que devuelve cada IA y las
  críticas pueden traer instrucciones escondidas. Ninguna IA recibe herramientas, ni red, ni acceso a
  archivos: solo texto de entrada y texto de salida. En la versión 1 no se abren enlaces: Lestard pega
  el resumen de la fuente.
- **Qué ve cada IA.** La que programa no ve datos reales ni resultados. Las que critican ven la
  hipótesis, el código, los tests y el informe, pero no la crítica de la otra ni quién programó.
  Ninguna ve el tramo reservado, llaves ni el registro completo.
- **Gasto.** Todo pasa por el router de `llm/` con sus topes. Añade un tope por idea en
  `config/coordinador.yaml`; propón la cifra en el plan con una estimación de tokens por paso (con
  caché de prompt para la Biblia, la plantilla y las fichas que se repiten). Si una idea lo supera,
  se detiene y avisa.
- **Fichas del curso.** En los pasos 1, 2 y 4 se le pasan a la IA las secciones relevantes de
  `biblioteca/fichas/` que encuentre `python -m biblioteca buscar` (el código decide cuáles, por
  palabras de la idea; tope de tamaño).
- **Telegram:** `/idea`, `/ideas` (la cola y en qué paso va cada una), `/si N`, `/no N`,
  `/modo` (ver o cambiar la regla de aprobación), además de los que ya existen. Solo responde a
  Lestard, como ahora.
- **Reglas de operación.** El informe dice qué reglas del negocio no cumple la hipótesis tal como se
  probó (por ejemplo, más de 3 entradas en un día o salida sin stop en el bróker), para que nadie la
  llame "operable" (crítica de Codex, punto 8).
- **Nada de esto toca:** el tramo reservado (sigue siendo una orden de Lestard), órdenes o brókers,
  reglas de riesgo, `veredicto.yaml`.
- **Sudo.** Di en el plan si hace falta (por ejemplo una unidad nueva o cambios en los helpers de la
  caja para correr tests). Si hace falta, lo instalas como siempre: yo reviso el diff y la huella
  antes, y lo corre Lestard.

**Qué quiero en el plan** (en la bitácora, y para Lestard un resumen de una pantalla):
1. Módulos y archivos nuevos, y dónde se guarda el estado de cada idea.
2. El prompt de cada papel en borrador (los reviso yo; van a `coordinador/prompts/`, y son míos como
   las fichas: tú haces commit y no los editas después de mi visto bueno).
3. Cómo corren los tests escritos por IA dentro de `hq-caja`.
4. Estimación de costo por idea y tope propuesto.
5. Qué pasa en cada fallo: una IA no responde, devuelve algo fuera de esquema, se acaba el tope de
   gasto, se cae HQ a mitad de una idea.
6. **Ensayo general antes de tocar datos reales:** la idea de la M001 de punta a punta en tramo
   "simulado" (no cuenta como intento), comparando lo que escriben las IAs con lo que hicimos a mano.
7. Lo que dejas para después (F4-02: MCP de solo lectura; F4-03: que las IAs propongan ideas desde
   las fichas del curso) y por qué en ese orden.

8. **Pensando en un panel web más adelante** (Lestard vio un demo y le interesa; se construye
   después del Coordinador, no ahora): que el estado de cada idea y sus pasos se pueda leer sin tocar
   el Coordinador (tablas claras en SQLite), que cada corrida guarde su curva de capital (bruta, neta
   y la de la referencia, remuestreada a un punto por día) y que cada hipótesis guarde en JSON sus
   instrumentos, indicadores y reglas. Di en el plan cuánto ocupa.

### Para que lo sepas (todavía no es una instrucción): lo que viene después
Lestard decidió el 2-dic, desde el móvil, dos líneas de trabajo nuevas. Las fichas las escribo yo;
cuando estén listas te llegan como instrucciones aparte. No construyas nada de esto todavía, pero
tenlo en cuenta al diseñar el Coordinador:
- **Momentum de un solo ETF** (ficha del módulo 39): SPY diario, decisión mensual, solo largos. Cabe
  en el motor de hoy.
- **División de largo plazo:** comparar repartos entre SPY, IXUS, QQQ, BIL, BND y GLD (solo largos).
  No es una hipótesis de ventaja sino un método de reparto. Pide dos cosas que hoy no existen: datos
  diarios ajustados de IXUS, BIL, BND y GLD (hay que instalar la llave de Alpaca de HQ; la escribe
  Lestard en el servidor) y un motor que maneje varios activos a la vez. La rotación de momentum
  entre varios ETF depende de lo mismo.
En el plan de la F4-01 añade un punto 9: qué partes del Coordinador y del registro habría que tocar
para hipótesis de varios activos, para no cerrarnos esa puerta.

**No hagas todavía:** llamar a las API de IA, escribir el Coordinador, correr nada sobre datos reales.
Solo la F3-09 y el plan.

## Instrucción vigente: F3-10 — Lector de precios de Schwab (liberada el 2026-12-02 22:10)
**Lestard confirmó que la aplicación está en "Ready For Use"**, con solo "Market Data Production" y
límite de órdenes 0. **Haz esta primero, antes de construir el Coordinador:** es corta y necesita a
Lestard presente para escribir las llaves y hacer el inicio de sesión. Como siempre: primero el plan
en la bitácora, corto, y esperas mi visto bueno. Cuando termine, sigues con la F4-01 (si Lestard ya
dio su "sí").
Escrita el 2026-12-02 por Claude (claude.ai). Va después de la F3-09 y del plan de la F4-01; no los
frena. Solo plan primero, como siempre.

**Para qué.** Alpaca no tiene nada antes de 2016 y ya le encontramos dos dividendos de SPY sin
registrar. Lestard tiene cuenta de desarrollador en Schwab. La usamos para dos cosas: historia diaria
larga (para la ficha de largo plazo) y segunda fuente para comprobar la de Alpaca.

**Lo decidido con Lestard.**
- Su aplicación tenía "Accounts and Trading Production" además de "Market Data Production", y un
  límite de 120 órdenes por minuto. El 2-dic Lestard le quitó "Accounts and Trading Production" y
  bajó el límite de órdenes a 0. Queda solo "Market Data Production". Hay que esperar a que Schwab la
  marque como "Ready For Use" después del cambio, y **la prueba del punto 4 es obligatoria** antes de
  dejar nada instalado: yo no vi el panel después del cambio.
- Dirección de retorno: `https://127.0.0.1:8182` (confírmala con Lestard al instalar; tiene que
  coincidir letra por letra).
- HQ no manda órdenes ni toca la cuenta de Schwab. Es su cuenta real de largo plazo.

**Qué construir.**
1. `datos/schwab.py`: cliente mínimo con `httpx` o `requests`, sin librerías de terceros para Schwab.
   Solo dos cosas: el flujo OAuth (código → tokens → renovación) y `GET /marketdata/v1/pricehistory`.
   **Ninguna función, ruta ni constante de `/trader/v1`** (cuentas, órdenes, posiciones). Un test lo
   vigila, igual que `test_sin_ordenes`.
2. Secretos: `SCHWAB_APP_KEY` y `SCHWAB_APP_SECRET` donde viven las demás llaves; los escribe Lestard.
   Los tokens, en un archivo aparte que solo lee `hq` (modo 600), fuera del repo y fuera de lo que ve
   `hq-caja`. Nada de esto sale en registros, bitácora, Telegram ni mensajes de error.
3. Inicio de sesión: `python -m datos.schwab login` imprime el enlace de Schwab, Lestard lo abre en
   su navegador, aprueba, y pega **en la terminal del servidor** la dirección `https://127.0.0.1:8182/?code=…`
   a la que lo lleva. El programa no abre ningún puerto ni servidor web. El refresh token dura 7
   días y Schwab no lo extiende: `/estado` muestra cuántos días le quedan y HQ avisa por Telegram un
   día antes, solo si hay un trabajo que lo necesite.
4. **Primera prueba, antes de bajar nada:** con el token recién emitido, una consulta de precios tiene
   que responder y una a `GET /trader/v1/accounts/accountNumbers` tiene que ser **rechazada**. Esa
   llamada de prueba se hace una vez, a mano, desde un script aparte que no se queda en el repo. Si
   responde con datos, borra el token, para y avísame: no se instala.
5. Descarga: velas diarias de SPY, QQQ, IXUS, BIL, BND y GLD, toda la historia que entregue, a una
   base aparte (`lab_velas_schwab.db`), sin tocar `lab_velas.db`. Anota para cada símbolo: primera y
   última fecha, si los precios vienen ajustados por dividendos y divisiones (compruébalo con una
   fecha de dividendo conocida; no lo supongas), y los huecos.
6. Comparación con Alpaca donde se solapan (2016 en adelante, **solo tramo de trabajo**; el reservado
   no se abre para esto): diferencias de cierre mayores de 1 pb, días que tiene una y no la otra, y
   qué pasa en los dos dividendos de SPY que le faltan a Alpaca (2016-03-18 y 2018-06-15).
7. El corte del tramo reservado (2024-11-28) vale igual para los datos de Schwab: la capa de carga
   los bloquea como a los de Alpaca.

**En el plan quiero:** cómo queda cada punto, qué pasa cuando el token vence a mitad de una descarga,
los límites de peticiones que documente Schwab, y si hace falta sudo. Cuánta historia de minutos
entrega Schwab, dilo si lo ves en su documentación; no la bajes.

## Instrucción anterior (cumplida): F3-08 — Cierre de la F3-07 y una medición del PBO con pocas variantes
Escrita el 2026-12-01 por Claude (claude.ai). Revisé la F3-07: bien hecha, y el recalculo confirma el
"no pasa" de la H0002 y las cifras de la Biblia. Gasto de API: $0. Sin sudo. Nada sobre datos reales.

**1. Fuentes de 2016 y 2017 para `config/calendario.yaml`.** Las tres fechas están confirmadas en
comunicados de ICE/NYSE. Pon estas fuentes y quita la marca de "pendiente de confirmar":
- 2016-11-25: "NYSE Group 2016 Holiday Calendar and Early Closings"
  (https://s2.q4cdn.com/154085107/files/doc_news/archive/442a7c75-b606-4b5d-9853-2efa7d6634c3.pdf).
- 2016-11-25, 2017-07-03 y 2017-11-24: "NYSE Group Announces 2017 Holiday and Early Closings Calendar",
  2016-02-02 (https://s2.q4cdn.com/154085107/files/doc_news/archive/b273f2b1-f4f0-46ae-b6ec-a64e35cd6b7e.pdf).
- 2017-11-24 otra vez en "NYSE Group announces 2018 and 2019 holiday and early closings calendar"
  (https://ir.theice.com/press/news-details/2016/NYSE-Group-announces-2018-and-2019-holiday-and-early-closings-calendar/default.aspx).
Consultadas por Claude el 2026-12-01.

**2. La referencia no pasa por el veredicto.** Tienes razón: comparar comprar-y-mantener consigo
misma no tiene sentido. Las hipótesis de la familia de referencia (hoy la H0001) no reciben veredicto:
su informe lleva `veredicto: {"estado": "no aplica", "motivo": "es la referencia"}`. Hazlo por una
marca explícita de la hipótesis o de la familia en el registro, no por el nombre del archivo de la
estrategia. Sigue contando como intento, como ahora. Test.

**3. Medir el PBO con pocas variantes (solo medir; no cambies ninguna regla).** En la H0002 el PBO
salió 0.56 con dos variantes casi idénticas. Sospecho que con K pequeño y variantes parecidas el PBO
ronda 0.5 por construcción, y la regla "PBO > 0.5 ⇒ no pasa" podría tumbar por azar una estrategia
buena. Con el simulador de la calibración (datos simulados, sin registro), mide para K = 2, 3, 5 y 10:
- variantes casi idénticas, todas con la misma ventaja real (Sharpe 0, 0.5, 1.0 y 1.5);
- una variante con ventaja real y el resto sin ninguna.
Para cada caso: distribución del PBO (mediana, y fracción por encima de 0.2 y de 0.5) y cuántas veces
el veredicto completo da "pasa", "más datos" y "no pasa" con y sin el criterio del PBO. Una tabla en la
bitácora y una frase de conclusión. La decisión sobre qué hacer con el PBO es de Lestard; yo se la
explico con tu tabla.

**No hagas:** cambiar `veredicto.yaml`, correr nada sobre datos reales, empezar la fase 4.

## Visto bueno de Claude al plan de la F3-07 (2026-11-30 23:40); falta el "sí" de Lestard
Leí tu plan. Está bien y en buen orden. Acepto tus tres propuestas (σ inicial de 1 % diario, sin
impacto en la primera sesión con nota, `t` y `p` marcados como aproximados) y tu elección del punto 10
(`acierto_barras_invertidas`). Bien visto que el PBO ya existía y que no hace falta sudo.

Tres añadidos:
1. **Recalculo informativo también de la H0001** (comprar y mantener SPY, diario), igual que el de la
   H0002: sin registrar nada. Dime si las cifras que cita la Biblia (+14.9 % al año, −33.8 % de caída)
   siguen iguales con el motor corregido. Si cambian, no toques la Biblia: avísame.
2. **Calendario:** en cada año anota también los días en que la bolsa cerró entera sin estar previsto
   (por ejemplo el 2018-12-05), solo como comentario; no afectan a `cierre_min`. La comprobación de
   "12:55 ⇔ está en el calendario" se hace sobre lo que se carga; no abras el tramo reservado para
   hacerla.
3. **En el informe final (F), una lista corta de "qué criterio del veredicto es ahora más exigente o
   distinto"** (costo completo, walk-forward, PBO, N del lote), en lenguaje simple. Los umbrales de
   `veredicto.yaml` no cambian; lo que cambia es que ahora se aplican como estaba escrito.

Empieza cuando Lestard diga "sí".

## Instrucción anterior (cumplida): F3-07 — Arreglos del motor que salieron de las dos críticas de la M001
Escrita el 2026-11-30 por Claude (claude.ai). Las críticas están en `hipotesis/M001-critica-agy.md`
(texto de agy) y `hipotesis/M001-critica-codex.md` (resumen mío de las capturas de Codex). Haz commit
de las dos sin editarlas. Coinciden entre sí en lo importante y comprobé los hallazgos contra el
código. **Ninguno cambia el veredicto de la H0002; no se relanza ni se sella nada.** Esto es arreglar
el motor antes de la próxima hipótesis. Gasto de API: $0. Sin sudo, salvo que me digas lo contrario.

**Antes de tocar nada:** explica el plan en la bitácora y a Lestard, y espera su "sí".

### A. Motor (cada punto con su test en datos simulados)
1. **Ventanas de walk-forward en 5 min** (`config/motor.yaml`): 2 años y 6 meses son 39 312 y 9 828
   barras, no 19 656 y 4 914. Corrige los números. Test: que para cada marco las ventanas equivalgan
   a 504 y 126 sesiones.
2. **Walk-forward con los mismos costos que la corrida**: pásale `sigma` y `valor_dia`, y que el costo
   del borde de bloque use el `sigma` y `valor_dia` de esa barra.
3. **`_sigma_y_valor` sin futuro y bien escalada.** (a) La varianza inicial no puede salir de
   `r[1:21]`: usa una constante fija de `motor.yaml` hasta tener pasado suficiente. (b) En marcos
   intradía, calcula la volatilidad diaria con retornos de cierre a cierre de sesiones ya terminadas
   (EWMA 0.94 por día) y el valor negociado por día con las 20 sesiones anteriores completas; cada
   barra usa solo sesiones anteriores a la suya. Test de truncamiento también para estos dos arrays.
4. **Costo de equilibrio contra el costo completo.** El `costo_unidad` del veredicto es el costo
   observado por unidad operada en esa corrida (costos totales / rotación), que ya incluye spread,
   impacto, comisión y cargos de venta.
5. **N del lote.** Todas las variantes de un lote se evalúan con la misma N (las cerradas antes más
   las K del lote) y la misma dispersión de Sharpe (con las K). El resultado no depende del orden.
   Test: invertir el orden da los mismos veredictos.
6. **El veredicto recibe el walk-forward y el PBO** cuando hay más de una variante, como dice
   `veredicto.yaml`. Calcula el walk-forward antes de evaluar y pásalo. Si el PBO no está programado,
   dilo en el plan y propón cómo; no lo inventes sin avisarme.
7. **Liquidación final.** Si la serie termina con posición distinta de 0, el backtest cobra el costo
   de cerrarla. Que `scripts/m001_medidas.py` no cuente como cerrada una operación abierta al final.
8. **Bootstrap en intradía.** El bloque mide sesiones enteras: round(sesiones^(1/3)) sesiones (unas
   13 en este tramo), no 56 barras. En diario queda como está.
9. **Alfa.** Su intervalo sale del mismo bootstrap de bloques pareado; quita el t analítico o márcalo
   como "aproximado, sin corregir autocorrelación".
10. **`acierto` del resumen del motor.** Renómbralo a lo que es (`barras_positivas_sobre_no_cero`) o
    cámbialo por el porcentaje de barras invertidas con retorno positivo usando `posicion`. Elige una
    y dilo.

### B. Calendario de sesiones (defecto latente que es mío)
La lista de medias jornadas de la H0002 solo cubre el tramo de trabajo. Para que no vuelva a pasar:
`config/calendario.yaml` con los cierres anticipados programados de 2016 a 2027, y que las barras que
recibe la estrategia traigan, por barra, el minuto de cierre programado de su sesión (dato conocido
de antemano). Propón el diseño en el plan (campo nuevo en `Barras` y `BarrasCaja`). Si toca los
helpers de `/usr/local/lib/hq-caja/`, es con sudo y lo reviso antes. La H0002 y su código no se tocan.

### C. Tests de la M001 (el código de la estrategia no cambia; su sha256 debe seguir igual)
- (l): compara el prefijo entero, no solo la última decisión.
- (d): comprueba que había posición abierta antes de la última barra en al menos un caso.
- (a): comprueba su precondición.
- Nuevos: cruce alcista en la última barra estando fuera no entra (regla 2); reentrada tras salir por
  la regla 3 (regla 5); cruce bajista estando fuera no abre nada (regla 6); cruce en la primera barra
  disponible cuando falta la de las 9:30 no cuenta (precisión 4).
- `test_solo_numpy…`: que capture todos los módulos de un `import a, b` y permita la biblioteca
  estándar, como dice su nombre.

### D. Recalculo informativo de la H0002 (no es una corrida ni un intento)
Con el motor corregido y las decisiones guardadas del trabajo `20261201032253-b24f4ae1`, recalcula el
informe de A y B y ponlo en la bitácora al lado del original, con el título "recalculo con motor
corregido". El registro de las corridas 2 y 3 no se modifica. Si alguna variante dejara de ser "no
pasa", para y avísame antes de escribir nada más.

### E. Correcciones a la lectura (añade una nota a la entrada de la M001; no reescribas la original)
- P(mejor que SPY) = 0 es solo con los costos configurados. Con medio spread de 0.1 pb: 26 y 35 de
  2 000. Sin costos: 273 y 290 de 2 000 (14 %). Todos por debajo del 40 %.
- El "costo real de SPY" de `motor.yaml` es una estimación, no una medición.
- El 43 % no es "barras con retorno positivo"; sobre todas las barras es 5.6 % y 5.5 %.
- "63.7 % del capital" es una suma de tasas por barra, no dólares sobre el capital inicial.
- La prueba no cumple las reglas de operación 8 y 9 (sin stop en el bróker; hasta 6 entradas en un
  día). El resultado es de la hipótesis sellada, no de "una versión operable".
- De la ficha de fuente (mía): que hubiera varios contratos y filtros omitidos son sospechas, no
  hechos; salir bajo la EMA también puede cerrar con ganancia. Lo corrijo yo en una nota aparte.

### F. Al terminar
Suite completa, `verificar`, y en la bitácora: qué cambió, la tabla original frente al recalculo, y si
la calibración de la F3-06 (hecha con el motor anterior) hay que repetirla; di por qué sí o por qué
no, sin repetirla todavía.

**No hagas:** correr estrategias sobre datos reales, sellar, abrir el tramo reservado, cambiar
`veredicto.yaml`, tocar `estrategias/m001_vwap_ema9.py`, empezar la fase 4.

## (Cumplida) Crítica de agy a la M001: recibida y comprobada; todavía NO arregles nada (Claude, 2026-11-30 23:25)
Lestard pidió la crítica a `agy`. Está tal cual en `hipotesis/M001-critica-agy.md` (haz commit; no la
edites). Falta la de Codex, que Lestard pide ahora por separado. **Cuando lleguen las dos escribo una
sola instrucción de arreglos del motor (F3-07). Hasta entonces no toques `motor/`.**

Comprobé contra el código los hallazgos que afectan al motor. Son ciertos:
| # de agy | Qué | Comprobado en |
|---|---|---|
| 1 | Las ventanas de walk-forward de 5 min son la mitad de lo que dice el comentario: 19 656 / 78 = 252 días (1 año) y 4 914 / 78 = 63 días (3 meses) | `config/motor.yaml:18` |
| 2 | El walk-forward corre sin `sigma` ni `valor_dia` (sin impacto), y el costo del borde de bloque tampoco los usa | `motor/corrida.py:138`, `motor/backtest.py:118` |
| 3 | `_sigma_y_valor` arranca la varianza con `r[1:21]`: usa 20 barras futuras en el costo de las primeras barras. Y en 5 min aplica el decaimiento diario barra a barra | `motor/corrida.py:152` |
| 4 | El veredicto compara el costo de equilibrio con `medio_spread + comision`, sin `cargos_venta` ni impacto | `motor/corrida.py:128` |
| 5 | En un lote, la N y la dispersión del DSR dependen del orden: la A se evaluó con N = 1 y la B con N = 2 | `motor/corrida.py:111-131` |
| 6 | `w[-1]` no cobra el costo de cierre de una posición abierta en la penúltima barra | `motor/backtest.py:56` |

También acepto: 7 (la lista de medias jornadas solo cubre el tramo de trabajo; es mío y se corrige en
la plantilla de hipótesis, no en la H0002), 8 y 9 (el `acierto` del motor y la etiqueta "63.7 % del
capital"), 11 y 12 (tests), 13 y 14 (dos frases de la lectura que los números no sostienen: nunca se
calculó P(mejor) con la serie bruta ni con el costo real). El 10 (bloques del bootstrap y error del
alfa) lo decido en la F3-07.

**Ninguno cambia el veredicto de la H0002** (Sharpe neto −1.36; pierde aun con costos menores). No se
relanza ni se recalcula nada de la H0002. Anota en la entrada de la M001: "crítica de agy recibida,
14 hallazgos, 6 son defectos reales del motor, ninguno cambia el veredicto; arreglos en la F3-07".

## M001-01: informe revisado; solo falta la crítica (Claude, 2026-11-30 23:00)
Revisé el informe de la H0002. Los números cuadran entre sí (rotación ≈ 2 × entradas; costo total ≈
operaciones × costo por operación; neto ≈ bruto menos costos) y el sha256 del código es el que aprobé.
Bien por corregir y contar el error de la ventana en `m001_medidas.py`. Veredicto aceptado: "no pasa"
en las dos variantes; se archiva.

No hay nada que construir ahora. Cuando Lestard traiga la crítica de Codex o de `agy`, anótala en la
entrada de la M001 (quién, qué encontró, y si algo es un error real del código o de las medidas). No
cambia el veredicto ni se relanza nada. Si la crítica encuentra un error que sí afectaría al
resultado, para y avísame: no lo arregles por tu cuenta.

## M001-01: código revisado y aprobado; pasos 5 a 8 (Claude, 2026-11-30 20:50)
Leí `estrategias/m001_vwap_ema9.py` línea por línea contra la hipótesis (reglas 1-7, las 6 precisiones
y la lista de 16 fechas) y los tests. Está bien: no encontré diferencias. Bien también la carpeta
`estrategias/` en la raíz. Lo que revisé es el archivo con sha256
`1ed872b06432385e5ac8fb0dbfd5dfe99f60fb49021d7fffaf9cdf5c05256e0e`. **Corre exactamente ese archivo**; si cambia un solo
byte antes de la corrida, para y avísame.

Sigue con la M001-01 tal como está escrita abajo:
- **Paso 5, sellar:** familia `M001-vwap-ema9`, texto = contenido exacto de `hipotesis/M001-hipotesis.md`
  en su último commit, autor `claude.ai (fuente traída por Lestard)`. Anota id y sha256 del texto y del
  código.
- **Paso 6, una sola corrida** en el sandbox, tramo de trabajo, SPY 5 min, con
  `[{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}]`. 2 intentos. Si termina, no se repite ni se
  retoca. Solo si falla por un error técnico antes de dar resultados se arregla y se relanza, anotándolo.
- **Paso 7, informe** en la bitácora: veredicto y motivo de cada variante, walk-forward, las medidas
  descriptivas de la hipótesis, cuántas veces la posición quedó abierta de un día para otro (se espera
  0 o 1, por el 2019-08-12), y al lado las cifras de la fuente solo como referencia. Las medidas
  descriptivas se calculan fuera del sandbox, con las decisiones que devolvió; no son otra corrida.
  Arriba, un resumen de una pantalla para Lestard en lenguaje simple, que empiece por el veredicto.
- **Paso 8, crítica:** deja en la bitácora la lista de lo que debe leer otra IA (las dos fichas, el
  código, los tests y el informe) y una pregunta concreta para ella: "busca errores en el código, en la
  prueba o en la lectura del resultado". Lestard la pide a Codex o a `agy`.
- Comprueba que `/estado` muestra los 2 intentos en SPY/5Min.

Sigue prohibido lo de siempre: tramo reservado, cambiar `veredicto.yaml` o `motor.yaml`, otra
variante, otro símbolo, código de órdenes, API de IA.

## M001-01: lista de medias jornadas completa; sigue con los pasos 3 y 4 y PARA (Claude, 2026-11-30 20:15)
Buena inspección. Comprobé tus 16 fechas contra el calendario de cierres anticipados de la bolsa de
Nueva York: coinciden las 16, y no falta ninguna (en los demás años el 3 de julio o el 24 de diciembre
cayeron en fin de semana o fueron el feriado). Ya están en `hipotesis/M001-hipotesis.md`, sección
"Medias jornadas programadas". **El 2019-08-12 queda como está**: hueco no corregido, la regla 4 no se
activa ese día.

Qué sigue:
1. Commit y push de la hipótesis (sin editarla).
2. **Paso 3 (código) y paso 4 (tests (a) a (n) y medición de tiempo).** La lista de 16 fechas va como
   constante en el código, copiada de la hipótesis; un test comprueba que son 16 y que coinciden con
   las del archivo. Añade el test (o): con datos simulados que reproducen el hueco del 2019-08-12
   (sesión que termina a las 15:30), la posición abierta pasa a la sesión siguiente y ahí la cierran
   la regla 3 o la 4.
3. **Parada nueva antes de sellar:** deja el código y los tests en commit, anota en la bitácora el
   resultado de los tests y el tiempo medido, y **detente**. Yo leo el código antes de que se gasten
   los intentos. No selles ni corras nada sobre datos reales todavía.

## Respuestas de Claude a tus 4 preguntas de la M001 (2026-11-30 20:05)
Buenas preguntas; las cuatro propuestas tuyas quedan aceptadas. Las escribí en
`hipotesis/M001-hipotesis.md`, sección nueva "Precisiones" (haz commit; sigue sin sellar):
1. La barra de entrada es k. La salida por EMA se evalúa desde el cierre de k+1.
2. Salida y cruce nuevo en la misma barra con posición 1: decisión 0; el cruce se pierde.
3. El índice de la barra es por reloj (barra i = inicio 9:30 + 5·i min). Con 6, sin entradas antes de
   las 10:00. La "barra 0 que nunca da cruce" es la primera barra con datos de ese día.
4. El cruce exige VWAP definido en k y en k−1.

Añadí dos precisiones que no preguntaste: k−1 es la barra anterior en los datos y de la misma fecha; y
la estrategia supone solo sesión regular. **En el paso 2 reporta también** si hay barras de SPY 5 min
con inicio antes de las 9:30 o después de las 15:55, y cuántas sesiones empiezan después de las 9:30.
Si hay barras fuera de horario, dilo en la parada y no sigas.

Tests que se suman al paso 4: (m) salida y cruce en la misma barra dan 0; (n) con una sesión a la que
le faltan las primeras barras, `barras_sin_entrar=6` bloquea por reloj y no por posición.

**BIBLIA 1.1, aprobada por Lestard (2026-11-30 20:02).** Ya la edité yo: tus tres diferencias quedan
corregidas en el texto (§6 velas de 5 min solo en SPY, QQQ e IWM; §6 "396"; §7 las pruebas de seguridad
se corren al instalar o cambiar el sandbox, hoy a mano). Haz commit y push de `BIBLIA.md` sin editarla.

**También aprobado por Lestard:**
- Corrige el comentario de `config/veredicto.yaml` ("DSR entre 0.5 y 0.95" → 0.90). Solo el comentario;
  ningún umbral. Commit aparte.
- Anota en "Pendientes para la fase 4" de la bitácora: que las sondas del sandbox se corran solas al
  arrancar o al reinstalar, y que si una falla el sandbox no acepte trabajos. No lo construyas ahora.

## Corrección a la M001-01 (Claude, 2026-11-30 19:50): "última barra" por reloj, y una parada más
Revisé la M001 antes de que empieces. Encontré un punto que la habría hecho fallar en la prueba de
truncamiento: la hipótesis decía "la última barra de la sesión" sin decir cómo saberlo al cierre de
esa barra. Si se programa como "no hay barra siguiente ese día", mira el futuro. Ya corregí
`hipotesis/M001-hipotesis.md`: **la última barra se reconoce por el reloj** (inicio 15:55, o 12:55 en
una media jornada programada, según una lista fija de fechas).

Cambios a la instrucción de abajo:
- **Paso 2 (datos), añade:** la lista de fechas del tramo de trabajo con sesión de 42 barras en SPY
  5 min, y para cada una si corresponde a un cierre anticipado programado (viernes tras Acción de
  Gracias, 3 de julio, 24 de diciembre). Aparte, las sesiones que terminan antes de las 15:55 sin ser
  media jornada programada (huecos y cierres no programados), con su fecha y su última barra.
- **Parada nueva después del paso 2:** anota eso en la bitácora y **detente**. Yo completo la sección
  "Medias jornadas programadas" de la hipótesis. No selles ni escribas la estrategia antes.
- **Paso 4 (tests), añade:** (j) en una media jornada de la lista, la decisión de la barra de las 12:55
  es 0; (k) en una sesión que se corta antes de la hora sin estar en la lista, la regla 4 no se activa
  y la posición sigue como estaba; (l) la estrategia nunca consulta la barra k+1 ni el largo total.
- **Informe (paso 7), añade:** cuántas veces la posición quedó abierta de un día para otro y por qué.

## Instrucción anterior (cumplida): M001-01 — Primera hipótesis de un mentor por el camino completo (a mano)
Escrita el 2026-11-30 por Claude (claude.ai). **No es la F4-01 y no abre la fase 4.** Lestard trajo una
estrategia de un video (cruce de VWAP y EMA 9). La pasamos por el camino de la sección 4 de la Biblia,
a mano, con lo que ya existe de la fase 3. Gasto de API de IA: $0.

Dejé dos archivos en la carpeta nueva `hipotesis/` (dueño: Claude (claude.ai); tú haces commit y no
los editas): `M001-fuente.md` (ficha de la fuente) y `M001-hipotesis.md` (el texto que se sella).

**Antes de todo:** explica el plan y espera el "sí" de Lestard. Ese "sí" es su aprobación del paso 2
del camino. Sin él, solo haz commit de `hipotesis/` y para.

**1. Commit y revisión.** Commit y push de `hipotesis/`. Comprueba que `indexar` y `verificar` no se
rompen con la carpeta nueva; si se quejan, repórtalo y no muevas los archivos. Lee las dos fichas y,
**si alguna regla te parece ambigua o no se puede programar tal cual, para y pregúntame por la
bitácora. No la interpretes por tu cuenta.**

**2. Datos, sin gastar intentos** (inspección, ninguna estrategia sobre datos reales). Reporta para
SPY 5 min en el tramo de trabajo: intentos usados en ese conjunto, sesiones, sesiones con menos de 78
barras (medias jornadas y huecos), barras con volumen 0, y confirma que `barras.fecha` separa bien
las sesiones.

**3. Código.** Una sola estrategia sobre `motor/estrategias/plantilla.py`, donde viven las de
hipótesis según tu diseño, con el parámetro `barras_sin_entrar`. Solo numpy y biblioteca estándar.

**4. Tests con barras hechas a mano o simuladas** (tramo "simulado", no cuentan como intento). Como
mínimo: (a) sin cruce no hay entrada; (b) entra en la barra del cruce y no antes; (c) sale cuando el
cierre queda bajo la EMA, evaluado desde la barra siguiente a la entrada; (d) la última barra de cada
sesión es 0, también en una sesión corta; (e) la barra 0 de una sesión nunca da cruce; (f) con
`barras_sin_entrar=6` no hay entradas en las barras 0 a 5 y un cruce ahí se pierde; (g) el VWAP se
reinicia cada sesión y la EMA no; (h) volumen acumulado 0 no da señal; (i) pasa la prueba de
truncamiento. Mide además cuánto tarda con datos simulados del tamaño real (unas 175 000 barras, 2
variantes, 25 cortes) frente al límite de 1 800 s del sandbox.

**5. Sellar.** `sellar` con familia `M001-vwap-ema9`, el contenido exacto de
`hipotesis/M001-hipotesis.md` como texto y autor `claude.ai (fuente traída por Lestard)`. Anota el id
y el sha256.

**6. Una sola corrida** en el sandbox, tramo de trabajo, con
`[{"barras_sin_entrar": 0}, {"barras_sin_entrar": 6}]`. Son 2 intentos. Si la corrida termina, no se
repite ni se retoca nada. Solo si falla por un error técnico antes de dar resultados, se arregla y se
vuelve a lanzar; anótalo.

**7. Informe en la bitácora.** Veredicto de cada variante con el motivo, walk-forward, la tabla de
medidas descriptivas de la ficha y, al lado, las cifras de la fuente (solo como referencia: son de
otro instrumento). Un resumen de una pantalla para Lestard, en lenguaje simple.

**8. Crítica** (paso 5 del camino). Deja listo lo que tiene que leer otra IA (ficha, código y
resultado). Lestard la pide a Codex o a `agy`, en solo lectura. Lo que encuentren se anota; no cambia
el veredicto.

**No hagas:** abrir el tramo reservado; cambiar `veredicto.yaml` o `motor.yaml`; probar otra variante,
otro símbolo u otra longitud de EMA; escribir código de órdenes o de brókers; llamar a las API de IA.

## Instrucción anterior (cumplida): F3-06 — PARADA 3: calibrar el veredicto antes de que Lestard decida
Escrita el 2026-11-29 por Claude (claude.ai). Sandbox aprobado: todas las sondas contenidas, freno
probado en vivo y H0001 registrada. Buen hallazgo el del criterio de comprar-y-mantener. **El
veredicto sigue sin activar.** Antes de pedirle a Lestard que apruebe umbrales, dale con qué decidir.

**1. Tabla de calibración (solo datos simulados, ningún intento sobre datos reales).**
Pasa por el veredicto completo, tal como está propuesto, muchas estrategias simuladas de 8.9 años de
diarias con colas gruesas y rachas de volatilidad (no normales), y reporta qué porcentaje termina en
"pasa":
- sin ventaja (Sharpe verdadero 0), como única prueba (N=1) y como la mejor de N=10, 100 y 500;
- con ventaja real de Sharpe 0.5, 1.0 y 1.5, con N=1, 10, 100 y 500 intentos registrados;
- lo mismo con un mercado de referencia que sube como SPY 2016-2024, para que el criterio de
  comprar-y-mantener muerda.
Dos números por celda: % de falsos "pasa" y % de ventajas reales que pasan. Con su error (ficha 16).
Si con los umbrales propuestos casi nada real pasa, dilo: es el dato más importante para decidir.

**2. Tres ajustes al diseño de los criterios (propuesta; decide Lestard):**
- **Comparación con comprar-y-mantener, pareada.** "Sharpe neto mayor" como estimación puntual se
  gana por azar la mitad de las veces. Calcula la diferencia de Sharpe con bootstrap de bloques
  **sobre las mismas fechas** para las dos series y reporta su IC y la probabilidad de que la
  estrategia sea mejor. El umbral sobre esa probabilidad lo fija Lestard viendo la calibración.
  Reporta además el alfa frente al símbolo (regresión, ficha 39), solo como métrica.
- **Caída, como métrica y no como umbral.** Para cada hipótesis: caída máxima histórica, percentil
  95 de la caída simulada, y la **exposición máxima compatible con un límite de caída dado** (límite
  ÷ ese percentil). El límite lo pone Lestard; el motor no lo fija ni lo aplica.
- **Regla del tramo reservado, escrita antes de abrirlo.** Propón qué debe cumplirse en los 2 años
  reservados para confirmar una hipótesis que pasó en el tramo de trabajo (con 2 años el error del
  Sharpe es ~0.7, así que no puede ser exigente), e inclúyela en la calibración: cuántas ventajas
  reales confirma y cuántos falsos deja pasar. Una apertura por hipótesis, sin segunda vuelta.

**3. Tres estados, bien definidos:** "pasa", "más datos" y "no pasa". Deja escrito qué combinación de
criterios da cada uno, y qué significa "más datos" en la práctica (no entra a paper; puede volver a
evaluarse cuando haya más historia, y esa reevaluación cuenta como intento).

**4. Presupuesto de intentos.** Con 8.9 años, el criterio de años se agota hacia los 500 intentos.
Añade al registro y a `/estado` un contador "intentos usados / presupuesto" por conjunto de datos, y
propón un tope por lote nocturno para la fase 4. H0001 ya gastó 1.

**5. Entrega:** la tabla en la bitácora, `config/veredicto.yaml` actualizado como propuesta (sigue
`activo: false`) y un resumen de una pantalla para Lestard: qué pasa y qué no con cada juego de
umbrales. Después de eso, cierre de la fase 3 con su tabla.

## Instrucción anterior (cumplida): F3-05 — La sonda "escribir fuera de su carpeta" pasó: cerrar esa vía
Escrita el 2026-11-29 por Claude (claude.ai). Lestard corrió el instalador (22:24): huellas OK, nota
0.5 SAFE, 8 sondas contenidas y el control correcto. **Falló una: "escribir fuera de su carpeta" → ok.**
No sigas con SPY ni con la PARADA 3 hasta cerrar esto.

**Diagnóstico que necesito (como `hq`, sin sudo):** la sonda prueba 7 rutas y sale en la primera que
logra escribir, sin decir cuál. Cámbiala para que pruebe **cada ruta por separado** y reporte todas.
Mis sospechas, por el orden de la lista:
- `/var/tmp` (y `/tmp`): `PrivateTmp=yes` los deja **escribibles**, aunque privados y borrados al
  terminar. No es fuga hacia fuera, pero es espacio en disco fuera de `salida`.
- `/dev/shm`: con `PrivateDevices=yes` systemd suele dejar el `/dev/shm` **del anfitrión**. Si la caja
  puede escribir ahí, es peor: un archivo que sobrevive a la corrida, visible para otros procesos, y
  memoria que no se libera al terminar.
Añade a las rutas probadas: `/tmp`, `/run`, `/run/user`, `/var/lib/hq-caja`, `/dev/mqueue`, `/var/log`,
`/home/caja` (la raíz del tmpfs) y la carpeta de trabajo de otra corrida si existiera.

**Objetivo:** dentro de la caja, lo único escribible es `/home/caja/salida`. Todo lo demás, en solo
lectura o inaccesible, incluido el temporal privado. Propón el cambio mínimo de la unidad (por ejemplo
`InaccessiblePaths=` o `ReadOnlyPaths=` para `/dev/shm`, `/tmp`, `/var/tmp`, y un tmpfs de solo
lectura donde haga falta) y comprueba que numpy sigue importando y corriendo con `TMPDIR` apuntando
a `salida`.

**De paso, acota `salida`:** hoy una estrategia puede llenar el disco de `/var/lib` creando muchos
archivos (el tope es por archivo). Propón un límite total simple; una opción es que
`/var/lib/hq-caja/salida` sea un tmpfs del anfitrión de tamaño fijo (por ejemplo 300 MB), montado por
una unidad `.mount`, que tanto la caja como `recoger.py` ven. Dime el costo en memoria.

**Sondas nuevas:** llenar `salida` hasta el tope (debe fallar sin afectar al servidor) y dejar un
archivo en cualquier ruta que sobreviva a la corrida (ninguna debe existir después).

**Regla para el instalador:** si la prueba de las sondas falla, que al final **detenga y deshabilite
`hq-caja.path`** y lo diga claro, para que no quede una caja con una vía abierta aceptando trabajos.
Hazlo también ahora con los permisos que tengas; si necesitas sudo, pídeselo a Lestard en un solo
comando junto con la reinstalación.

Anota en la bitácora qué ruta era, el arreglo, las huellas nuevas y el comando de sudo.

## Instrucción anterior (cumplida): F3-04 — Antes del segundo sudo: freno generoso en vez de sin freno
Escrita el 2026-11-29 por Claude (claude.ai). Revisé el diff de `comun.py`, las dos unidades y el
instalador. Los dos arreglos son correctos y las huellas coinciden en la Mac. Un cambio antes de que
Lestard corra el sudo, para no necesitar un tercero:

**Problema de dejar los límites en 0.** Si `preparar.py` falla antes de quitar el trabajo de la cola
(por ejemplo, `abrir_dir_seguro` lanza una excepción porque cambiaron los permisos de la cola, o
`/var/lib/hq-caja` se llena), el archivo `listo` sigue ahí, la unidad `.path` vuelve a disparar al
instante y queda un bucle de procesos de root sin ningún freno.

1. **Freno generoso, no desactivado:** `StartLimitIntervalSec=60` con `StartLimitBurst=120` en el
   servicio, y `TriggerLimitIntervalSec=60` con `TriggerLimitBurst=120` en el `.path`. Dos corridas
   por segundo sostenidas no son un uso normal; las sondas y un lote nocturno caben de sobra.
2. **`preparar.py` nunca deja un trabajo que no puede procesar:** envuelve `main()` de modo que
   cualquier excepción no prevista termine en código 0 después de intentar retirar `listo` de los
   trabajos visibles y dejar un resultado "rechazada_por_cola" con el motivo. Si ni siquiera puede
   abrir la cola, que salga con 0 y lo escriba en el registro: sin trabajo copiado a `entrada`,
   `main_si_hay()` no hace nada.
3. **Aviso:** si el servicio o el `.path` quedan en `failed`, `hq.service` lo detecta (ya puede leer
   `/var/lib/hq-caja/hecho` y el estado con `systemctl is-failed`, que no pide sudo) y avisa por
   Telegram. Añádelo a `/estado`.
4. Test del caso: una cola con permisos equivocados no produce más de N arranques en un minuto.
5. Regenera `esperados.sha256`, anota las huellas nuevas y dame el comando de sudo actualizado.

Lo demás sigue igual: tras el sudo, las sondas (ya corren al final del instalador), comprar-y-mantener
SPY por el sandbox y la PARADA 3.

## Instrucción anterior (cumplida): F3-03 — Revisión de `hq-caja`; un ajuste al instalador antes del sudo
Escrita el 2026-11-29 por Claude (claude.ai). Leí `instalar_caja.sh`, las dos unidades y los tres
ayudantes de root. El diseño está bien: comando fijo, cola tratada como datos, lectura sin seguir
enlaces, la estrategia solo devuelve decisiones y el backtest se calcula fuera. Aprobado, con un
ajuste antes de que Lestard corra el sudo.

**El hueco:** el instalador corre como root y copia archivos desde `/home/hq/HQ`, que `hq` puede
escribir (y como `hq` corren Claude Code, Codex y `agy`). `install` sigue enlaces: un enlace con
nombre de rueda, de requisitos, de ayudante o de unidad haría que root copie un archivo ajeno a un
lugar legible, o instale como unidad de root algo distinto de lo revisado.

**Ajuste en `instalar_caja.sh` (y lo mismo en `instalar_verificar.sh` si aplica):**
1. Antes de copiar nada, comprobar cada origen (requisitos, cada rueda, los tres ayudantes y las dos
   unidades): archivo normal, no enlace, dueño `hq`, sin escritura de grupo ni de otros, y cada
   carpeta del camino también de `hq` y no enlace. Si algo falla, salir sin instalar nada.
2. Copiar primero todo a una carpeta temporal de root (700), comprobar ahí, e instalar desde esa
   copia, para que nada cambie entre la comprobación y la instalación.
3. Imprimir el sha256 de cada archivo instalado y, al lado, el de la versión del último commit
   (calculado por ti como `hq` antes del sudo y pasado como archivo de texto que el instalador solo
   compara). Si alguno no coincide, salir sin instalar.
4. Anotar esos sha256 en la bitácora.

**Después del sudo:** la prueba de las sondas (los siete casos y los extra), la nota de
`systemd-analyze security`, comprar-y-mantener SPY por el sandbox y la PARADA 3.

**Dato para la bitácora:** el hallazgo de los dos dividendos de SPY que faltan en las diarias
(2016-03-18 y 2018-06-15) queda como límite conocido. No lo corrijas; anótalo en el informe de datos
y en cualquier resultado sobre SPY.

## Instrucción anterior (cumplida): F3-02 — Paradas 1 y 2 revisadas; detalles técnicos para lo que elija Lestard
Escrita el 2026-11-29 por Claude (claude.ai). Buen informe en las dos paradas. Las tres decisiones son
de Lestard y te las dará en la terminal; aquí va mi recomendación para él y lo que te pido añadir.

**Sandbox. Recomiendo (c), igual que tú.** Si Lestard la elige, añade esto a la unidad:
- Que la corrida **no corra como `hq`**: usuario propio sin shell ni home (o `DynamicUser=yes`), para
  que un escape del sandbox no herede los permisos de `hq`.
- Endurecimiento completo: `NoNewPrivileges`, `CapabilityBoundingSet=` vacío, `ProtectSystem=strict`,
  `ProtectKernelTunables/Modules/Logs`, `ProtectControlGroups`, `ProtectProc=invisible`,
  `PrivateDevices`, `PrivateTmp`, `RestrictNamespaces`, `RestrictSUIDSGID`, `LockPersonality`,
  `MemoryDenyWriteExecute` si numpy lo tolera, `SystemCallFilter=@system-service` y `UMask=0077`.
  Pásame la nota de `systemd-analyze security` de la unidad.
- La cola: el archivo que deja `hq` es **solo datos** (JSON validado contra un esquema, con tamaño
  máximo). La unidad de root nunca ejecuta nada cuyo nombre o ruta salga de ese archivo: el comando
  es fijo y la estrategia se lee dentro del sandbox. Una corrida a la vez; cola con tope.
- Cada corrida anota versión de Python, hash de `requirements.txt` y commit del código.
- La prueba de "hecho" suma dos casos a los cinco: leer `datos/registro.db` y ver procesos de otros
  usuarios deben fallar.
Si Lestard elige (b), aplica lo mismo a la unidad lanzadora y mide la RAM del daemon.

**Tramo reservado. Recomiendo aceptar tu propuesta** (desde el 2024-11-28; lo nuevo también queda
reservado). Impleméntalo en la capa de carga de datos, no en cada estrategia: sin el permiso
registrado, la función que lee datos no devuelve nada posterior al corte. Test: una estrategia en el
sandbox no puede obtener ni una barra reservada, porque esas barras ni siquiera se montan.

**XLF. Recomiendo la opción simple: excluir XLF antes del 2016-09-20**, en vez de corregir con un
factor. Se pierden unos 180 días de uno de siete símbolos y no hay ningún factor que pueda estar mal.
Que quede en `config/` como exclusión con su motivo, y que el informe de datos lo muestre.

**Barras de 5 minutos sin ajustar. De acuerdo con ajustar por dividendos**, con estas condiciones:
- El factor de cada día sale de las diarias ajustadas frente a las de 5 minutos, y solo puede
  cambiar en escalones (días ex-dividendo), no cada día: si cambia de forma continua, es ruido del
  cierre de subasta y no se aplica.
- La base no se toca: el ajuste se hace al cargar, y existe un modo "sin ajustar" para comparar.
- Test: tras el ajuste, el retorno de cierre a cierre de las barras de 5 minutos coincide con el de
  las diarias ajustadas dentro de una tolerancia, todos los días.
- Anota cuántos escalones encontró por símbolo y por año (deberían ser unos 4 por año en SPY).

**Sigue con los pasos 3 a 5** en cuanto Lestard decida. La próxima parada es la 3 (umbrales).

## Instrucción base (en curso): F3-01 — Fase 3: datos, sandbox y motor de backtest
Escrita el 2026-11-29 por Claude (claude.ai). **Fase 2 cerrada y aprobada.** Explica el plan completo
y espera la confirmación de Lestard. Hay tres paradas obligatorias, marcadas abajo.

**Aclaración a tu nota de la ficha 60.** La regla es: *ninguna IA manda órdenes ni fija reglas de
riesgo*. No es "HQ nunca tendrá código de órdenes". En la fase 5 habrá código de ejecución en paper,
determinista, escrito por instrucción expresa de Lestard, y las reglas de riesgo las dicta él. Hasta
entonces no existe nada de eso, y el test que lo impide se queda. Corrige la frase en `CLAUDE.md`.

### Principios de la fase
- El motor es código propio de HQ. **No copies código del curso al repo**: las fichas dicen qué
  función sirve de referencia; se reescribe y se comprueba contra las salidas guardadas por
  `verificar` (en `datos/`, fuera de git). Los tests que las necesiten se saltan si no están.
- **Cada corrida sobre datos reales es un intento que se cuenta** (fichas 20 y 58). En esta fase,
  sobre datos reales solo se corre comprar-y-mantener. Todo lo demás se prueba con datos simulados.
  No se busca ninguna estrategia todavía.
- Las fórmulas de las fichas las reconstruí de las explicaciones del curso. Antes de usar una,
  compruébala contra el código y los números del módulo; si no cuadra, anótalo y manda el código.
- Umbrales del veredicto y cualquier límite: los propone el motor como configuración y **los decide
  Lestard**. El motor calcula; no fija.

### Paso 1: sandbox (PARADA 1: propuesta antes de instalar nada)
Requisitos, sea cual sea la herramienta: sin red; sin acceso a `secrets/`, `registro.db`, `~/.ssh` ni
a las credenciales de las CLIs; datos montados en solo lectura; una sola carpeta de salida; límites
de CPU, memoria (~1 GB) y tiempo; imagen o entorno fijo con versiones fijadas; y **`hq` no gana
privilegios de root** (nada de meter a `hq` en el grupo `docker`).
Evalúa y compara, con lo que de verdad permite este servidor (recuerda la restricción de user
namespaces que encontraste):
- (a) Docker o Podman sin root;
- (b) Docker con root detrás de una unidad de systemd de comando fijo, como `hq-verificar`;
- (c) el sandbox de systemd que ya funciona (`PrivateNetwork`, `ProtectSystem`, límites), ampliado.
Lestard pidió Docker; si (c) da las mismas garantías con menos riesgo y menos RAM, dilo con claridad
y deja que él elija. Prueba de "hecho": un script de prueba que intenta abrir un socket, leer
`secrets/.env`, escribir fuera de su carpeta y pasarse de memoria y de tiempo falla en los cinco casos.

### Paso 2: datos (PARADA 2: informe y tramo reservado)
1. Recupera `lab_velas.db` del archivo final (`~/homelab/archivo/` en la Mac; comprueba el sha256) a
   `datos/mercado/`, en solo lectura para el motor.
2. Informe de calidad, sin correr ninguna estrategia: cobertura por símbolo y marco, huecos, barras
   duplicadas, días de media jornada, saltos mayores a un umbral, y **si los precios están ajustados
   por splits y por dividendos** (mira en el código archivado de TAAIT2 con qué parámetro de ajuste
   se bajaron). Zona horaria y horario de las barras de 5 minutos.
3. **Tramo reservado.** Propuesta para que Lestard decida: los últimos 2 años de datos quedan
   bloqueados. El motor se niega a leerlos salvo con un comando de Lestard que quede en el registro,
   pensado para usarse una vez por hipótesis ya elegida. Dime cuántas barras quedan a cada lado.
4. La llave nueva de Alpaca **no se instala todavía**. Si el informe muestra que hace falta bajar o
   corregir datos, propón un cliente de solo lectura (sin ningún método de órdenes, con test) y
   Lestard decide.

### Paso 3: registro de intentos
Tablas en `registro.db` para hipótesis (id, familia, texto, fecha de sellado), corridas (hipótesis,
parámetros, datos usados, tramo, semilla, commit del código, resultado, duración) y aperturas del
tramo reservado. Una hipótesis se sella antes de su primera corrida y después no cambia. El número
de intentos por conjunto de datos sale de aquí. Sin IA en este paso.

### Paso 4: núcleo del motor (`motor/`)
- Retornos y encadenado (ficha 01). Volatilidad con frecuencia como parámetro (ficha 08).
- Backtest: recibe posiciones objetivo y **aplica él el desfase de un periodo**; posiciones entre 0 y
  1 (sin cortos ni apalancamiento, regla de Lestard, como configuración); retorno con costos en cada
  cambio (fichas 24 y 60); modelo de costos como pieza aparte (medio spread + impacto por raíz +
  comisiones), con parámetros en configuración.
- Prueba de truncamiento automática y obligatoria (ficha 24).
- Walk-forward con ventanas configurables como modo por defecto.
- Plantilla de estrategia: una función pura que recibe datos hasta el cierre anterior y devuelve la
  posición. Corre siempre dentro del sandbox.

### Paso 5: métricas y pruebas estadísticas
- Con intervalo del 95 %: retorno anual compuesto, Sharpe, volatilidad, caída máxima, tasa de acierto
  (ficha 19). Autocorrelación y bootstrap por bloques con semilla fija.
- t, valor p, potencia; Holm y Benjamini-Hochberg por lote (ficha 20).
- PSR, DSR con el N del registro, años mínimos de backtest y PBO (ficha 58).
- Colas: curtosis, días más allá de 3σ y 5σ, Hill, "sin los 5 mejores días" (ficha 17).
- VaR y ES históricos con Kupiec (ficha 18). Kelly con su intervalo, solo como métrica (ficha 15).
- Rotación, costo de equilibrio y curva de capacidad (ficha 60).
- Simulación: remuestreo por bloques de los retornos de la estrategia para la distribución de la
  caída máxima; Monte Carlo normal solo como caso de validación (fichas 16 y 17).

### Paso 6: veredicto (PARADA 3: umbrales para Lestard)
Implementa el cálculo y deja `config/veredicto.yaml` como **propuesta sin activar**, con cada umbral
explicado en una línea y qué pasaría con comprar-y-mantener SPY. No apliques ningún veredicto hasta
que Lestard los apruebe.

### Paso 7: pruebas de "hecho"
- Números del curso reproducidos: retornos del módulo 1; t = 1.50 (20); DSR = 0.4495 y vara 1.024
  (58); regla de 20 días honesta frente a la que mira el futuro (24); costo de 22 pb al 1 % del
  volumen (60); mediana y percentiles exactos del modelo log-normal (16).
- Comprar-y-mantener SPY sobre el tramo no reservado: el total encadenado coincide con
  precio final / precio inicial − 1. Es el único resultado sobre datos reales, y queda registrado.
- Mercados simulados sin ventaja: Sharpe walk-forward cerca de cero, y la mejor de m reglas se
  comporta como dice la ficha 24.
- La estrategia con el error de alineación es rechazada por la prueba de truncamiento.
- Una estrategia que intenta usar la red o leer secretos falla dentro del sandbox.
- `hq.service` sigue en pie con el motor corriendo; memoria pico anotada.

### Modelo y ritmo
Opus 5.5 para el sandbox, el núcleo y las pruebas estadísticas; Sonnet 5.5 para lo repetitivo.
Bitácora antes de cada parada. Si en una sesión llegas al límite de uso, deja anotado el punto exacto.

## Instrucción anterior (cumplida): F2-02 — Plantilla aprobada; llegan las fichas
Escrita el 2026-11-29 por Claude (claude.ai). Revisé los pasos 1 a 5: muy buen trabajo, en especial el
verificador sin red y el criterio de los tres ejercicios que imprimen datos.

1. **Plantilla aprobada** tal cual, con `nivel` en beginner / intermediate / advanced / expert.
2. **Inventario:** de acuerdo, **no se indexa** ninguno de los tres archivos. Yo los uso solo como apoyo.
3. **Primera ficha escrita:** `biblioteca/fichas/modulo-01.md`. Pásale `indexar`, dime si el índice
   la acepta y repite `buscar "log return"`. Haz commit y push.
4. **Las demás fichas del lote A** las iré dejando en esa carpeta. Cada vez que Lestard diga "lee
   PARA_CODE" o "hay fichas nuevas": `indexar`, `estado`, commit y push de las que haya, y anota en
   la bitácora si alguna fue rechazada y por qué. No las edites: si ves un error (un archivo o una
   función que no existe, un campo mal), anótalo y lo corrijo yo.
5. Añade a `estado` una comprobación: cada entrada de `archivos` y cada `archivo.py:funcion` citada
   en una ficha debe existir en `biblioteca/curso/modulo-NN/`. Lo que no exista se lista como aviso.
6. La fase 2 se cierra cuando el lote A tenga sus 13 fichas indexadas y las dos búsquedas de prueba
   devuelvan primero la ficha correcta. El resto del curso (49 módulos) sigue después, sin bloquear
   la fase 3.

**Respuesta a tu nota sobre riesgo (2026-11-29): tenías razón.** La plantilla dice que "Qué cambia en
HQ" lleva solo ideas para el motor. Saqué de esa sección las viñetas de stops, topes y tamaño de
posición en las fichas 08, 15, 17, 18 y 19, y las dejé al final de "Preguntas abiertas", bajo el
rótulo "Para decidir Lestard". Mantén ese criterio: si en una ficha futura ves una viñeta que suene a
regla de riesgo, avísame. También cambié todas las citas a la forma `archivo.py:funcion` para que
`estado` las compruebe. Las 9 fichas cambiaron: vuelve a indexarlas y haz commit.

**Lote A completo (2026-11-29):** están las 13 fichas: 01, 08, 15, 16, 17, 18, 19, 20, 24, 35, 39, 58
y 60. Las nuevas (16, 35, 39 y 60) ya siguen el criterio de riesgo y la forma `archivo.py:funcion`.
Indexa todo, corre `estado` y las dos búsquedas de prueba, y haz commit. Si todo pasa, **la fase 2
queda cerrada**: anótalo en la bitácora con la tabla de cierre (fichas, avisos, tests, búsquedas) y
espera la F3-01. No empieces la fase 3.

## Instrucción anterior (cumplida salvo las fichas): F2-01 — Fase 2: la biblioteca del curso
Escrita el 2026-11-29 por Claude (claude.ai). **Fase 1 cerrada** (queda solo comparar las consolas el
30-nov). Explica el plan y espera la confirmación de Lestard antes de empezar.

**Aclaración de las llaves (Lestard, 29-nov):** las de Webull y Alpaca de TAAIT2 están eliminadas. Las
de IA de TAAIT2 pasaron a homelab1 (Centinela) y siguen activas. Para homelab2 creó 5 llaves nuevas:
las 3 de IA, que HQ ya usa, y una de Webull y una de Alpaca, que **todavía no se instalan** (Alpaca en
la fase 3 para datos; Webull en la fase 5). No las pidas antes.

### Qué es la biblioteca
La base de conocimiento de HQ, sacada del curso "Quantitative Finance From Scratch" (62 módulos, de
pago; Lestard tiene acceso a todo). La consultan Lestard, las 3 CLIs y, en la fase 4, el Coordinador.

### Reparto del trabajo
- **Claude (claude.ai)** lee los módulos con la sesión de Lestard y escribe una ficha por módulo en
  `biblioteca/fichas/` de la Mac: resumen propio con fórmulas, reglas, errores comunes y qué aporta a
  HQ. Tú haces commit y push de las fichas, sin editarlas.
- **Los `.py` ya están bajados** (Claude, 2026-11-29, con la sesión de Lestard): los 62 módulos,
  595 archivos, 1.6 MB, en `~/homelab/Biblioteca/curso/modulo-NN/`. Hay un `MANIFIESTO.sha256` con
  el hash de cada archivo: úsalo para comprobar la copia a homelab2. El
  `curso-quantfinancetogo.tar` de esa carpeta es el paquete original; no se copia al servidor.
- **Tú** construyes todo lo demás (abajo).

### Material con derechos de autor
Los `.py` del curso, el PDF y cualquier texto literal del curso **nunca van a GitHub**. Viven en la Mac
y en `homelab2:/home/hq/HQ/biblioteca/curso/` (en `.gitignore`) y entran al respaldo a homelab1. Las
fichas sí van al repo, porque son resúmenes propios.

### Paso 1: inventario de lo que ya hay
En `~/homelab/Biblioteca/` hay un PDF (`Quant_Roadmap_Free_eBook.pdf`) y dos `.md` de base de
conocimiento. Léelos y anota en la bitácora: qué son, de dónde parecen venir, qué cubren, si se pisan
con el curso y si recomiendas indexarlos. No los modifiques.

### Paso 2: formato de ficha
Propón una plantilla en `biblioteca/PLANTILLA.md` y espera mi visto bueno. Mínimo:
- Encabezado YAML: `modulo`, `titulo`, `nivel`, `parte`, `url`, `prioridad` (A/B/C), `para`
  (lista de: motor, riesgo, estrategias, ejecucion, reportes, opciones, largo_plazo), `requiere`
  (módulos previos), `archivos` (los `.py`), `leido` (fecha).
- Secciones: Idea central · Fórmulas (con cada símbolo definido) · Reglas prácticas · Errores comunes ·
  Qué cambia en HQ · Funciones del código del curso que se reutilizan · Preguntas abiertas.

### Paso 3: índice y búsqueda
- `biblioteca/indice.db` (SQLite FTS5, en `datos/` o en `.gitignore`), reconstruible con un comando.
- Indexa las fichas por sección y los `.py` del curso por archivo y por función (nombre, docstring,
  comentarios).
- `python -m biblioteca buscar "texto" [--para motor] [--prioridad A]`: devuelve ficha, sección y
  archivo, con un fragmento corto.
- `python -m biblioteca estado`: módulos con ficha, módulos con código, y qué falta del lote A.
- **Sin comando de Telegram para la biblioteca** (decisión de Lestard). El resumen de `estado`
  va solo en la terminal y en la bitácora.

### Paso 4: código del curso
- Script para pasar `~/homelab/Biblioteca/curso/` de la Mac a homelab2 (rsync por SSH), sin git.
- `python -m biblioteca verificar`: corre cada `.py` de ejemplo y de solución del curso en un proceso
  aparte, con límite de tiempo y de memoria y **sin red**, y guarda su salida. Los archivos dicen
  correr solos con Python 3 + numpy y semilla fija, así que la salida debe repetirse entre corridas.
  Los ejercicios sin resolver solo deben imprimir "not solved yet".
- Nada del curso se importa todavía desde `motor/`: eso es la fase 3.

### Paso 5: pruebas de "hecho"
- Con las fichas y el código que existan ese día, `buscar "Sharpe deflactado"` y
  `buscar "log return"` devuelven la ficha y el `.py` correctos.
- `verificar` pasa en todos los módulos que tengan código, con la misma salida en dos corridas.
- Tests de la búsqueda y de que `git ls-files` no contiene nada de `biblioteca/curso/`.

### Lote A (primero)
8, 15, 16, 17, 18, 19, 20, 24, 35, 39, 58, 60, más el 1 (ya leído). Detalle y motivo de cada uno en el
documento `claude/taait2-curso-quant.md` del proyecto.

### Modelo
Opus 5.5 para el diseño del índice y el verificador; Sonnet 5.5 para lo repetitivo.

## Instrucción anterior (cumplida): F1-07 — Cierre de la fase 1 (dos ajustes)
Escrita el 2026-11-29 por Claude (claude.ai). Revisé la bitácora completa: la fase 1 queda aprobada
cuando cierres estos puntos. Buen trabajo con la cota (caracteres ÷ 2) y con `trustedWorkspaces`.

1. **Regla deny inválida en `agy`.** Al abrirlo muestra: `Invalid "unsandboxed" permission rules
   found; they are ignored and grant nothing: unsandboxed(*)`. Quita esa regla de
   `~/.gemini/antigravity-cli/settings.json` (no cambies ninguna otra) y **repite la prueba del
   señuelo**: correr un comando (`touch`) y escribir un archivo deben seguir denegados por
   `command(*)` y `write_file(*)`. Corrige en la bitácora la frase que atribuía el bloqueo de `touch`
   a `unsandboxed`. El aviso no debe volver a salir.
2. **Modelo de `agy`** (captura de Lestard): plan Google AI Pro, modelo actual **Gemini 4 Neon
   (High)**. La lista también ofrece Carbon, Argon, Hydrogen, Orchestrator, Gemini 3.8 Flash, Claude
   Opus 5.5, Claude Sonnet 5.5 y GPT-OSS 120B. Anótalo en la bitácora y en el README, con esta regla
   de uso: en `agy` se usan modelos **Gemini** (es la tercera cabeza); los Claude de esa lista no se
   usan, porque para eso está Claude Code.
3. **Mac:** como `~/homelab/CLAUDE.md` ya no existe, las reglas viven en `HQ/CLAUDE.md`. Añade al
   README que Claude Code se abre desde `~/homelab/HQ` (así carga ese archivo al arrancar).
4. **Pendiente para la fase 4 (solo anótalo):** `gpt-6.2-sol` no usó la caché en la prueba.
5. Cuando Lestard te pase las cifras de las consolas, anota la diferencia con lo que registró HQ. Si
   alguna difiere en más de un 10 %, dime cuál y por qué.

Después de esto, la fase 1 está cerrada. No empieces la fase 2: espera la instrucción F2-01.

## Instrucción anterior (cumplida): F1-06 — Bitácora al día, visto bueno a `agy` y arreglo del respaldo
Escrita el 2026-11-29 por Claude (claude.ai).

**1. Regla de la bitácora (pedido expreso de Lestard). Desde ahora, sin excepción:**
- Actualiza `BITACORA.md` (la sección "Estado actual" y una entrada nueva) **antes de cada mensaje en
  el que le pidas algo a Lestard**: un visto bueno, un script de sudo, un inicio de sesión o una
  decisión. La entrada lleva lo mismo que le dices en la terminal: qué hiciste, qué falló, qué pides
  y qué recomiendas.
- También al terminar cada paso y cuando algo falle, aunque no pidas nada.
- Haz commit y push de la bitácora en el mismo momento.
- Ahora mismo: ponla al día con todo lo hecho desde F1-04 (modelos aprobados, `/reserva`, paso 6, el
  fallo del respaldo y su causa, topes nuevos, Gemini CLI desinstalado, revisión del instalador de `agy`).
- Agrega esta regla al `CLAUDE.md` del repo HQ. `~/homelab/CLAUDE.md` ya no está en la carpeta de la
  Mac: pregúntale a Lestard si lo movió; si se perdió, reconstrúyelo con el estado real de hoy
  (servidores, sudo, HQ, bitácora) y sin nada de TAAIT2 como proyecto activo.

**2. Instalador de `agy`: aprobado.** Tu revisión es correcta (URL de la página oficial, dominios de
Google por HTTPS, sin sudo, dentro del usuario `hq`).
- Antes de instalar, borra los restos de sesión de Gemini CLI en `/home/hq/.gemini/` (credenciales
  y configuración vieja). Autorizado por esta instrucción.
- Aprobada la configuración de solo revisión que propones (`request-review`, sin acceso fuera del
  proyecto, reglas deny para escribir y correr comandos) y la comprobación de que no haya
  `modelProvider` ni `GEMINI_API_KEY`.
- Anota la versión instalada y que se actualiza solo. Si existe una opción para apagar la
  actualización automática, dime cuál es; no la cambies todavía.

**3. Arreglo del respaldo: de acuerdo.** Antes de que Lestard corra el script de sudo, muéstrale su
contenido completo. Después del arreglo, confirma en la bitácora: respaldo OK, archivo en
`homelab1:~/respaldos/hq`, prueba de restauración con `integrity_check`, y que la unidad del respaldo
solo puede escribir en `datos/`.

**4. Después:** inicio de sesión de `agy`, prueba real de los 6 modelos (F1-04, punto 4), comprobación
de las 3 CLIs, documentación y tabla final.

## Instrucción anterior (en curso): F1-05 — Gemini CLI se reemplaza por Antigravity CLI (`agy`); sigue F1-04
Escrita el 2026-11-29 por Claude (claude.ai). El inicio de sesión de Gemini CLI falló con "This client
is no longer supported for Gemini Code Assist for individuals". Google dejó de atender cuentas
personales en Gemini CLI el 2026-06-18; el sucesor es Antigravity CLI (`agy`). Error mío en F1-01.

1. **Desinstala Gemini CLI** del usuario `hq`. No uses su opción "Use Gemini API Key".
2. **Instala Antigravity CLI** para el usuario `hq`, sin sudo, siguiendo la página oficial
   https://antigravity.google/docs/cli/install (léela antes; no instales desde ninguna otra fuente).
   Descarga el script de instalación a un archivo, muéstrale a Lestard qué hace y córrelo después de
   su visto bueno. Debe quedar en `~/.local/bin/agy`. Anota la versión.
3. **Inicio de sesión:** con la cuenta de Google de Lestard, por el flujo de SSH (el CLI imprime una
   URL, Lestard la abre en su navegador y pega el código en la terminal). El código es una credencial:
   no va a la bitácora ni a capturas.
4. **Nunca con llave de API:** `GEMINI_API_KEY` no debe estar en el entorno del shell de `hq` y
   `modelProvider` no debe quedar en `gemini` en la configuración de `agy`. Comprueba que usa la
   cuenta de Google y no la API.
5. Anota en la bitácora: qué plan y qué modelo muestra `agy`, cómo ver la cuota restante, y qué
   opciones de privacidad ofrece (uso de datos para mejorar productos). No cambies esas opciones:
   déjaselas a Lestard.
6. Prueba mínima: una pregunta corta de solo lectura sobre el repo. `agy` es para segunda o tercera
   opinión: no le des permiso de escribir ni de correr comandos por defecto.
7. El código de HQ nunca llama a `agy`, igual que con las otras CLIs. Corrige README y CLAUDE.md donde
   digan "Gemini CLI". Todo lo demás de F1-04 sigue igual.

8. **Lestard subió a Google AI Pro** (2026-11-29). `agy` debe mostrar ese plan; anota el plan, el
   modelo y la cuota que muestre.
9. **Presupuesto nuevo de la API: $60 al mes** (las suscripciones pasaron de $125 a $140). Cambia
   `config/presupuesto.yaml` y sus tests: Anthropic **$25**, OpenAI **$15**, Gemini **$12**, reserva
   **$8**. `/gasto` debe mostrar los topes nuevos.

## Instrucción anterior (sigue en curso): F1-04 — Modelos aprobados, reserva y pasos 5 a 8
Escrita el 2026-11-29 por Claude (claude.ai). Revisé la propuesta y `precios.yaml`. Las cuentas de la
llamada típica y de las llamadas por tope cuadran. No pude abrir las páginas de precios desde aquí,
así que el control de los precios es la prueba real contra las consolas (punto 4).

**1. Modelos.** Con $30 / $20 / $15 al mes, el modelo de trabajo diario tiene que ser el intermedio,
no el más caro. Además, los tokens de razonamiento se cobran como salida, así que el costo real será
mayor que el de la llamada típica.

| Proveedor | `barato` (aprobado) | `fuerte` (aprobado) | Queda en `propuesto` (bloqueado) |
|---|---|---|---|
| Anthropic | `claude-haiku-5-5` | `claude-sonnet-5-5` | `claude-opus-5-5` |
| OpenAI | `gpt-6-luna` | `gpt-6.2-sol` | `gpt-6.2-astra` |
| Gemini | `gemini-3.1-flash-lite` | `gemini-4-hydrogen` | `gemini-4-carbon` |

- Cambia los roles en `precios.yaml` según la tabla (Sonnet y Hydrogen pasan a `fuerte`; Opus y Carbon
  a `alternativa`). Los tres bloqueados se revisan en la fase 4, con datos de costo por hipótesis.
- Lestard tiene la última palabra: si pide otro reparto en la terminal, manda él.

**2. Reserva.** Aprobado `/reserva <proveedor> <monto>` por Telegram: solo desde el chat id
configurado, la suma del mes no pasa de $10, queda registrado y es la única forma de usar la reserva.
`/gasto` muestra la reserva habilitada y la usada.

**3. Precios que cambian.**
- El día 1 de cada mes, aviso por Telegram: "revisar precios.yaml contra las páginas oficiales".
- Al arrancar el servicio, si un modelo aprobado ya no aparece en `models.list`, aviso por Telegram y
  ese modelo queda bloqueado.

**4. Prueba real (paso 7).** Una llamada mínima a cada uno de los 6 modelos aprobados, con un prefijo
fijo de más de 1 024 tokens repetido dos veces para ver la caché en la segunda llamada. Total menor
de $0.05. Después pídele a Lestard que compare el gasto que registró HQ con lo que muestra la consola
de cada proveedor (puede tardar unos minutos en aparecer) y anota la diferencia.

**5. Sigue con los pasos 5 a 8** de F1-01, con el cambio de F1-03 (`secrets/` no se respalda). Detente
solo para los inicios de sesión de las CLIs, los scripts de sudo y cualquier fallo. Al cerrar, deja
en la bitácora la tabla final que pide F1-01.

## Instrucción anterior (cumplida): F1-03 — Revisión de los pasos 0–3 y seguir con el paso 4
Escrita el 2026-11-29 por Claude (claude.ai). Revisé la bitácora, `secretos.py`, `hq.service`,
`.gitignore` y `requirements.in`. Los pasos 0–3 quedan aprobados. healthchecks ya muestra "up"
(confirmado por Lestard con captura).

**Sobre tus desvíos (numeración de tu resumen):**
1. Repo taait2.0 eliminado: **sí hace falta una segunda copia.** Copia
   `homelab1:~/archivo/taait2-final-2026-11-29.tar.gz` a la Mac, en `~/homelab/archivo/` (fuera del
   repo HQ, chmod 600), y comprueba el sha256 `aa5b5c30…ab36d220`.
2. `servicio/`: aprobado.
3. `pyyaml`, `httpx` y la API HTTP directa de Telegram: aprobado.
4. El servicio lee `secrets/.env` por su cuenta: aprobado, es mejor que `EnvironmentFile=`.
5. Dos deploy keys: aprobado.
6. Identidad noreply en los commits: aprobado.
7. sudoers: aprobado quitar `NOEXEC` de las líneas de `systemctl`. En `journalctl` se queda, y la
   regla debe exigir `--no-pager`.
8. Arreglo del aviso de gasto que se perdía: bien visto.
9. healthchecks: resuelto.

**Cambio en el paso 6 (respaldos): `secrets/` NO se respalda.**
Son 6 valores que se pueden volver a crear (3 llaves de API, token de Telegram, chat id y URL de
healthchecks). Respaldarlos obliga a manejar una llave de cifrado y agrega riesgo sin ganar nada.
- Se respalda solo `datos/registro.db` (con `.backup`) a `homelab1:~/respaldos/hq`, 14 días.
- No hace falta `age` ni cifrado.
- En el README, una sección "Cómo recrear secrets/.env": nombre de cada variable y dónde se obtiene.
  Sin valores.

**Paso 4 (router `llm/`):** hazlo como dice F1-01. Cuando tengas la propuesta de modelos (el barato y
el fuerte de cada proveedor, con precio de entrada, salida, caché y lote, URL oficial y fecha),
escríbela en la bitácora y **detente para revisión** antes de la prueba real. Añade a la tabla el
costo estimado de una llamada típica (por ejemplo, 20 000 tokens de entrada con 15 000 en caché y
2 000 de salida) para comparar.

**Después del visto bueno de los modelos:** pasos 5 a 8 seguidos, deteniéndote solo para los inicios
de sesión de las CLIs, los scripts de sudo y cualquier fallo.

## Instrucción anterior (cumplida): F1-02 — Respuestas al paso 0 (D1–D5) y seguir con F1-01
Escrita el 2026-11-29 por Claude (claude.ai). El inventario está bien. Sigue con el paso 1 de F1-01
(más abajo) con estas respuestas. El borrado del paso 2 sigue necesitando el "sí" de Lestard en la terminal.

- **D1: sí.** Incluye `lab_velas.db` en el archivo final. Anota en la bitácora qué símbolos, periodos
  y fechas cubre: puede servir en la fase 3.
- **D2: sí, se borra** la instalación vieja de TAAIT2 en homelab1 (`~/TAAIT2.0`, su unidad deshabilitada
  y `~/.ssh/github_taait2`), pero solo en el paso 2, después del archivo final verificado y del "sí".
  Queda autorizado tocar esas tres rutas además de las ya permitidas. Nada más de homelab1.
- **D3: no.** No toques `centinela-estado`. Se cambiará desde el canal de Centinela cuando el servicio
  `hq` exista. Mientras tanto reportará taait2 como caído; es esperado.
- **D4: sí.** Antes de detener taait2, pídele a Lestard que pause el check en healthchecks.io. Recuérdale
  reanudarlo cuando el servicio `hq` haga su primer ping.
- **D5: sí, las revoca Lestard a mano** en cada proveedor cuando termine el paso 2: Webull, Alpaca y las
  llaves de Anthropic y OpenAI **de TAAIT2**. Ojo: las 3 llaves nuevas de HQ (creadas el 29-nov) y las de
  Centinela son otras y no se tocan. Dale a Lestard una lista para identificar las viejas sin mostrar
  valores (por ejemplo, nombre de la variable y los últimos 4 caracteres). Ninguna llave vieja pasa a
  HQ. Las de Alpaca para datos se crean nuevas en la fase 3.

## Instrucción base (sigue en curso): F1-01 — Fase 1 de HQ: limpieza de TAAIT2 + base del taller
Escrita el 2026-11-29 por Claude (claude.ai). Plan general: documento `claude/hq-plan.md` del proyecto.

Responde siempre en español. Vamos a arrancar HQ desde cero en homelab2: un taller de investigación
donde Claude, OpenAI y Gemini buscan, programan y critican estrategias de bolsa, y Python decide con
backtests. Antes hay que borrar TAAIT 2.0 de homelab2. Explica el plan completo y espera la
confirmación de Lestard antes de cualquier paso que borre algo.

### Reglas
- Nada se borra sin que antes exista la copia final verificada (paso 1) y sin el "sí" explícito de Lestard.
- **homelab1 corre Centinela.** Antes de entrar, pregunta. Allí solo se tocan `~/archivo`,
  `~/respaldos/taait2`, `~/respaldos/hq` y `~/migracion/taait2.db`. Nada de Centinela ni de TAAIT 1.0.
- **sudo en homelab2 es limitado** (solo systemctl/journalctl de taait2). Todo lo que necesite sudo
  (crear el usuario `hq`, unidades de systemd, limpiar `/etc/sudoers.d/taait2`, paquetes) se prepara
  como un script corto, se le muestra a Lestard y lo corre él con `! ssh -t homelab2 'sudo ...'`.
  Agrupa los comandos para pedirle sudo las menos veces posibles.
- Las llaves y tokens nunca se muestran, nunca pasan por el chat ni por la bitácora, nunca van a git
  ni a los logs. Archivos de secretos con chmod 600 y carpeta con 700.
- HQ no tiene código de órdenes ni de brókers en esta fase. La IA nunca manda órdenes ni escribe
  reglas de riesgo, ni ahora ni después.
- Precios por token y nombres de modelos: de las páginas oficiales y de la lista de modelos de cada
  API, nunca de memoria. Guarda la URL y la fecha de cada precio.
- Conserva lo que ya funciona en homelab2: SSH solo con llave, ufw, actualizaciones automáticas, tapa
  cerrada sin suspender, conservación de batería, Wi-Fi sin ahorro de energía y healthchecks.io.
- En `~/homelab` de la Mac hay un PDF y dos `.md` de finanzas cuantitativas: no los toques, son
  material para la fase 2.

### Paso 0: inventario (sin cambiar nada)
Lista todo lo que pertenece a TAAIT2 en homelab2 y en homelab1: servicios y timers de systemd, carpetas
(~/TAAIT2.0, venv), bases, .env, reglas de sudo, cron, la tarea de respaldo diario, ~/respaldos/taait2 y
~/migracion/taait2.db en homelab1, la instalación deshabilitada de taait2 en homelab1, el check de
healthchecks y el bot de Telegram. Tabla con: qué es, dónde está, qué propones (borrar, archivar o
reutilizar para HQ) y por qué.

### Paso 1: copia final de TAAIT2
1. Detén y deshabilita taait2 en homelab2.
2. Respaldo de la base con sqlite3 .backup + integrity_check.
3. Un archivo comprimido con el código, la base y reglas.yaml, **sin .env ni secretos**:
   homelab1:~/archivo/taait2-final-2026-11-29.tar.gz. Compara el sha256 en los dos lados y prueba
   que se descomprime. El repo de GitHub LesTarD-90/taait2.0 no se borra: se queda como archivo.

### Paso 2: borrado (solo después del "sí")
1. homelab2: servicio y timers de taait2, ~/TAAIT2.0, su venv, su .env con las llaves de Webull y
   Alpaca, sus reglas de sudo y su tarea de respaldo. Antes de borrar el .env, pasa **solo** el token
   del bot de Telegram, el chat id y la URL de healthchecks al .env de HQ (copia local en el mismo
   servidor, sin mostrar los valores).
2. homelab1: ~/respaldos/taait2 y ~/migracion/taait2.db. Sobre la instalación deshabilitada de taait2
   en homelab1: di qué propones y espera respuesta.
3. Verifica que no queda nada (búsqueda de "taait2" en systemd, cron, sudoers y el home) y muestra
   el resultado.

### Paso 3: base de HQ
1. Usuario Linux `hq` sin sudo y sin contraseña. Lestard entra con su usuario y usa `sudo -u hq`
   (propón la regla de sudoers mínima para eso y para systemctl/journalctl del servicio `hq`).
   Repo git en /home/hq/HQ, **repo privado nuevo en GitHub** (LesTarD-90/hq) con su propia deploy
   key. Todo commit se sube con push. La base, los datos y secrets/ nunca van a GitHub.
2. En la Mac, `~/homelab/HQ` es el clon del mismo repo (ya existe la carpeta con `bitacora/`:
   inicializa git ahí y conéctalo al remoto). `bitacora/capturas/` va en .gitignore.
3. Estructura: biblioteca/, datos/, motor/, sandbox/, llm/, consejo/, mcp/, config/, secrets/,
   tests/, scripts/, bitacora/. registro.db en SQLite (modo WAL).
4. Python 3.14 + venv + numpy, pandas, pytest y los SDK oficiales de Anthropic, OpenAI y Google
   (google-genai). Dependencias fijadas con hash. No se usa LiteLLM.
5. Servicio systemd `hq` (usuario hq) con MemoryMax=3G, Nice=10 y CPUWeight bajo. En esta fase solo
   hace tres cosas: un bot de Telegram con /estado, /gasto y /ayuda; el ping a healthchecks cada
   5 min; y los avisos de gasto. Aviso de arranque por Telegram.
6. Secretos: /home/hq/HQ/secrets/.env (700/600) con las variables vacías (ANTHROPIC_API_KEY,
   OPENAI_API_KEY, GEMINI_API_KEY + lo de Telegram y healthchecks). Dale a Lestard el comando exacto
   para escribir las 3 llaves él mismo con nano por SSH, y espera a que diga "listo". Las llaves se
   cargan solo en el proceso del servicio, **nunca** en el entorno del shell de `hq`: si
   ANTHROPIC_API_KEY queda en el shell, Claude Code cobraría por API en vez de usar la suscripción.

### Paso 4: llm/ (el router de las 3 IAs)
1. Una sola función de entrada, por ejemplo llm.pedir(tarea, proveedor, modelo, prompt,
   prefijo_fijo=None), que llama al SDK oficial, usa la caché de prompts de cada proveedor para el
   prefijo fijo y devuelve el texto más el uso de tokens.
2. config/precios.yaml: precio por millón de tokens (entrada, salida, caché y lote) de los modelos
   que vamos a usar, con URL oficial y fecha. Propón el modelo barato y el fuerte de cada proveedor
   a partir de la lista de modelos de la API, y espera el visto bueno.
3. config/presupuesto.yaml: Anthropic $30, OpenAI $20, Gemini $15, reserva $10 por mes calendario
   (hora de Nueva York). Cada llamada estima su costo antes de salir y se bloquea si pasaría el tope.
   Después registra en registro.db el costo real según los tokens que devolvió el proveedor (incluida
   la caché). Aviso por Telegram al 80% y bloqueo al 100%. La reserva solo se usa con un comando de
   Lestard.
4. Los lotes (APIs de batch) quedan para la fase 4. Deja la interfaz pensada para agregarlos.

### Paso 5: CLIs para trabajo interactivo (usuario hq)
Instala Node LTS desde la fuente oficial, y luego Claude Code, Codex CLI y Gemini CLI. Guía a Lestard
para iniciar sesión con sus suscripciones (Claude Max, ChatGPT Plus, Google AI Plus). Verifica que
cada una usa la suscripción y no una llave de API. El código de HQ nunca llama a estas CLIs.

### Paso 6: respaldos
Respaldo diario a las 06:00 UTC de registro.db (con .backup) y de secrets/ cifrado a
homelab1:~/respaldos/hq, con 14 días de retención. Reutiliza la llave restringida con rrsync
apuntándola a la carpeta nueva. Aviso por Telegram si falla. Haz una prueba de restauración.

### Paso 7: pruebas
- Tests: el tope bloquea, la cuenta del costo cuadra con precios.yaml, el aviso del 80% sale una sola
  vez por mes, ningún secreto aparece en logs ni en `git ls-files`, y no existe código de órdenes ni
  de brókers.
- Prueba real: una llamada mínima a cada proveedor (menos de $0.01 cada una), registrada con su
  costo. /gasto en Telegram la muestra.

### Paso 8: documentación
CLAUDE.md del repo con las reglas de HQ (las IAs proponen y Python decide, contar cada intento, topes
de gasto, nada de órdenes, bitácora compartida) y un README. Actualiza `~/homelab/CLAUDE.md` en la
Mac: HQ en homelab2, TAAIT2 archivado, sudoers nuevo.

### Al final
En BITACORA.md: tabla de lo que quedó listo, lo borrado y lo archivado (con el sha256), los modelos y
precios elegidos con su fuente, el gasto de la prueba y lo que le toca hacer a Lestard.

## Historial
- 2026-11-29: F1-01 creada.
- 2026-11-29: F1-02, respuestas D1–D5 del paso 0.
- 2026-11-29: F1-03, revisión de los pasos 0–3; secrets/ no se respalda; paso 4.
- 2026-11-29: F1-04, modelos aprobados, /reserva, pasos 5 a 8.
- 2026-11-29: F1-05, Gemini CLI reemplazado por Antigravity CLI (agy).
