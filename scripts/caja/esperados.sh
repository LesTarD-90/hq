#!/usr/bin/env bash
# Lo corre hq ANTES del sudo: sha256 de cada archivo que instalará instalar_caja.sh, tomados del
# último commit (git show HEAD:...) y, para la rueda, del archivo bajado con hash. Si la copia de
# trabajo difiere del commit, se detiene. Escribe datos/sandbox/esperados.sha256.
set -euo pipefail
cd /home/hq/HQ
salida=datos/sandbox/esperados.sha256
: > "$salida.tmp"
for f in requirements-caja.txt scripts/caja/comun.py scripts/caja/preparar.py scripts/caja/recoger.py \
         scripts/hq-caja.service scripts/hq-caja.path; do
  commit=$(git show "HEAD:$f" | sha256sum | cut -d' ' -f1)
  trabajo=$(sha256sum "$f" | cut -d' ' -f1)
  [ "$commit" = "$trabajo" ] || { echo "$f difiere del último commit"; exit 1; }
  echo "$commit  $f" >> "$salida.tmp"
done
for w in datos/sandbox/ruedas/*.whl; do
  h=$(sha256sum "$w" | cut -d' ' -f1)
  grep -q "sha256:$h" requirements-caja.txt || { echo "$w no está en requirements-caja.txt"; exit 1; }
  echo "$h  $w" >> "$salida.tmp"
done
mv "$salida.tmp" "$salida"
cat "$salida"
