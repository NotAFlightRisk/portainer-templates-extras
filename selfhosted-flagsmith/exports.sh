secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export FLAGSMITH_SECRET="$(secret FLAGSMITH_SECRET 64)"
export FLAGSMITH_DB_PASSWORD="$(secret FLAGSMITH_DB_PASSWORD 64)"
