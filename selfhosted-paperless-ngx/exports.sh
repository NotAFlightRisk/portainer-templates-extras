secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export PAPERLESS_SECRET_KEY="$(secret PAPERLESS_SECRET_KEY 64)"
export PAPERLESS_DB_PASSWORD="$(secret PAPERLESS_DB_PASSWORD 64)"
