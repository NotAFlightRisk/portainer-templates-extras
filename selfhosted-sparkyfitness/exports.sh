secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export SPARKYFITNESS_ENCRYPTION_KEY="$(secret SPARKYFITNESS_ENCRYPTION_KEY 64)"
export SPARKYFITNESS_AUTH_SECRET="$(secret SPARKYFITNESS_AUTH_SECRET 32 | base64 | tr -d '\n')"
export SPARKYFITNESS_DB_PASSWORD="$(secret SPARKYFITNESS_DB_PASSWORD 64)"
