secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export UMAMI_SECRET="$(secret UMAMI_SECRET 64)"
export UMAMI_DB_PASSWORD="$(secret UMAMI_DB_PASSWORD 64)"
export UMAMI_TWO_FACTOR_KEY="$(secret UMAMI_TWO_FACTOR_KEY 64)"
