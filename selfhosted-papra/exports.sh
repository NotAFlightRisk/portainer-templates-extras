secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export PAPRA_AUTH_SECRET="$(secret PAPRA_AUTH_SECRET 64)"
