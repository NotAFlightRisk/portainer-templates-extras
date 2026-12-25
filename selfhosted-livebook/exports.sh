secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export LIVEBOOK_SECRET_KEY_BASE="$(secret LIVEBOOK_SECRET_KEY_BASE 48 | base64 | tr -d '\n')"
