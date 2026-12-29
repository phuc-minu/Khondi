"""Runs the Azure database role job (infra/azure/database-setup.sh) on a disposable
PostgreSQL 16, with a non-superuser administrator as on Azure. Needs Docker."""

import shutil
import subprocess
import time
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

SCRIPT = (Path(__file__).parents[2] / "infra/azure/database-setup.sh").read_text(encoding="utf-8")
# Synthetic values for a container that lives only for this test.
PASSWORDS = {
    "PGADMIN_PASSWORD": "synthetic-admin",
    "MIGRATE_PASSWORD": "synthetic-migrate 'quoted' $value",
    "APP_PASSWORD": "synthetic-app",
}


DOCKER = shutil.which("docker") or "docker"


def docker(*args: str, sql: str = "") -> subprocess.CompletedProcess[str]:
    command = [DOCKER, *args]
    return subprocess.run(  # noqa: S603 - docker with synthetic test values only
        command, input=sql, capture_output=True, text=True, timeout=180
    )


def psql(name: str, user: str, password: str, sql: str) -> subprocess.CompletedProcess[str]:
    env = ["-e", f"PGPASSWORD={password}"]
    target = ["-h", "db", "-U", user, "-d", "khondi", "-v", "ON_ERROR_STOP=1", "-tA"]
    return docker("exec", "-i", *env, name, "psql", *target, sql=sql)


def job(name: str, mode: str) -> subprocess.CompletedProcess[str]:
    env = {"PGHOST": "db", "PGDATABASE": "khondi", "PGADMIN_USER": "azureadmin", **PASSWORDS}
    flags = [part for key, value in env.items() for part in ("-e", f"{key}={value}")]
    return docker("exec", *flags, name, "/bin/sh", "-c", SCRIPT, "database-setup.sh", mode)


@pytest.fixture
def server() -> Iterator[str]:
    name = f"khondi-dbsetup-{uuid.uuid4().hex[:8]}"
    started = docker(
        "run", "-d", "--name", name, "--hostname", "db",
        "-e", "POSTGRES_PASSWORD=synthetic-root",
        "postgres:16-alpine", "-c", "log_statement=all",
    )  # fmt: skip
    assert started.returncode == 0, started.stderr
    try:
        for _ in range(60):
            if docker("exec", name, "pg_isready", "-h", "db").returncode == 0:
                break
            time.sleep(1)
        created = docker(
            "exec", "-i", name, "psql", "-U", "postgres", "-v", "ON_ERROR_STOP=1",
            sql="CREATE ROLE azureadmin LOGIN CREATEROLE PASSWORD 'synthetic-admin';\n"
            "CREATE DATABASE khondi OWNER azureadmin;\n",
        )  # fmt: skip
        assert created.returncode == 0, created.stderr
        yield name
    finally:
        docker("rm", "-f", "-v", name)


def test_roles_are_repeatable_and_least_privileged(server: str) -> None:
    outputs = []
    for _ in range(2):
        result = job(server, "roles")
        assert result.returncode == 0, result.stderr
        outputs.append(result.stdout + result.stderr)

    migrate = PASSWORDS["MIGRATE_PASSWORD"]
    app = PASSWORDS["APP_PASSWORD"]
    tables = "CREATE TABLE trips (id serial, note text);\nCREATE TABLE alembic_version (v text);\n"
    assert psql(server, "khondi_migrate", migrate, tables).returncode == 0

    verified = job(server, "verify")
    assert verified.returncode == 0, verified.stderr
    used = psql(
        server, "khondi_app", app,
        "INSERT INTO trips (note) VALUES ('a');\nUPDATE trips SET note = 'b';\n"
        "SELECT note FROM trips;\nDELETE FROM trips;\n",
    )  # fmt: skip
    assert used.returncode == 0, used.stderr
    for denied in (
        "CREATE TABLE extra (v text);",
        "CREATE TEMP TABLE scratch (v text);",
        "CREATE SCHEMA extra;",
        "SELECT * FROM alembic_version;",
    ):
        assert "permission denied" in psql(server, "khondi_app", app, denied).stderr

    logs = docker("logs", server)
    everything = "".join(outputs) + verified.stdout + verified.stderr + logs.stdout + logs.stderr
    for password in (migrate, app):
        assert password not in everything


def test_verify_fails_when_the_application_can_create_objects(server: str) -> None:
    assert job(server, "roles").returncode == 0
    migrate = PASSWORDS["MIGRATE_PASSWORD"]
    table = "CREATE TABLE alembic_version ();"
    assert psql(server, "khondi_migrate", migrate, table).returncode == 0
    grant = "GRANT CREATE ON SCHEMA public TO khondi_app;"
    assert psql(server, "azureadmin", PASSWORDS["PGADMIN_PASSWORD"], grant).returncode == 0

    result = job(server, "verify")

    assert result.returncode != 0
    assert "khondi_app can create objects" in result.stderr


def test_verify_fails_on_a_column_grant_to_everyone(server: str) -> None:
    assert job(server, "roles").returncode == 0
    migrate = PASSWORDS["MIGRATE_PASSWORD"]
    leak = "CREATE TABLE alembic_version (v text);\nGRANT SELECT (v) ON alembic_version TO PUBLIC;"
    assert psql(server, "khondi_migrate", migrate, leak).returncode == 0

    result = job(server, "verify")

    assert result.returncode != 0
    assert "khondi_app can create objects or reach alembic_version" in result.stderr


def test_script_survives_container_command_expansion() -> None:
    # Container Apps rewrites these two sequences in a job's command.
    assert "$$" not in SCRIPT
    assert "$(" not in SCRIPT
