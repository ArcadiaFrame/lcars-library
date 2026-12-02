#!/bin/sh
# Build the index from the mounted records, keep it fresh, then run the app.
# BUILD_INDEX=0 (the players service) only waits for the index the GM service builds.
set -e
DB="${LIBRARY_DB:-/data/library.sqlite}"

build() {
  python "$LCARS_ROOT/tools/validate.py" >/tmp/validate.log 2>&1 \
    || echo "warning: validate.py found problems (see below); indexing anyway"; tail -n 3 /tmp/validate.log
  python "$LCARS_ROOT/tools/build_index.py" --out "$DB"
}

if [ "$BUILD_INDEX" = "1" ]; then
  if [ ! -d "$LCARS_ROOT/data/records" ]; then
    echo "No records at $LCARS_ROOT/data/records. Mount the lcars-library folder there (see docker-compose.yml)." >&2
    exit 1
  fi
  build
  if [ "${REINDEX_SECONDS:-0}" -gt 0 ]; then
    # After a git pull, rebuild when any record, vocab, schema or workspace file is newer than the index.
    ( while sleep "$REINDEX_SECONDS"; do
        if [ -n "$(find "$LCARS_ROOT/data" "$LCARS_ROOT/schema" "${LCARS_WORKSPACE:-$LCARS_ROOT/campaign}" -type f -newer "$DB" 2>/dev/null | head -n 1)" ]; then
          echo "records changed: rebuilding the index"; build || echo "index rebuild failed; keeping the old one"
        fi
      done ) &
  fi
else
  echo "waiting for $DB"
  while [ ! -f "$DB" ]; do sleep 2; done
fi

exec node build/index.js
