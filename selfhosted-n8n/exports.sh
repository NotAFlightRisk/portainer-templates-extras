secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export N8N_RUNNERS_AUTH_TOKEN="$(secret N8N_RUNNERS_AUTH_TOKEN 64)"
