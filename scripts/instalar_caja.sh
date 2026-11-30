#!/usr/bin/env bash
# Instala el sandbox de estrategias hq-caja (F3-01 paso 1, opción c; ajuste de la F3-03).
# Lo corre Lestard con sudo, desde una copia de root comprobada por sha256 (ver la bitácora).
# Antes, hq corrió scripts/caja/esperados.sh: sha256 del último commit de cada archivo a instalar.
#
# Nada se instala desde /home/hq/HQ directamente. Cada origen se comprueba (archivo normal, no
# enlace, dueño hq, sin escritura de grupo ni otros, y lo mismo cada carpeta del camino), se copia
# sin seguir enlaces a una carpeta temporal de root (700), se vuelve a comprobar ahí y su sha256 se
# compara con el esperado. Si algo falla, sale sin instalar nada.
set -euo pipefail
R=/home/hq/HQ
ESPERADOS="$R/datos/sandbox/esperados.sha256"
T=$(mktemp -d /root/hq-caja-instalar.XXXXXX)
chmod 700 "$T"
trap 'rm -rf "$T"' EXIT

seguro() {   # $1: ruta absoluta bajo /home/hq; $2: f (archivo) o d (carpeta)
  local p="$1" tipo="$2" parcial=""
  [[ "$p" =~ ^/home/hq/[A-Za-z0-9._/-]+$ && "$p" != *..* ]] || { echo "ruta rara: $p"; exit 1; }
  IFS=/ read -ra partes <<< "${p#/}"
  for i in "${!partes[@]}"; do
    parcial="$parcial/${partes[$i]}"
    [ "$i" -lt 1 ] && continue            # /home es de root; desde /home/hq se exige dueño hq
    [ -L "$parcial" ] && { echo "enlace en el camino: $parcial"; exit 1; }
    [ "$(stat -c %U "$parcial")" = hq ] || { echo "no es de hq: $parcial"; exit 1; }
    [ $(( 0$(stat -c %a "$parcial") & 022 )) -eq 0 ] || { echo "escribible por grupo u otros: $parcial"; exit 1; }
  done
  [ -L /home/hq ] && { echo "/home/hq es un enlace"; exit 1; }
  if [ "$tipo" = f ]; then
    [ -f "$p" ] && [ ! -L "$p" ] && [ "$(stat -c %h "$p")" = 1 ] || { echo "no es un archivo normal: $p"; exit 1; }
  fi
}

seguro "$ESPERADOS" f
cp -P "$ESPERADOS" "$T/esperados.sha256"
[ -f "$T/esperados.sha256" ] && [ ! -L "$T/esperados.sha256" ] || { echo "esperados.sha256 no es un archivo"; exit 1; }
echo "sha256 instalado (izquierda) y esperado según el último commit (derecha):"
mal=0
while read -r h rel; do
  [[ "$rel" =~ ^[A-Za-z0-9._/-]+$ && "$rel" != *..* ]] || { echo "ruta rara en esperados: $rel"; exit 1; }
  seguro "$R/$rel" f
  mkdir -p "$T/src/$(dirname "$rel")"
  cp -P "$R/$rel" "$T/src/$rel"
  [ -f "$T/src/$rel" ] && [ ! -L "$T/src/$rel" ] || { echo "cambió durante la copia: $rel"; exit 1; }
  real=$(sha256sum "$T/src/$rel" | cut -d' ' -f1)
  if [ "$real" = "$h" ]; then echo "  OK $real  $h  $rel"; else echo "  NO $real  $h  $rel"; mal=1; fi
done < "$T/esperados.sha256"
for f in requirements-caja.txt scripts/caja/comun.py scripts/caja/preparar.py scripts/caja/recoger.py \
         scripts/hq-caja.service scripts/hq-caja.path; do
  [ -f "$T/src/$f" ] || { echo "falta en esperados: $f"; exit 1; }
