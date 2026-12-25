secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export MAILARCHIVER_DB_PASSWORD="$(secret MAILARCHIVER_DB_PASSWORD 64)"
export MAILARCHIVER_CREDENTIAL_KEY="$(secret MAILARCHIVER_CREDENTIAL_KEY 32 | base64 | tr -d '\n')"
