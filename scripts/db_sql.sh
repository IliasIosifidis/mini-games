#!/usr/bin/env bash
# Run SQL against the mini-games Postgres.
#
#   ./scripts/db_sql.sh                          interactive psql
#   ./scripts/db_sql.sh "select * from users"    one command
#   ./scripts/db_sql.sh < some_file.sql          run a file
#
# Where (default: k8s):
#   DB_TARGET=k8s       pod postgres-0 in namespace minigames
#   DB_TARGET=compose   compose container survive-or-die_postgres_1
set -euo pipefail

TARGET="${DB_TARGET:-k8s}"
DB_USER="${DB_USER:-minigames}"
DB_NAME="${DB_NAME:-minigames}"
PSQL=(psql -U "$DB_USER" -d "$DB_NAME" -v ON_ERROR_STOP=1)

# terminal flags: none for a single command, -it when typing interactively, -i for piped input
if [[ $# -gt 0 ]]; then
    TTY=()
    PSQL+=(-c "$*")
elif [[ -t 0 ]]; then
    TTY=(-it)
else
    TTY=(-i)
fi

case "$TARGET" in
    k8s)
        exec kubectl -n "${DB_NAMESPACE:-minigames}" exec "${TTY[@]}" "${DB_POD:-postgres-0}" -- "${PSQL[@]}"
        ;;
    compose)
        exec podman exec "${TTY[@]}" "${DB_CONTAINER:-survive-or-die_postgres_1}" "${PSQL[@]}"
        ;;
    *)
        echo "DB_TARGET must be 'k8s' or 'compose', got '$TARGET'" >&2
        exit 1
        ;;
esac