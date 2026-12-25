secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export ZIPLINE_SECRET="$(secret ZIPLINE_SECRET 64)"
export ZIPLINE_DB_PASSWORD="$(secret ZIPLINE_DB_PASSWORD 64)"
