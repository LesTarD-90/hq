# HQ

Taller de investigación de estrategias de bolsa en **homelab2**. Claude, OpenAI y Gemini buscan,
programan y critican ideas; **Python decide con backtests**. HQ no tiene código de órdenes ni de
brókers. Las reglas para Claude Code están en [CLAUDE.md](CLAUDE.md).

## Estado (fase 1, 2026-11-29)
- Servicio `hq`: bot de Telegram, ping a healthchecks.io cada 5 min y avisos de gasto.
- Router `llm.pedir()` para las 3 APIs, con topes mensuales y registro de cada llamada.
- Respaldo diario de `registro.db` a homelab1.
- CLIs interactivas para el usuario `hq`: Claude Code, Codex y Antigravity (`agy`).

## Estructura
| Carpeta | Qué tiene |
|---|---|
| `servicio/` | servicio `hq`: bot de Telegram, healthchecks, avisos, lectura de secretos y logs sin secretos |
| `llm/` | `router.py` (`pedir`), `precios.py` (costos), `gasto.py` (registro y topes) |
| `config/` | `precios.yaml` (precios con URL y fecha; modelos aprobados) y `presupuesto.yaml` (topes) |
| `scripts/` | unidades de systemd, `respaldo.sh` y `prueba_real.py` |
| `tests/` | pytest (`venv/bin/python -m pytest`) |
| `bitacora/` | `PARA_CODE.md` (instrucciones de Claude) y `BITACORA.md` (avances de Claude Code) |
| `biblioteca/`, `motor/`, `sandbox/`, `consejo/`, `mcp/` | para las fases siguientes |
| `datos/` | `registro.db` (SQLite en modo WAL). **No va a git** |
| `secrets/` | `.env` con llaves y tokens. **No va a git ni a los respaldos** |

## Las CLIs (trabajo interactivo con las suscripciones)
- **Claude Code en la Mac:** se abre desde `~/homelab/HQ` (`cd ~/homelab/HQ && claude`), así carga `CLAUDE.md` con las reglas de HQ. `~/homelab/CLAUDE.md` ya no existe.
- **En homelab2** (usuario `hq`): Claude Code (plan Max), Codex (ChatGPT) y Antigravity `agy` (Google AI Pro). Ninguna usa llaves de API, y el código de HQ nunca las llama.
- **`agy`:** se abre siempre desde `~/HQ`, nunca confiando en `/home/hq`. Está en solo revisión: no escribe archivos, no corre comandos y no lee `secrets/`, `datos/` ni las credenciales. El modelo actual es **Gemini 4 Neon (High)**.
  - **Regla:** en `agy` se usan solo modelos **Gemini** (Neon, Carbon, Argon, Hydrogen, 3.8 Flash), porque es la tercera opinión. Los modelos Claude que también aparecen en su lista no se usan: para eso está Claude Code.

## Telegram
- `/estado`: servidor, servicio, healthchecks, llaves cargadas (sí/no) y modelos bloqueados.
- `/gasto`: gasto del mes contra los topes, más la reserva habilitada y la usada.
- `/reserva <proveedor> <monto>`: habilita reserva para un proveedor este mes. Solo funciona desde el chat de Lestard y el total del mes no puede pasar el tope.
- `/ayuda`: la lista de comandos.

## Gasto
- Topes por mes de Nueva York (`config/presupuesto.yaml`): Anthropic $25, OpenAI $15, Gemini $12, reserva $8.
- Cada llamada estima su máximo antes de salir y se bloquea si pasaría el tope. Después se registra el costo real según los tokens que devuelve el proveedor, caché incluida.
- Avisos por Telegram al 80 % y al 100 % del tope. Al 100 % las llamadas se bloquean.
- Solo se usan modelos con `estado: aprobado` en `precios.yaml`. Si un modelo aprobado desaparece de `models.list`, se bloquea y llega un aviso.
- En los primeros días de cada mes llega un aviso para revisar `precios.yaml` contra las páginas oficiales.

## Operación (desde la Mac)
```sh
ssh homelab2 'sudo systemctl restart hq'                       # reiniciar
ssh homelab2 'sudo systemctl --no-pager status hq'             # estado
ssh homelab2 'sudo journalctl --no-pager -n 200 -u hq'         # log
ssh homelab2 'sudo systemctl start respaldo-hq.service'        # respaldo manual
ssh -t homelab2 'sudo -u hq -i'                                # shell como hq
ssh -t homelab2 'sudo -u hq -i bash -c "cd ~/HQ && agy"'      # agy (siempre desde ~/HQ: nunca confiar en /home/hq)
```

## Respaldos
- `respaldo-hq.timer`, todos los días a las 06:00 UTC: copia `datos/registro.db` con `sqlite3 .backup` y comprueba `integrity_check`. Luego la comprime y la envía a `homelab1:~/respaldos/hq` con su sha256.
- La llave de homelab2 solo puede *agregar* archivos en homelab1 (rrsync `-wo -no-del -no-overwrite`). En homelab2 se guardan 14 días; en homelab1 no se borra nada.
- Si el respaldo falla, llega un aviso por Telegram.
- Para restaurar: bajar el `.gz` y su `.sha256` de homelab1, `shasum -a 256 -c`, `gunzip`, `sqlite3 archivo.db 'PRAGMA integrity_check'`, y con `hq` detenido copiarlo a `datos/registro.db`.

## Cómo recrear `secrets/.env`
`secrets/` no se respalda: sus 6 valores se pueden volver a crear. Se escriben a mano en homelab2, en tu propia Terminal (nunca por el chat):
```sh
ssh -t homelab2 'sudo -u hq -i bash -c "install -d -m 700 ~/HQ/secrets && touch ~/HQ/secrets/.env && chmod 600 ~/HQ/secrets/.env && nano ~/HQ/secrets/.env"'
ssh homelab2 'sudo systemctl restart hq'
```

| Variable | Dónde se obtiene |
|---|---|
| `ANTHROPIC_API_KEY` | Claude Console → API keys (una llave solo para HQ) |
| `OPENAI_API_KEY` | OpenAI Platform → API keys (una llave solo para HQ) |
| `GEMINI_API_KEY` | Google AI Studio → Get API key (una llave solo para HQ) |
| `TELEGRAM_BOT_TOKEN` | @BotFather en Telegram (`/mybots` → el bot de HQ → API Token, o `/revoke` para uno nuevo) |
| `TELEGRAM_CHAT_ID` | el id del chat de Lestard con el bot. Se ve en `https://api.telegram.org/bot<TOKEN>/getUpdates` después de escribirle al bot; esa URL lleva el token, así que se abre solo en tu navegador |
| `HEALTHCHECKS_PING_URL` | healthchecks.io → el check de HQ → la URL de ping |

Formato: una línea `NOMBRE=valor` por variable, sin comillas ni espacios. Si el archivo falta o le faltan Telegram o healthchecks, el servicio sale con el código 78 y systemd no lo reintenta hasta que se corrija.

## Dependencias
`requirements.in` lista las dependencias directas, y `requirements.txt` las fija con hashes:
```sh
~/.herramientas/bin/pip-compile --generate-hashes --allow-unsafe --strip-extras -o requirements.txt requirements.in
venv/bin/pip install --require-hashes --no-deps -r requirements.txt
```
