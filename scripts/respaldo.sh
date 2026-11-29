#!/bin/sh
# Respaldo diario de datos/registro.db de HQ a homelab1 (~/respaldos/hq). Corre como hq
# desde respaldo-hq.service (06:00 UTC). secrets/ NO se respalda (F1-03): se recrea a mano.
# - Copia en caliente segura con sqlite3 .backup + PRAGMA integrity_check.
# - La llave ~/.ssh/respaldo_homelab1 en homelab1 solo permite rrsync -wo -no-del -no-overwrite
#   sobre ~/respaldos/hq: puede escribir, pero no leer, borrar ni sobrescribir respaldos.
# - Aquí se guardan los últimos 14 días.
set -eu
RAIZ=/home/hq/HQ
LOCAL=/home/hq/respaldos
umask 077
mkdir -p "$LOCAL"
chmod 700 "$LOCAL"

NOMBRE="registro-$(date -u +%Y-%m-%dT%H%MZ).db"
TMP="$LOCAL/.$NOMBRE"
rm -f "$TMP"
sqlite3 "$RAIZ/datos/registro.db" ".backup '$TMP'"
INTEGRIDAD="$(sqlite3 "$TMP" 'PRAGMA integrity_check')"
if [ "$INTEGRIDAD" != "ok" ]; then
    echo "integrity_check falló: $INTEGRIDAD" >&2
    rm -f "$TMP"
    exit 1
fi
gzip -9 -c "$TMP" > "$LOCAL/$NOMBRE.gz"
rm -f "$TMP"
( cd "$LOCAL" && sha256sum "$NOMBRE.gz" > "$NOMBRE.gz.sha256" )

rsync -a -e "ssh -F /home/hq/.ssh/config" "$LOCAL/$NOMBRE.gz" "$LOCAL/$NOMBRE.gz.sha256" homelab1-respaldo:/

find "$LOCAL" -name 'registro-*.db.gz*' -mtime +14 -delete
echo "respaldo enviado a homelab1: $NOMBRE.gz ($(stat -c %s "$LOCAL/$NOMBRE.gz") bytes)"
