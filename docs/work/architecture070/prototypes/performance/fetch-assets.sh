#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
base='https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/resolve/e8f8c211226b894fcb81acc59f3b34ba3efd5f42'
fetch(){
 local name="$1" path="$2" sha="$3" cap="$4" tmp
 if test -f "assets/$name"; then echo "$sha  assets/$name"|sha256sum -c -;return;fi
 tmp=$(mktemp -p assets .fetch.XXXXXX)
 trap 'rm -f -- "$tmp"' RETURN
 curl --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 180 --max-filesize "$cap" --output "$tmp" "$base/$path"
 echo "$sha  $tmp" |sha256sum -c -
 ln -- "$tmp" "assets/$name"
}
fetch model_quint8_avx2.onnx onnx/model_quint8_avx2.onnx 98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f 130000000
fetch tokenizer.json tokenizer.json 2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8 20000000
