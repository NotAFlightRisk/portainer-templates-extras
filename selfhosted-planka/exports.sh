secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export PLANKA_SECRET_KEY="$(secret PLANKA_SECRET_KEY 64)"
export PLANKA_DB_PASSWORD="$(secret PLANKA_DB_PASSWORD 64)"
