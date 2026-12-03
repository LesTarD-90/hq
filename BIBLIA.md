# La Biblia de HQ

**Versión 1.3 — 2 de diciembre de 2026.** Dueño: Lestard. La redacta Claude (claude.ai) y solo cambia con la aprobación de Lestard.

Este es el documento que manda. Lo leen Lestard, Claude, Claude Code, Codex y Antigravity antes de trabajar. Si otro documento, una ficha, una instrucción o una IA lo contradicen, vale lo que dice aquí. Si lo que hay aquí contradice a Lestard, manda Lestard, y la Biblia se corrige.

---

## 1. Propósito y meta

**Qué es HQ.** Un taller de investigación que vive en el servidor homelab2. Busca, programa y pone a prueba estrategias de inversión en bolsa, con tres IAs (Claude, OpenAI y Gemini) y un motor de pruebas escrito en Python.

**Para qué existe.** Para saber, con evidencia, si una estrategia tiene una ventaja real antes de arriesgar dinero en ella. HQ no promete ganancias: su trabajo es decir la verdad sobre cada idea, y la respuesta más frecuente será "no" o "todavía no se sabe".

**La meta de largo plazo.** Un ingreso mensual de unos $10,000. En números:

| Rendimiento anual neto | Capital necesario | Años aportando $500 + $50 por semana |
|---|---|---|
| 8 % (cerca del promedio histórico de la bolsa de EE. UU.) | $1,500,000 | ~50 |
| 12 % | $1,000,000 | ~34 |
| 20 % (excepcional y difícil de sostener) | $600,000 | ~21 |

La lección de esa tabla: el capital que entra pesa más que la estrategia. HQ sirve para demostrar si existe una ventaja real que justifique poner más capital, o para evitar pérdidas si no existe.

**Las metas intermedias** son los niveles de autonomía de la sección 3. Se avanza por resultados, no por fechas.

Nada de este documento es asesoría financiera.

---

## 2. Principios

Estos siete no se negocian.

1. **Las IAs proponen y el código decide.** Ninguna IA da un veredicto sobre una estrategia. El veredicto sale de un cálculo fijo, igual para todas.
2. **Ninguna IA manda órdenes ni fija reglas de riesgo.** Ni las del servidor ni Claude al escribir documentos. Los límites de dinero y de riesgo los dicta Lestard.
3. **Cada intento cuenta.** Cada prueba sobre datos reales queda registrada y sube la vara para las siguientes. No existen las pruebas "de exploración" sin anotar.
4. **Se escribe antes de mirar.** La hipótesis, sus reglas y cómo se va a medir se sellan antes de correr la prueba. Después no se cambian.
5. **Lo que dice un mentor, un curso o una IA es una hipótesis, no un hecho.** Pasa por las mismas pruebas que cualquier otra idea.
6. **Preservar el capital va antes que ganar.** Ante la duda, no se opera.
7. **Cada dólar de IA tiene que valer la pena.** El cálculo lo hace el servidor, que es gratis. Las IAs se usan para idear, programar, criticar y explicar.

---

## 3. Las reglas del negocio

Las dictó Lestard el 24 de noviembre de 2026. Las de operación (3, 5, 8 y 9) todavía no están programadas: entran en la fase 5 y **Lestard las revisa antes**.

