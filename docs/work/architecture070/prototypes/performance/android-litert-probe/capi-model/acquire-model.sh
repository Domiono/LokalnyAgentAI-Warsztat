#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
model=build/gemma-4-E4B-it.litertlm
size=3486040064
sha=5fe10535721076d52470ace26f54952b1648fbbaf5e56f707e5432a74dc5bd1d
url='https://huggingface.co/litert-community/gemma-4-E4B-it-litert-lm/resolve/b36a48015f01c40eb6f973fc4dd3b7e67d1f734e/gemma-4-E4B-it.litertlm'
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
