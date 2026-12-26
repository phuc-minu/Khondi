#!/bin/sh
# Database roles for Azure (T0036). Runs as a Container Apps job because the database
# has no public address. Connection settings come from PGHOST, PGDATABASE and PGSSLMODE.
# roles: creates khondi_migrate and khondi_app. Run before the first migration.
# verify: removes khondi_app access to Alembic's history. Run after each migration.
set -eu
export PGCONNECT_TIMEOUT=15

# run <user> <password>: runs the SQL on stdin, stopping at the first error.
run() {
  PGPASSWORD="$2" psql -X -q -v ON_ERROR_STOP=1 -U "$1"
}

# \password hashes on the client, so the server and its logs never see the password.
# Without a terminal it reads the two answers from stdin.
set_password() {
  printf '%s\n%s\n' "$2" "$2" |
    PGPASSWORD="$PGADMIN_PASSWORD" psql -X -q -v ON_ERROR_STOP=1 -U "$PGADMIN_USER" \
      -c "\\password $1" >/dev/null
}

case "${1:-}" in
roles)
  : "${PGADMIN_USER:?}" "${PGADMIN_PASSWORD:?}" "${MIGRATE_PASSWORD:?}" "${APP_PASSWORD:?}"
  run "$PGADMIN_USER" "$PGADMIN_PASSWORD" <<'SQL'
SELECT 'CREATE ROLE khondi_migrate LOGIN'
  WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'khondi_migrate') \gexec
SELECT 'CREATE ROLE khondi_app LOGIN'
  WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'khondi_app') \gexec
GRANT CONNECT ON DATABASE :"DBNAME" TO khondi_migrate, khondi_app;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO khondi_migrate;
GRANT USAGE ON SCHEMA public TO khondi_app;
SQL
  set_password khondi_migrate "$MIGRATE_PASSWORD"
  set_password khondi_app "$APP_PASSWORD"
  # A GRANT without the right to grant only warns, so check the result.
  run "$PGADMIN_USER" "$PGADMIN_PASSWORD" <<'SQL'
DO $$ BEGIN
  IF NOT has_schema_privilege('khondi_migrate', 'public', 'CREATE')
     OR NOT has_schema_privilege('khondi_app', 'public', 'USAGE')
     OR has_schema_privilege('khondi_app', 'public', 'CREATE') THEN
    RAISE EXCEPTION 'schema privileges are wrong';
  END IF;
END $$;
SQL
  run khondi_migrate "$MIGRATE_PASSWORD" <<'SQL'
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO khondi_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO khondi_app;
SQL
  echo 'database roles are ready'
  ;;
verify)
  : "${MIGRATE_PASSWORD:?}"
  run khondi_migrate "$MIGRATE_PASSWORD" <<'SQL'
REVOKE ALL ON TABLE public.alembic_version FROM khondi_app;
DO $$ BEGIN
  IF has_schema_privilege('khondi_app', 'public', 'CREATE')
     OR has_table_privilege('khondi_app', 'public.alembic_version',
                            'SELECT, INSERT, UPDATE, DELETE, TRUNCATE') THEN
    RAISE EXCEPTION 'khondi_app can create objects or reach alembic_version';
  END IF;
END $$;
SQL
  echo 'application privileges are correct'
  ;;
*)
  echo 'usage: database-setup.sh roles|verify' >&2
  exit 2
  ;;
esac
