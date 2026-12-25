secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export FIREFLY_APP_KEY="$(secret FIREFLY_APP_KEY 32)"
export FIREFLY_CRON_TOKEN="$(secret FIREFLY_CRON_TOKEN 32)"
export FIREFLY_DB_PASSWORD="$(secret FIREFLY_DB_PASSWORD 64)"
