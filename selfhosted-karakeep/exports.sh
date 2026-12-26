secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export KARAKEEP_SECRET="$(secret KARAKEEP_SECRET 64)"
export KARAKEEP_SEARCH_KEY="$(secret KARAKEEP_SEARCH_KEY 64)"
