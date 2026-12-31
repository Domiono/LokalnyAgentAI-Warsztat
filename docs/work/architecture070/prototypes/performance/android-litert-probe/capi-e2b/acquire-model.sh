#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
model=build/gemma-4-E2B-it.litertlm
size=2481831936
sha=3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415
url='https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm/resolve/c6a1202a829ddd234650c1adaebfa7215c935c8b/gemma-4-E2B-it.litertlm'
mkdir -p build
python verify_model_meta.py
test "$(df -P -B1 build | awk 'NR==2{print $4}')" -ge 9000000000
if [ ! -f "$model" ]; then
  trap 'rm -f "$model.partial"' EXIT
  curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 600 --max-filesize "$size" -o "$model.partial" "$url"
  test "$(stat -c %s "$model.partial")" = "$size"
  echo "$sha  $model.partial" | sha256sum -c
  mv "$model.partial" "$model"
fi
test "$(stat -c %s "$model")" = "$size"
echo "$sha  $model"|sha256sum -c
printf '%s %s\n' "$size" "$sha" > build/model-proof.txt
