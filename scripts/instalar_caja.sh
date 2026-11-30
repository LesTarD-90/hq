#!/usr/bin/env bash
# Instala el sandbox de estrategias hq-caja (F3-01 paso 1, opción c). Lo corre Lestard con sudo:
#   ssh -t homelab2 'sudo bash /home/hq/HQ/scripts/instalar_caja.sh'
# Antes, hq bajó la rueda de numpy (con hash) a /home/hq/HQ/datos/sandbox/ruedas: root no usa la red.
set -euo pipefail
R=/home/hq/HQ

# 1. Usuario propio, sin shell ni home
if ! id hq-caja >/dev/null 2>&1; then
  useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin hq-caja
fi

# 2. Entorno fijo de root: venv con numpy por hash, sin red
install -d -o root -g root -m 755 /opt/hq-caja /opt/hq-caja/src
install -o root -g root -m 644 "$R/requirements-caja.txt" /opt/hq-caja/src/requirements-caja.txt
rm -rf /opt/hq-caja/src/ruedas && install -d -o root -g root -m 755 /opt/hq-caja/src/ruedas
install -o root -g root -m 644 "$R"/datos/sandbox/ruedas/*.whl /opt/hq-caja/src/ruedas/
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
install -o root -g root -m 644 "$R"/scripts/caja/{comun,preparar,recoger}.py /usr/local/lib/hq-caja/

# 4. Carpetas
install -d -o root -g root -m 755 /var/lib/hq-caja
install -d -o root -g hq-caja -m 750 /var/lib/hq-caja/entrada
install -d -o hq-caja -g hq-caja -m 700 /var/lib/hq-caja/salida
install -d -o root -g hq -m 750 /var/lib/hq-caja/hecho
install -d -o hq -g hq -m 700 "$R/datos/sandbox" "$R/datos/sandbox/cola"

# 5. Unidades
install -o root -g root -m 644 "$R/scripts/hq-caja.service" /etc/systemd/system/hq-caja.service
install -o root -g root -m 644 "$R/scripts/hq-caja.path" /etc/systemd/system/hq-caja.path
systemctl daemon-reload
systemd-analyze verify /etc/systemd/system/hq-caja.service /etc/systemd/system/hq-caja.path

# 6. sudo de lestard: solo mirar la unidad y su log
tmp=$(mktemp)
cat > "$tmp" <<'REGLA'
# HQ: mirar el sandbox de estrategias (F3-01)
lestard ALL=(root) NOPASSWD: /usr/bin/systemctl --no-pager status hq-caja.service, /usr/bin/systemctl --no-pager status hq-caja.path, /usr/bin/systemd-analyze security hq-caja.service
lestard ALL=(root) NOEXEC: NOPASSWD: /usr/bin/journalctl --no-pager -u hq-caja, /usr/bin/journalctl --no-pager -n 200 -u hq-caja
REGLA
visudo -cf "$tmp"
install -o root -g root -m 440 "$tmp" /etc/sudoers.d/hq-caja
rm -f "$tmp"
visudo -c

systemctl enable --now hq-caja.path
cat /opt/hq-caja/VERSION
systemd-analyze security hq-caja.service | tail -1
echo "listo: hq-caja instalado"
