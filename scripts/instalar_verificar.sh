#!/usr/bin/env bash
# Instala la unidad hq-verificar y su regla de sudo (F2-01 paso 4). Lo corre Lestard con sudo:
#   ssh -t homelab2 'sudo bash /home/hq/HQ/scripts/instalar_verificar.sh'
set -euo pipefail

install -d -o hq -g hq -m 750 /home/hq/HQ/datos/biblioteca
install -o root -g root -m 644 /home/hq/HQ/scripts/hq-verificar.service /etc/systemd/system/hq-verificar.service

tmp=$(mktemp)
cat > "$tmp" <<'REGLA'
# HQ: lanzar y mirar el verificador del curso (F2-01)
lestard ALL=(root) NOPASSWD: /usr/bin/systemctl start hq-verificar.service, /usr/bin/systemctl --no-pager status hq-verificar.service
lestard ALL=(root) NOEXEC: NOPASSWD: /usr/bin/journalctl --no-pager -u hq-verificar, /usr/bin/journalctl --no-pager -n 200 -u hq-verificar
REGLA
visudo -cf "$tmp"
install -o root -g root -m 440 "$tmp" /etc/sudoers.d/hq-verificar
rm -f "$tmp"
visudo -c

systemctl daemon-reload
systemd-analyze verify /etc/systemd/system/hq-verificar.service
echo "listo: hq-verificar instalado"
