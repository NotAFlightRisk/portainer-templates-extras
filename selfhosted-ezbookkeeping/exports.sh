secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export EZBOOKKEEPING_SECRET_KEY="$(secret EZBOOKKEEPING_SECRET_KEY 64)"
export EZBOOKKEEPING_DB_PASSWORD="$(secret EZBOOKKEEPING_DB_PASSWORD 64)"
