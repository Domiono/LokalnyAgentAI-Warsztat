#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${CC:=cc}"
C=source/tree-sitter/tree_sitter/core/lib
mkdir -p built
# Standalone host shell worker. No project build scripts or source execution.
"$CC" -std=c11 -O2 -D_DEFAULT_SOURCE -fPIC -I "$C/include" -I "$C/src" -c "$C/src/lib.c" -o built/core.o
for g in cpp kotlin gdscript; do
 G="source/tree-sitter-$g/src"
 "$CC" -std=c11 -O2 -fPIC -I "$G" -c "$G/parser.c" -o "built/$g-parser.o"
 "$CC" -std=c11 -O2 -fPIC -I "$G" -c "$G/scanner.c" -o "built/$g-scanner.o"
done
"$CC" -std=c11 -O2 -Wall -Wextra -Werror -I "$C/include" parser_worker070.c built/*.o -Wl,-z,max-page-size=16384 -Wl,-z,noexecstack -o built/parser_worker070
