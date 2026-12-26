secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export TANDOOR_SECRET_KEY="$(secret TANDOOR_SECRET_KEY 64)"
export TANDOOR_DB_PASSWORD="$(secret TANDOOR_DB_PASSWORD 64)"
