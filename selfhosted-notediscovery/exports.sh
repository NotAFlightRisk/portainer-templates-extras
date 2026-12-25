secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export NOTEDISCOVERY_SECRET_KEY="$(secret NOTEDISCOVERY_SECRET_KEY 64)"
