secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export PWPUSH_MASTER_KEY="$(secret PWPUSH_MASTER_KEY 64)"
export PWPUSH_SECRET_KEY_BASE="$(secret PWPUSH_SECRET_KEY_BASE 128)"
