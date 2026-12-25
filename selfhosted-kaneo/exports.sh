secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export KANEO_SECRET="$(secret KANEO_SECRET 64)"
export KANEO_DB_PASSWORD="$(secret KANEO_DB_PASSWORD 64)"
export KANEO_NOTIFICATION_KEY="$(secret KANEO_NOTIFICATION_KEY 64)"