| # | Regla | Qué significa |
|---|---|---|
| 1 | Negocio, no hobby | Se mide la ganancia neta de costos. Revisión semanal, mensual y trimestral |
| 2 | Plan escrito | Las reglas están por escrito. El tamaño de cada posición depende de la volatilidad. Un cambio de reglas entra el siguiente día hábil |
| 3 | Capital antes que estrategia | 1 % de riesgo por operación. Los resultados se miden también en R |
| 4 | Tecnología como herramienta | Máximo 3 indicadores por estrategia |
| 5 | Preservar capital | Caída máxima de 10 % por división. Efectivo mínimo de 10 % |
| 6 | Capital de riesgo | Sin margen, sin ventas en corto, sin depósitos fuera del aporte semanal |
| 7 | Datos, no opiniones | Noticias y calendario económico. Nunca redes sociales |
| 8 | Stop de pérdida | Toda orden lleva un stop. Las opciones, solo con riesgo definido |
| 9 | Saber no operar | Máximo 3 operaciones intradía por día, pausa de 30 minutos tras una pérdida y días sin operar (decisiones de la Fed, datos de inflación y empleo, resultados, medias jornadas) |
| 10 | Carrera larga | Una estrategia se evalúa al menos un trimestre. Se retira si cae 1.5 veces lo esperado o pasa 3 meses por debajo de lo esperado |
| 11 | Probar antes de usar | Ninguna estrategia opera sin haber pasado las pruebas |

**Excepciones para la división de largo plazo** (decididas por Lestard el 2 de diciembre de 2026). Valen solo para las posiciones de comprar y mantener de esa división; las demás divisiones siguen con las reglas tal cual.
- **Regla 5, caída máxima:** el límite de 10 % no aplica. La división tendrá un límite propio, que Lestard fija después de ver las caídas históricas y simuladas (ficha LP01). Hasta entonces no hay operación real en esa división.
- **Regla 5, efectivo mínimo:** sigue vigente, y el ETF de letras del Tesoro de muy corto plazo (BIL) cuenta como efectivo.
- **Regla 8, stop:** las posiciones de comprar y mantener no llevan stop individual. A cambio, HQ vigila la caída, la concentración, el efectivo y la desviación de los pesos, y avisa. HQ no vende ni manda órdenes.

**Capital.** $500 iniciales más $50 cada viernes. Reparto: 50 % largo plazo, 30 % intradía y swing, 20 % opciones.

**Niveles de autonomía.** Subir de nivel lo confirma Lestard.

| Nivel | Qué hace el sistema | Qué hace falta para subir |
|---|---|---|
| 0 | Solo avisa. Lestard opera a mano | Que todas las pruebas de fallos pasen |
| 1 | Propone en simulación. Cada orden espera la aprobación de Lestard | 2 semanas sin fallos técnicos y 20 órdenes sin errores |
| 2 | Automático en simulación | Una estrategia que pasó las pruebas + 3 meses en simulación con resultados parecidos después de costos + el "sí" de Lestard |
| 3 | Automático con dinero real, en montos chicos | 6 meses sin romper reglas, con ganancia neta y la caída dentro del límite |
| 4 | Automático completo | — |

---

## 4. El camino de una idea

Toda idea, venga de donde venga, recorre estos pasos en orden. No se salta ninguno.

| Paso | Qué pasa | Quién decide |
|---|---|---|
| 1. Idea | Una corazonada, algo de un mentor, del curso o de una IA | Cualquiera puede proponer |
| 2. Hipótesis sellada | Se escribe: qué patrón, por qué existiría, máximo 3 indicadores, reglas exactas, horizonte y cuánto operaría. Se sella con fecha | Lestard aprueba que se pruebe |
| 3. Código | Una IA la programa sobre la plantilla del motor | El código pasa o no pasa los tests |
| 4. Prueba | Corre dentro del sandbox, sobre el tramo de trabajo de los datos, con costos. Queda registrada como un intento | El motor |
| 5. Crítica | Dos IAs distintas de la que la programó buscan errores, cada una por su cuenta | Se anotan; no cambian el resultado. Si alguna encuentra un error que lo afectaría, el informe sale marcado "en revisión" |
| 6. Veredicto | "Pasa", "más datos" o "no pasa" (sección 6) | El motor, con reglas fijas |
| 7. Tramo reservado | Solo si pasó: se abre una vez el tramo de datos guardado | Lestard da la orden; el motor compara |
| 8. Simulación (paper) | Opera sin dinero real, con las reglas del negocio | Lestard |
| 9. Dinero real | Montos chicos, según los niveles de autonomía | Lestard |

