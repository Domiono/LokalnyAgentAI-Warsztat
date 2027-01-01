#!/usr/bin/env bash
set -euo pipefail
export RUNNER_TEMP="$(mktemp -d)"
trap 'rm -rf -- "$RUNNER_TEMP"' EXIT
export GITHUB_RUN_ID=12345678 GITHUB_RUN_ATTEMPT=1
source "$(dirname "$0")/scratch_cleanup.sh"
mkdir -p "$(owned_scratch)/deep";printf private > "$(owned_scratch)/deep/fixture"
mkdir "$RUNNER_TEMP/unrelated";printf preserve > "$RUNNER_TEMP/unrelated/keep"
cleanup_scratch
[[ ! -e "$(owned_scratch)" && "$(cat "$RUNNER_TEMP/unrelated/keep")" = preserve ]]
cleanup_scratch # idempotent
ln -s "$RUNNER_TEMP/unrelated" "$(owned_scratch)"
if cleanup_scratch; then echo 'FAIL symlink accepted';exit 1;fi
[[ -L "$(owned_scratch)" && "$(cat "$RUNNER_TEMP/unrelated/keep")" = preserve ]]
unlink "$(owned_scratch)"
GITHUB_RUN_ID=bad
if owned_scratch; then echo 'FAIL invalid ID';exit 1;fi
printf 'PASS actual scoped cleanup, idempotent, unrelated preserved, symlink and invalid ID held\n'
