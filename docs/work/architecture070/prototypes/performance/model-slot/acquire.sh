#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
fetch(){
 local f="$1" u="$2" sha="$3" cap="$4" bytes="$5" part
 if test -f "$f"; then echo "$sha  $f"|sha256sum -c -;return;fi
 part=$(mktemp -p . .download.XXXXXX)
 trap 'rm -f -- "$part"' RETURN
 curl --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 420 --max-filesize "$cap" --output "$part" "$u"
 echo "$sha  $part" | sha256sum -c -
 if test "$bytes" -gt 0; then test "$(stat -c %s "$part")" -eq "$bytes";fi
 ln -- "$part" "$f"
}
fetch runtime.tar.gz 'https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-ubuntu-x64.tar.gz' 20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83 30000000 0
mkdir -p runtime
python - <<'PY'
import tarfile
from pathlib import Path
with tarfile.open('runtime.tar.gz') as t:
 assert sum(m.size for m in t.getmembers())<200_000_000
 t.extractall('runtime',filter='data')
files=list(Path('runtime').rglob('llama-server'));assert len(files)==1 and files[0].is_file()
print(files[0])
PY
fetch muszka-q5.gguf 'https://huggingface.co/Fibogacci/muszka-instruct-1.5b-v1.0-GGUF/resolve/599f80a0ab87b5611deec43bb1652a9ddb2e0c18/muszka-instruct-1.5b-v1.0-Q5_K_M.gguf' ad219d807f1be66868cd38c9e96dc74f5c42f949c1e0e70ec52b7b2ff10a804d 1200000000 1137800288
