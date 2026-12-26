secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export LINKWARDEN_SECRET="$(secret LINKWARDEN_SECRET 64)"
export LINKWARDEN_DB_PASSWORD="$(secret LINKWARDEN_DB_PASSWORD 64)"
export LINKWARDEN_SEARCH_KEY="$(secret LINKWARDEN_SEARCH_KEY 64)"
