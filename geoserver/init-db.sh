#!/bin/sh
set -e
cd /
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /sql/00_run_all.sql
