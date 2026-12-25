secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export TUDUDI_SESSION_SECRET="$(secret TUDUDI_SESSION_SECRET 128)"
export TUDUDI_DB_PASSWORD="$(secret TUDUDI_DB_PASSWORD 64)"