done
ls "$T"/src/datos/sandbox/ruedas/*.whl >/dev/null 2>&1 || { echo "falta la rueda de numpy"; exit 1; }
[ "$mal" = 0 ] || { echo "algún sha256 no coincide: no se instala nada"; exit 1; }
S="$T/src"
chown -R root:root "$S" && chmod -R go-w "$S"

# 1. Usuario propio, sin shell ni home
if ! id hq-caja >/dev/null 2>&1; then
  useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin hq-caja
fi

# 2. Entorno fijo de root: venv con numpy por hash, sin red
install -d -o root -g root -m 755 /opt/hq-caja /opt/hq-caja/src
install -o root -g root -m 644 "$S/requirements-caja.txt" /opt/hq-caja/src/requirements-caja.txt
rm -rf /opt/hq-caja/src/ruedas && install -d -o root -g root -m 755 /opt/hq-caja/src/ruedas
install -o root -g root -m 644 "$S"/datos/sandbox/ruedas/*.whl /opt/hq-caja/src/ruedas/
rm -rf /opt/hq-caja/venv
/usr/bin/python3 -m venv /opt/hq-caja/venv
/opt/hq-caja/venv/bin/pip install -q --no-index --find-links /opt/hq-caja/src/ruedas \
  --require-hashes --no-deps -r /opt/hq-caja/src/requirements-caja.txt
chown -R root:root /opt/hq-caja && chmod -R go-w /opt/hq-caja
{
  echo "python $(/opt/hq-caja/venv/bin/python -c 'import platform; print(platform.python_version())')"
  echo "numpy $(/opt/hq-caja/venv/bin/python -c 'import numpy; print(numpy.__version__)')"
  echo "requirements-caja.txt $(sha256sum /opt/hq-caja/src/requirements-caja.txt | cut -d' ' -f1)"
} > /opt/hq-caja/VERSION
chmod 644 /opt/hq-caja/VERSION

# 3. Ayudantes de root (fuera del alcance de hq)
install -d -o root -g root -m 755 /usr/local/lib/hq-caja
install -o root -g root -m 644 "$S"/scripts/caja/{comun,preparar,recoger}.py /usr/local/lib/hq-caja/

# 4. Carpetas
install -d -o root -g root -m 755 /var/lib/hq-caja
install -d -o root -g hq-caja -m 750 /var/lib/hq-caja/entrada
install -d -o hq-caja -g hq-caja -m 700 /var/lib/hq-caja/salida
install -d -o root -g hq -m 750 /var/lib/hq-caja/hecho
# salida: tmpfs de 300 MB del anfitrión, para que ninguna corrida llene el disco (F3-05). Solo usa
# memoria por lo que se escribe, y recoger.py lo vacía al terminar cada corrida.
MONTAJE="/etc/systemd/system/$(systemd-escape --path --suffix=mount /var/lib/hq-caja/salida)"
cat > "$MONTAJE" <<UNIDAD
# Generado por instalar_caja.sh: salida del sandbox hq-caja con tope total de 300 MB
[Unit]
Description=HQ - salida del sandbox (tmpfs de 300 MB)
[Mount]
What=tmpfs
Where=/var/lib/hq-caja/salida
Type=tmpfs
Options=size=300M,mode=0700,uid=$(id -u hq-caja),gid=$(id -g hq-caja),nosuid,nodev,noexec
[Install]
WantedBy=multi-user.target
UNIDAD
chmod 644 "$MONTAJE"

# La cola la crea hq (no root), sin privilegios. Si estaba cerrada (cola.cerrada), se abre una nueva.
if [ ! -e "$R/datos/sandbox/cola" ]; then
  runuser -u hq -- mkdir -m 700 "$R/datos/sandbox/cola"
  runuser -u hq -- rmdir "$R/datos/sandbox/cola.cerrada" 2>/dev/null || true
fi
seguro "$R/datos/sandbox/cola" d
[ -d "$R/datos/sandbox/cola" ] || { echo "falta datos/sandbox/cola"; exit 1; }

# 5. Unidades
install -o root -g root -m 644 "$S/scripts/hq-caja.service" /etc/systemd/system/hq-caja.service
install -o root -g root -m 644 "$S/scripts/hq-caja.path" /etc/systemd/system/hq-caja.path
systemctl daemon-reload
systemd-analyze verify /etc/systemd/system/hq-caja.service /etc/systemd/system/hq-caja.path "$MONTAJE"
systemctl enable --now "$(basename "$MONTAJE")"
findmnt /var/lib/hq-caja/salida

# 6. sudo de lestard: solo mirar la unidad y su log
tmp=$(mktemp)
cat > "$tmp" <<'REGLA'
# HQ: mirar el sandbox de estrategias (F3-01)
lestard ALL=(root) NOPASSWD: /usr/bin/systemctl --no-pager status hq-caja.service, /usr/bin/systemctl --no-pager status hq-caja.path, /usr/bin/systemd-analyze security hq-caja.service, /usr/bin/systemctl reset-failed hq-caja.service hq-caja.path, /usr/bin/systemctl restart hq-caja.path
lestard ALL=(root) NOEXEC: NOPASSWD: /usr/bin/journalctl --no-pager -u hq-caja, /usr/bin/journalctl --no-pager -n 200 -u hq-caja
REGLA
visudo -cf "$tmp"
install -o root -g root -m 440 "$tmp" /etc/sudoers.d/hq-caja
rm -f "$tmp"
visudo -c

# Resultados de corridas anteriores: carpetas 750 y archivos 640 (root:hq)
find /var/lib/hq-caja/hecho -mindepth 1 -maxdepth 1 -type d -exec chmod 750 {} + -exec chgrp hq {} +
find /var/lib/hq-caja/hecho -mindepth 2 -maxdepth 2 -type f -exec chmod 640 {} + -exec chgrp hq {} +
systemctl reset-failed hq-caja.service hq-caja.path 2>/dev/null || true
systemctl enable hq-caja.path
systemctl restart hq-caja.path
cat /opt/hq-caja/VERSION
echo "sha256 de lo instalado:"
sha256sum /usr/local/lib/hq-caja/*.py /etc/systemd/system/hq-caja.service /etc/systemd/system/hq-caja.path /opt/hq-caja/src/requirements-caja.txt /opt/hq-caja/src/ruedas/*.whl
systemd-analyze security hq-caja.service | tail -1
echo "listo: hq-caja instalado"
echo "prueba de las sondas (corre como hq, sin privilegios):"
if runuser -u hq -- /home/hq/HQ/venv/bin/python /home/hq/HQ/scripts/probar_caja.py; then
  echo "sondas: todas contenidas"
else
  # Regla de la F3-05: con una vía abierta, la caja no acepta trabajos.
  systemctl disable --now hq-caja.path
  echo "=================================================================="
  echo "LA PRUEBA DE LAS SONDAS FALLÓ: hq-caja.path DETENIDO Y DESHABILITADO."
  echo "El sandbox no acepta trabajos hasta corregir y reinstalar."
  echo "=================================================================="
  exit 1
fi
