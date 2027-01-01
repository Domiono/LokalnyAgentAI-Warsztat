#!/usr/bin/env bash
# Exact two public source repositories only; no model, Khronos, bundled codec or frontend downloads.
set -euo pipefail
umask 077
root=$(realpath -- "$1")
here=$(cd -- "$(dirname -- "$0")" && pwd)
[[ -d "$root" && ! -e "$root/upstream" ]]
git init -q "$root/upstream"
timeout -k 5s 120s git -C "$root/upstream" -c core.autocrlf=false -c protocol.file.allow=never fetch --depth 1   https://github.com/leejet/stable-diffusion.cpp.git b7a74e68d7409924f57fb52d3d721772d1084853
git -C "$root/upstream" -c core.autocrlf=false checkout --detach FETCH_HEAD
test "$(git -C "$root/upstream" rev-parse HEAD)" = b7a74e68d7409924f57fb52d3d721772d1084853
test "$(git -C "$root/upstream" rev-parse HEAD^{tree})" = ead833b4d8da7311f08369f7034b0372a2f6f6a2
test "$(git -C "$root/upstream" ls-tree HEAD ggml | awk '{print $3}')" = d25b121ce1d6ae0c7e62ad080460d9fc1e46dd93
test "$(git -C "$root/upstream" config --file .gitmodules --get submodule.ggml.url)" = https://github.com/leejet/ggml.git
timeout -k 5s 120s git -C "$root/upstream" -c core.autocrlf=false -c protocol.file.allow=never submodule update --init --depth 1 ggml
python3 "$here/check_sources.py" "$root"
test ! -e "$root/headers" && test ! -e "$root/loader"
test "$(du -sk "$root/upstream" | awk '{print $1}')" -lt 524288
