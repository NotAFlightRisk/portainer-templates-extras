secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export TEABLE_SECRET="$(secret TEABLE_SECRET 64)"
export TEABLE_DB_PASSWORD="$(secret TEABLE_DB_PASSWORD 64)"
