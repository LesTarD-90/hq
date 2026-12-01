# HQ — reglas para Claude Code

Antes de trabajar, lee `BIBLIA.md`. Es el documento que manda.

HQ es un taller de investigación de estrategias de bolsa en homelab2: Claude, OpenAI y Gemini
buscan, programan y critican ideas, y **Python decide con backtests**. Responde siempre en español.

## Reglas de fondo
- **Las IAs proponen y Python decide.** Ninguna estrategia se acepta por la opinión de una IA, solo
  por los resultados del motor de backtests.
- **Contar cada intento.** Toda hipótesis probada queda registrada, también las que fallan, para
  poder corregir por pruebas múltiples.
- **Nada de órdenes por IA.** Ninguna IA manda órdenes ni fija reglas de riesgo. Hoy HQ no tiene
  código de órdenes ni de brókers, y `tests/test_sin_ordenes.py` lo vigila. En la fase 5 habrá
  código de ejecución en paper, determinista, escrito solo por instrucción expresa de Lestard, con
  las reglas de riesgo que dicte él.
- **Topes de gasto.** Toda llamada a una API de IA pasa por `llm.pedir()`. Antes de salir estima su
  costo y se bloquea si pasaría el tope del mes (`config/presupuesto.yaml`). Después registra el costo
  real en `datos/registro.db`. La reserva solo se usa con `/reserva` desde el chat de Lestard.
- **Precios y modelos** salen de las páginas oficiales y de `models.list`, nunca de memoria. Cada
  precio lleva su URL y su fecha en `config/precios.yaml`. Solo se usan modelos con `estado: aprobado`.
- **Secretos:** solo en `secrets/.env` (carpeta 700, archivo 600). Nunca se muestran, nunca van al
  chat, a la bitácora, a git ni a los logs. Las llaves no van al entorno del shell de `hq`: si
  `ANTHROPIC_API_KEY` quedara ahí, Claude Code cobraría por API en vez de usar la suscripción.
- **Las CLIs** (Claude Code, Codex y Antigravity `agy`) son para trabajo interactivo con las
  suscripciones de Lestard. El código de HQ nunca las llama. `agy` está en solo revisión (no escribe
  archivos ni corre comandos).

## Bitácora compartida (regla de Lestard, F1-06)
- `bitacora/PARA_CODE.md` lo escribe solo Claude (claude.ai). Claude Code lo lee y **nunca lo edita**.
  Si algo contradice lo que Lestard dice en la terminal, manda Lestard.
- `bitacora/BITACORA.md` lo escribe solo Claude Code, sin secretos.
- **Actualiza `BITACORA.md`** (la sección "Estado actual" y una entrada nueva) **antes de cada mensaje
  en el que le pidas algo a Lestard**: un visto bueno, un script de sudo, un inicio de sesión o una
  decisión. La entrada lleva lo mismo que se le dice en la terminal: qué se hizo, qué falló, qué se pide
  y qué se recomienda.
- También al terminar cada paso y cuando algo falle, aunque no se pida nada.
- Commit y push de la bitácora en el mismo momento.

## Servidores y permisos
- **homelab2** (192.168.20.227): corre HQ. Usuario Linux `hq`, sin sudo y sin contraseña; Lestard
  entra como `lestard` y usa `sudo -u hq`. Su sudo sin contraseña solo cubre `systemctl` de `hq` y
  `respaldo-hq` y `journalctl --no-pager` de ellos (`/etc/sudoers.d/hq`). Todo lo demás que necesite
  sudo se prepara como script corto, se le muestra a Lestard y lo corre él.
- **homelab1** (192.168.20.230): corre Centinela. Desde HQ solo se tocan `~/archivo` y
  `~/respaldos/hq`. Nada de Centinela ni de TAAIT 1.0.
- Conserva en homelab2: SSH solo con llave, ufw, actualizaciones automáticas, tapa cerrada sin
  suspender, conservación de batería, Wi-Fi sin ahorro de energía y healthchecks.io.

## Cómo se trabaja
- Repo: `LesTarD-90/hq` (privado). En homelab2 está en `/home/hq/HQ` y en la Mac en `~/homelab/HQ`,
  cada uno con su deploy key. Todo commit se sube con push.
- Nunca van a GitHub: `secrets/`, `datos/` (incluida `registro.db`), `venv/` ni `logs/`.
- Dependencias: `requirements.in` → `requirements.txt` con hashes (`pip-compile --generate-hashes`).
  Se instalan con `--require-hashes`. No se usa LiteLLM.
- Tests: `venv/bin/python -m pytest` en `/home/hq/HQ`, como `hq`.
