#!/usr/bin/env bash
# F3-04, prueba en vivo del freno: con la cola rota (un enlace), la unidad .path dispara en bucle y
# systemd la frena. Cuenta los arranques en un minuto, espera el aviso de hq.service y reinicia.
# Lo corre lestard (usa sus reglas de sudo de hq-caja). Manda un aviso real por Telegram.
set -euo pipefail
C=/home/hq/HQ/datos/sandbox
sudo -n -u hq bash -c "set -e; mv $C/cola $C/cola.buena; mkdir -m 700 $C/cola.rota; mkdir $C/cola.rota/20261130000000-0123abcd; echo 1 > $C/cola.rota/20261130000000-0123abcd/listo; ln -s cola.rota $C/cola"
avisos_antes=$(sudo -n journalctl --no-pager -n 200 -u hq | grep -c "sandbox en falla: hq-caja.path" || true)
contar() { sudo -n journalctl --no-pager -u hq-caja | grep -c "Starting hq-caja.service" || true; }
antes=$(contar)
sleep 70
arranques=$(( $(contar) - antes ))
echo "arranques en 70 s: $arranques (tope esperado: 120 por minuto)"
systemctl is-failed hq-caja.service hq-caja.path || true
sudo -n -u hq bash -c "set -e; rm $C/cola; rm -rf $C/cola.rota; mv $C/cola.buena $C/cola"
echo "esperando el aviso de hq.service (revisa cada 5 min)..."
for i in $(seq 1 40); do
  n=$(sudo -n journalctl --no-pager -n 200 -u hq | grep -c "sandbox en falla: hq-caja.path" || true)
  if [ "${n:-0}" -gt "${avisos_antes:-0}" ]; then echo "aviso enviado"; break; fi
  sleep 10
done
sudo -n systemctl reset-failed hq-caja.service hq-caja.path
sudo -n systemctl restart hq-caja.path
systemctl is-active hq-caja.path
