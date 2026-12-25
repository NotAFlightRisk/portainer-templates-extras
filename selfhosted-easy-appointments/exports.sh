secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\n' | head -c "$2"
}
export EASYAPPOINTMENTS_DB_PASSWORD="$(secret EASYAPPOINTMENTS_DB_PASSWORD 32)"
