secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export DOLIBARR_SECRET_KEY="$(secret DOLIBARR_SECRET_KEY 64)"
export DOLIBARR_DB_PASSWORD="$(secret DOLIBARR_DB_PASSWORD 32)"