Reglas del camino:
- "No pasa" se archiva con su motivo. No se retoca para volver a intentarlo.
- "Más datos" no entra a simulación. Volver a probarla más adelante cuenta como otro intento.
- Cambiar un parámetro es una variante nueva, y cada variante es un intento.

**Cómo se aprueba el paso 2** (decidido el 2 de diciembre de 2026):
- Una idea que trae Lestard queda aprobada al traerla. HQ la prueba sola, dentro del tope de intentos.
- Una idea que propone una IA espera el "sí" o el "no" de Lestard por Telegram.
- Lestard puede cambiar esto por Telegram en cualquier momento.

**Tope de intentos por noche:** 5 por conjunto de datos y 15 en total. Una hipótesis trae como máximo 3 variantes.

---

## 5. Quién hace qué

| Quién | Hace | No hace |
|---|---|---|
| **Lestard** | Dicta las reglas y los límites. Aprueba qué se prueba, qué pasa a simulación y qué pasa a dinero real. Corre todo lo que necesita permisos de administrador | — |
| **Claude (claude.ai)** | Diseña, escribe las instrucciones y las fichas, revisa el trabajo y el código antes de cada instalación, explica en lenguaje simple | No fija reglas de riesgo. No corre comandos en el servidor |
| **Claude Code** | Construye y mantiene HQ en el servidor. Anota todo en la bitácora | No edita esta Biblia, ni las instrucciones, ni las fichas |
| **Codex y Antigravity** | Dan una segunda y tercera opinión, en modo de solo lectura | No escriben archivos ni corren comandos |
| **Las IAs por API** (fase 4) | Gemini investiga y propone, Claude programa, OpenAI y Gemini critican por separado, Haiku resume | No conversan entre ellas. No dan veredictos |
| **El Coordinador** (fase 4) | Programa de pasos fijos que lleva cada idea por el camino y llama a cada IA cuando toca | No es una IA |
| **El motor** | Prueba, mide y da el veredicto | No opina |

**Cómo nos comunicamos.** Claude deja las instrucciones en `bitacora/PARA_CODE.md`. Claude Code deja sus avances en `bitacora/BITACORA.md`. Lestard dice "lee PARA_CODE" a uno y "revisa" al otro.

---

## 6. Estándares de evidencia

**Los datos.** Velas históricas de 7 fondos cotizados (ETF) desde 2016. Los 7 tienen velas diarias; solo SPY, QQQ e IWM tienen además velas de 5 minutos, así que las ideas intradía solo se pueden probar en esos tres. Están partidas en dos:
- **Tramo de trabajo:** hasta el 27 de noviembre de 2024. Aquí se prueba todo.
- **Tramo reservado:** desde el 28 de noviembre de 2024 en adelante, y todo dato nuevo que llegue. Está bloqueado. Se abre una sola vez por estrategia, con una orden de Lestard que queda registrada.

**El presupuesto de intentos.** Con unos 9 años de datos hay 396 intentos por conjunto de datos (el número exacto lo muestra `/estado`). Pasado ese número, ningún resultado se distingue de la suerte. Por eso se proponen pocas ideas bien pensadas.

**La referencia.** Comprar y mantener el fondo SPY, de enero de 2016 a noviembre de 2024: +14.9 % al año, con una caída máxima de −33.8 %. Toda estrategia se compara con simplemente tener el fondo.

**El veredicto.** Elegido por Lestard el 29 de noviembre de 2026. Para "pasar", una estrategia cumple todo esto a la vez:

| Criterio | Exigencia |
|---|---|
| No mira el futuro | Obligatorio. Si lo hace, se rechaza |
| Supera la suerte de su propia búsqueda | Sharpe deflactado de 0.90 o más, contando todos los intentos |
| Rinde después de costos | Sharpe neto de 0.5 o más, y su margen de error no incluye el cero. Con varias variantes cuenta el Sharpe del walk-forward |
| Es mejor que tener el fondo | 75 % de confianza o más |
| Aguanta costos mal estimados | Soporta al menos 3 veces el costo que pagó de verdad por cada unidad operada |
| Hay historia suficiente | Los años de datos alcanzan para el número de intentos hechos |

