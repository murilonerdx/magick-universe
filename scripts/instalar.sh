#!/usr/bin/env bash
# Instala o estúdio (Linux x64, root): Blender LTS verificado + extensões oficiais. Pode rodar de novo.
set -euo pipefail
V=5.2.6; D=/opt/blender; B=https://download.blender.org/release/Blender5.2; F=blender-$V-linux-x64.tar.xz
if ! "$D/blender" --version 2>/dev/null | grep -q "$V"; then
  mkdir -p "$D"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
  curl -sSf -o "$T/$F" "$B/$F"
  (cd "$T" && curl -sSf "$B/blender-$V.sha256" | grep " $F\$" | sha256sum -c -)
  tar xf "$T/$F" -C "$D" --strip-components=1
  ln -sf "$D/blender" /usr/local/bin/blender
fi
# EGL por software: necessário para o EEVEE sem placa de vídeo
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -qq; apt-get install -y -qq libegl1 libgl1-mesa-dri; }
command -v ffmpeg >/dev/null || apt-get install -y -qq ffmpeg
blender --online-mode -c extension sync >/dev/null
INST=$(blender -c extension list 2>/dev/null | grep '\[installed\]' || true)
for e in mpfb moveset autonomic wiggle_2 sapling_tree_gen antlandscape; do
  grep -q " $e " <<<"$INST" || blender --online-mode -c extension install -s -e "$e" >/dev/null
done
blender -c extension list 2>/dev/null | grep '\[installed\]'
