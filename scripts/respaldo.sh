#!/bin/sh
# Respaldo diario de datos/registro.db de HQ (y, desde la F4-01, coordinador.db, el registro del
# ensayo y datos/ideas y datos/hipotesis) a homelab1 (~/respaldos/hq). Corre como hq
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

SELLO="$(date -u +%Y-%m-%dT%H%MZ)"
ENVIAR=""

# Copia en caliente de una base SQLite, con integrity_check, comprimida y con su sha256.
respaldar_base() {  # $1 = ruta de la base, $2 = prefijo del nombre
    [ -f "$1" ] || return 0
    nombre="$2-$SELLO.db"
    tmp="$LOCAL/.$nombre"
    rm -f "$tmp"
    sqlite3 "$1" ".backup '$tmp'"
    integridad="$(sqlite3 "$tmp" 'PRAGMA integrity_check')"
    if [ "$integridad" != "ok" ]; then
        echo "integrity_check falló en $2: $integridad" >&2
        rm -f "$tmp"
        exit 1
    fi
    gzip -9 -c "$tmp" > "$LOCAL/$nombre.gz"
    rm -f "$tmp"
    ( cd "$LOCAL" && sha256sum "$nombre.gz" > "$nombre.gz.sha256" )
    ENVIAR="$ENVIAR $LOCAL/$nombre.gz $LOCAL/$nombre.gz.sha256"
}

respaldar_base "$RAIZ/datos/registro.db" registro
# F4-01: estado del Coordinador, registro del ensayo y archivos de cada idea e hipótesis.
respaldar_base "$RAIZ/datos/coordinador.db" coordinador
respaldar_base "$RAIZ/datos/ensayo/registro.db" ensayo
CARPETAS=""
for d in ideas hipotesis; do
    [ -d "$RAIZ/datos/$d" ] && CARPETAS="$CARPETAS $d"
done
if [ -n "$CARPETAS" ]; then
    nombre="ideas-$SELLO.tar.gz"
    # shellcheck disable=SC2086
    tar -C "$RAIZ/datos" -czf "$LOCAL/$nombre" $CARPETAS
    ( cd "$LOCAL" && sha256sum "$nombre" > "$nombre.sha256" )
    ENVIAR="$ENVIAR $LOCAL/$nombre $LOCAL/$nombre.sha256"
fi

# shellcheck disable=SC2086
rsync -a -e "ssh -F /home/hq/.ssh/config" $ENVIAR homelab1-respaldo:/

for patron in 'registro-*.db.gz*' 'coordinador-*.db.gz*' 'ensayo-*.db.gz*' 'ideas-*.tar.gz*'; do
    find "$LOCAL" -name "$patron" -mtime +14 -delete
done
echo "respaldo enviado a homelab1 ($SELLO):$(for f in $ENVIAR; do case "$f" in *.sha256) ;; *) printf ' %s (%s bytes)' "$(basename "$f")" "$(stat -c %s "$f")";; esac; done)"