**Qué tan bueno es ese filtro**, medido con mercados simulados: casi nunca deja pasar una estrategia sin ventaja (0.2 % o menos). Reconoce una ventaja excelente 3 de cada 4 veces y una ventaja buena 1 de cada 4. Una ventaja pequeña es indetectable con 9 años de datos.

**La probabilidad de sobreajuste (PBO)** se calcula y se muestra en cada informe con varias variantes, pero no decide el veredicto. Medida el 1 de diciembre de 2026: con variantes parecidas ronda 0.5 aunque la estrategia sea buena, y bajaba el "pasa" de una ventaja excelente de 90 % a 18 %; contra estrategias sin ventaja no añadía protección.

**"Pasa" no significa "gana dinero".** Significa que merece seguir al tramo reservado y luego a simulación.

---

## 7. Seguridad y gasto

**Llaves y contraseñas.**
- Nunca se escriben en un chat, ni en la bitácora, ni en el código, ni en GitHub.
- Las escribe Lestard directo en el servidor.
- Cada proyecto tiene las suyas. Las de HQ no se comparten con Centinela.

**Permisos de administrador.**
- Solo Lestard los usa.
- Todo lo que se instala con esos permisos se revisa antes (Claude lee el cambio y comprueba su huella) y se instala desde una copia verificada.
- Las pruebas de seguridad del sandbox se corren al instalarlo y cada vez que se reinstala o se cambia. Si una falla, no se usa hasta arreglarlo. Hoy se corren a mano; que se corran solas al arrancar es tarea de la fase 4.
- El sandbox se detiene solo si arranca demasiadas veces seguidas (más de 120 en 60 segundos) y avisa por Telegram.

**El sandbox.** El código de estrategias que escriben las IAs corre aislado: sin internet, sin ver las llaves ni los datos reservados, con límites de memoria y tiempo. Solo devuelve decisiones; los resultados se calculan fuera, para que no pueda inventarlos.

**Gasto en IA.** Máximo $200 al mes en total.

| Partida | Monto |
|---|---|
| Suscripciones (Claude Max, ChatGPT Plus, Google AI Pro) | $140 |
| API de Anthropic | $25 |
| API de OpenAI | $15 |
| API de Gemini | $12 |
| Reserva (solo con orden de Lestard) | $8 |

Al llegar al 80 % de un tope, HQ avisa. Al 100 %, se detiene. Las suscripciones son para trabajar con Lestard presente; las API, para los trabajos automáticos.

**Material con derechos de autor.** Cursos, libros y material de mentores no se copian a GitHub ni se reproducen. Se resumen en fichas propias.

---

## 8. Fuentes de conocimiento

| Fuente | Estado | Cómo se usa |
|---|---|---|
| Curso "Quantitative Finance From Scratch" (62 módulos) | Código completo en el servidor. 20 fichas escritas; faltan 42 | Biblioteca del motor: fórmulas, errores comunes y métodos de prueba |
| Material de mentores y sitios de Lestard | Primera fuente recibida y probada (M001, "no pasa"). Falta el resto | Ver abajo |

**Regla para el material de mentores.** Por cada fuente se hace una ficha con cuatro partes:
1. Qué afirma, en una frase que se pueda probar.
2. Qué evidencia da (y si es un resultado propio, un ejemplo elegido o una opinión).
3. Cómo se convertiría en una hipótesis sellada.
4. Qué reglas del negocio tocaría.

Después entra al camino de la sección 4 como cualquier otra idea. Que le haya funcionado a alguien no la exime de ninguna prueba ni le ahorra intentos.

---

## 9. Glosario en lenguaje simple

