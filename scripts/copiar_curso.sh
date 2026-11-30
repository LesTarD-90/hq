#!/usr/bin/env bash
# Copia el código del curso de la Mac a homelab2:/home/hq/HQ/biblioteca/curso/ (F2-01 paso 4).
# Se corre en la Mac como Lestard. No pasa por git: el curso tiene derechos de autor.
#   1. comprueba MANIFIESTO.sha256 en la Mac;
#   2. rsync por SSH a una carpeta temporal de lestard (700) en homelab2, sin el .tar ni .DS_Store;
#   3. comprueba el manifiesto allá y pasa los archivos a hq con `sudo -u hq` (tar por tubería);
#   4. hq comprueba el manifiesto otra vez, cambia la carpeta de golpe y se borra la temporal.
# Uso: scripts/copiar_curso.sh [carpeta_origen]
set -euo pipefail

ORIGEN="${1:-$HOME/homelab/Biblioteca/curso}"
HOST="${HQ_HOST:-homelab2}"
TEMP=".hq-curso-temporal"

cd "$ORIGEN"
shasum -a 256 -c --quiet MANIFIESTO.sha256
esperados=$(wc -l < MANIFIESTO.sha256 | tr -d ' ')
echo "Mac: manifiesto OK ($esperados archivos)"

ssh "$HOST" "umask 077 && rm -rf ~/$TEMP && mkdir ~/$TEMP"
rsync -a --delete --exclude='*.tar' --exclude='.DS_Store' "$ORIGEN/" "$HOST:$TEMP/"

ssh "$HOST" "ESPERADOS=$esperados TEMP=$TEMP bash -s" <<'REMOTO'
set -euo pipefail
trap 'rm -rf ~/"$TEMP"' EXIT
cd ~/"$TEMP"
sha256sum -c --quiet MANIFIESTO.sha256
extra=$(comm -13 <(awk '{print "./"$2}' MANIFIESTO.sha256 | sort) <(find . -type f ! -name MANIFIESTO.sha256 | sort))
if [ -n "$extra" ]; then echo "archivos fuera del manifiesto:"; echo "$extra"; exit 1; fi
echo "homelab2 (lestard): manifiesto OK"
tar -cf - . | sudo -n -u hq env ESPERADOS="$ESPERADOS" bash -c '
  set -euo pipefail
  d=/home/hq/HQ/biblioteca
  rm -rf "$d/curso.nuevo" "$d/curso.viejo"
  mkdir -m 700 "$d/curso.nuevo"
  tar -C "$d/curso.nuevo" --no-same-owner -xf -
  cd "$d/curso.nuevo"
  sha256sum -c --quiet MANIFIESTO.sha256
  n=$(find . -name "*.py" | wc -l)
  [ "$n" -eq "$ESPERADOS" ] || { echo "hay $n .py y el manifiesto dice $ESPERADOS"; exit 1; }
  if [ -d "$d/curso" ]; then mv "$d/curso" "$d/curso.viejo"; fi
  mv "$d/curso.nuevo" "$d/curso"
  rm -rf "$d/curso.viejo"
  echo "homelab2 (hq): manifiesto OK, $n .py en $d/curso"
'
REMOTO
