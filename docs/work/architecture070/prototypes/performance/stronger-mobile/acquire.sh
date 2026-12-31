#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
model_url='https://huggingface.co/litert-community/gemma-4-E4B-it-litert-lm/resolve/b36a48015f01c40eb6f973fc4dd3b7e67d1f734e/gemma-4-E4B-it.litertlm'
wheel_url='https://files.pythonhosted.org/packages/b8/47/c273b02d2f0bd97fc90707d18ed99918ade660f8d5d5a7a7142a25c6c223/litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
model='gemma-4-E4B-it.litertlm'; wheel='litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
verify(){ test "$(stat -c%s "$1")" = "$2"; printf '%s  %s\n' "$3" "$1" | sha256sum -c -; }
test ! -e "$model" && test ! -e "$wheel" && test ! -e deps
curl --fail --location --proto '=https' --connect-timeout 20 --max-time 120 --max-filesize 31594965 -o "$wheel.part" "$wheel_url"
verify "$wheel.part" 31594965 abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709
mv "$wheel.part" "$wheel"
# Isolated wheel install, no dependency lookup or network and local verified wheel only.
python -m pip install --no-index --no-deps --target deps "$wheel"
curl --fail --location --proto '=https' --connect-timeout 30 --max-time 1200 --max-filesize 3486040064 -o "$model.part" "$model_url"
verify "$model.part" 3486040064 5fe10535721076d52470ace26f54952b1648fbbaf5e56f707e5432a74dc5bd1d
mv "$model.part" "$model"
printf 'Verified exact wheel and model; no model loaded.\n'
