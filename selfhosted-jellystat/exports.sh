secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export JELLYSTAT_JWT_SECRET="$(secret JELLYSTAT_JWT_SECRET 64)"
export JELLYSTAT_DB_PASSWORD="$(secret JELLYSTAT_DB_PASSWORD 32)"
