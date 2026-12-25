secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export YOURLS_DB_PASSWORD="$(secret YOURLS_DB_PASSWORD 32)"
export YOURLS_COOKIE_KEY="$(secret YOURLS_COOKIE_KEY 64)"
