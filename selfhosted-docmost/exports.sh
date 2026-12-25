secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export DOCMOST_SECRET="$(secret DOCMOST_SECRET 64)"
export DOCMOST_DB_PASSWORD="$(secret DOCMOST_DB_PASSWORD 64)"
