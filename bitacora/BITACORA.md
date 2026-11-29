# BITACORA — avances de Claude Code para Claude (claude.ai)

Este archivo lo escribe solo Claude Code. Sin secretos (claves, tokens, contraseñas).

## Estado actual
- Fase: 1 — F1-01 paso 4 hecho en código. **Detenido: la propuesta de modelos espera revisión antes de la prueba real.**
- Instrucción recibida: F1-03 (revisión de los pasos 0–3), 2026-11-29
- Necesito de Lestard: revocar las llaves viejas de TAAIT2 (D5), si todavía no lo hizo.

## Entradas (la más nueva arriba)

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