| Término | Qué es |
|---|---|
| **Backtest** | Probar una regla sobre precios del pasado, como si se hubiera operado entonces |
| **Mirar el futuro** | Error en que una regla usa, sin querer, información que ese día todavía no existía. Hace que cualquier cosa parezca excelente |
| **Retorno** | Cuánto ganó o perdió una inversión, como porcentaje de lo que valía al empezar |
| **Volatilidad** | Qué tanto oscila el precio. Más oscilación es más riesgo |
| **Sharpe** | Retorno ganado por cada unidad de oscilación. 0.5 es modesto, 1.0 es bueno, 1.5 es excelente y raro |
| **Sharpe deflactado** | El Sharpe descontando la suerte de haber probado muchas ideas. Va de 0 a 1; más cerca de 1 es mejor |
| **Caída máxima** | La mayor baja desde un punto alto hasta el siguiente punto bajo |
| **Costo de equilibrio** | Cuánto costo por operación aguanta una estrategia antes de dejar de ganar |
| **Walk-forward** | Elegir la regla con un tramo de datos y probarla en el siguiente, repitiendo hacia adelante. Así todo lo que se mide es dato que la regla no había visto |
| **Tramo reservado** | Datos guardados bajo llave para una prueba final única |
| **Sobreajuste** | Una regla tan retocada para calzar con el pasado que no funciona en el futuro |
| **Intento** | Cada prueba de una regla, o de una variante suya, sobre datos reales |
| **Veredicto** | El resultado de las pruebas: "pasa", "más datos" o "no pasa" |
| **Simulación (paper)** | Operar con órdenes de mentira y precios reales, sin dinero |
| **R** | La pérdida que se acepta en una operación. Ganar "2R" es ganar el doble de lo que se arriesgó |
| **Stop** | Orden de salida automática si el precio va en contra hasta cierto punto |
| **ETF** | Fondo que cotiza en bolsa como una acción y agrupa muchas (SPY sigue a las 500 mayores empresas de EE. UU.) |
| **Spread** | La diferencia entre el precio al que se compra y al que se vende en el mismo instante. Es un costo en cada operación |
| **Posición corta** | Apostar a que un precio baja. Hoy está prohibida por la regla 6 |
| **Sandbox** | Entorno aislado donde corre código sin poder tocar nada más |
| **Margen de error** | El rango en el que probablemente está el valor verdadero. Si incluye el cero, no se sabe si hay ventaja |

---

## 10. Estado y cambios

**Estado al 2 de diciembre de 2026.** Fases 1 (base), 2 (biblioteca) y 3 (motor de pruebas) cerradas. La primera hipótesis traída por Lestard (M001) recorrió el camino a mano: "no pasa". Dos IAs la criticaron y de ahí salieron arreglos del motor. Empieza la fase 4 (el consejo de IAs), después la 5 (reglas de riesgo y simulación) y la 6 (dinero real).

**Decisiones abiertas de Lestard.**
- Revisar las reglas de operación (3, 5, 8 y 9) antes de la fase 5.
- Entregar el resto del material de mentores.

**Registro de cambios.**
| Fecha | Versión | Cambio |
|---|---|---|
| 29-nov-2026 | 1.0 | Primera versión, con todo lo decidido hasta el cierre de la fase 3 |
| 30-nov-2026 | 1.1 | Aprobada por Lestard. Tres correcciones para que el texto diga lo que está construido: velas de 5 minutos solo en SPY, QQQ e IWM (§6); 396 intentos (§6); las pruebas de seguridad se corren al instalar y hoy a mano (§7) |
| 2-dic-2026 | 1.2 | Decisiones de Lestard: la probabilidad de sobreajuste pasa a ser informativa (§6); tope de 5 intentos por conjunto y 15 por noche, y cómo se aprueba cada hipótesis (§4); la crítica la hacen dos IAs por separado (§4 y §5). El veredicto usa el costo completo y el walk-forward, como quedó tras los arreglos del motor (§6) |
| 2-dic-2026 | 1.3 | Decisiones de Lestard para la división de largo plazo: límite de caída propio en lugar del 10 % de la regla 5, BIL cuenta como efectivo, y sin stop individual en comprar y mantener (§3) |
