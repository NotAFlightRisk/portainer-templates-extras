secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export WAKAPI_PASSWORD_SALT="$(secret WAKAPI_PASSWORD_SALT 64)"
export WAKAPI_COOKIE_KEY="$(secret WAKAPI_COOKIE_KEY 32 | base64 | tr -d '\n')"
