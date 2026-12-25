secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export SURE_SECRET_KEY_BASE="$(secret SURE_SECRET_KEY_BASE 128)"
export SURE_DB_PASSWORD="$(secret SURE_DB_PASSWORD 64)"
