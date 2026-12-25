secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export SNIPEIT_APP_KEY="$(secret SNIPEIT_APP_KEY 32)"
export SNIPEIT_DB_PASSWORD="$(secret SNIPEIT_DB_PASSWORD 32)"
