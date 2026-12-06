# !/usr/bin/env bash
# Run SQL against the local dev Postgres container.
# ./scripts/db_sql                          interactive psql
# ./scripts/db_sql "select * from users:"   one command
# ./scripts/db_sql <some_file.sql           run a file
set -euo pipefail

CONTAINER="${DB_CONTAINER:-mg-postgres}"
DB_USER="${DB_USER:-minigames}"
DB_NAME="${DB_NAME:-minigames}"
PSQL=(psql -U "$DB_USER" -d "$DB_NAME" -v ON_ERROR_STOP=1)

if [[ $# -gt 0 ]]; then
    exec podman exec "$CONTAINER" "${PSQL[@]}" -c "$*"
elif [[ -t 0 ]]; then
    exec podman exec -it "$CONTAINER" "${PSQL[@]}"
else
    exec podman exec -i "$CONTAINER" "${PSQL[@]}"
fi