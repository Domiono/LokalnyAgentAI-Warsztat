# Sourced only by disposable one-shot runner. No caller path argument accepted.
# Exact unique runner-owned directory; no broad rm or shared SDK/cache.
owned_scratch(){
  [[ "${GITHUB_RUN_ID:-}" =~ ^[0-9]+$ && "${GITHUB_RUN_ATTEMPT:-}" =~ ^[0-9]+$ && -n "${RUNNER_TEMP:-}" ]] || return 1
  local root
  root=$(realpath -- "$RUNNER_TEMP") || return 1
  [[ -d "$root" && "$root" != / ]] || return 1
  printf '%s/bob-diffusion-cpu071-%s-%s\n' "$root" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT"
}
cleanup_scratch(){
  local path
  path=$(owned_scratch) || return 1
  [[ ! -L "$path" ]] || return 1
  if [[ -e "$path" ]]; then
    [[ -d "$path" ]] || return 1
    rm -rf --one-file-system -- "$path" || return 1
  fi
  [[ ! -e "$path" && ! -L "$path" ]]
}
