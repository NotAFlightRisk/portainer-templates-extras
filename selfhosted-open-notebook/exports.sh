secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export OPEN_NOTEBOOK_ENCRYPTION_KEY="$(secret OPEN_NOTEBOOK_ENCRYPTION_KEY 64)"
export OPEN_NOTEBOOK_DB_PASSWORD="$(secret OPEN_NOTEBOOK_DB_PASSWORD 32)"
