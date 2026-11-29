"""Add per-account estimate limits and monthly spend reservations."""

from alembic import op

revision = "0002_estimate_limits"
down_revision = "0001_baseline"
branch_labels = depends_on = None


def upgrade() -> None:
    op.execute("""CREATE TABLE estimate_usage (
        subject text NOT NULL, day date NOT NULL, count integer NOT NULL, PRIMARY KEY (subject, day)
    )""")
    op.execute("""CREATE TABLE estimate_inflight (
        subject text PRIMARY KEY, started_at timestamptz NOT NULL
    )""")
    op.execute("""CREATE TABLE estimate_spend (
        month date PRIMARY KEY,
        spent_microdollars bigint NOT NULL DEFAULT 0,
        reserved_microdollars bigint NOT NULL DEFAULT 0
    )""")
    op.execute("""CREATE TABLE estimate_reservation (
        id uuid PRIMARY KEY, month date NOT NULL,
        amount_microdollars bigint NOT NULL, created_at timestamptz NOT NULL
    )""")
    # Local Compose already grants these privileges by default. CI has no app role.
    op.execute("""DO $$ BEGIN
        IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'khondi_app') THEN
            GRANT SELECT, INSERT, UPDATE, DELETE ON estimate_usage, estimate_inflight,
                estimate_spend, estimate_reservation TO khondi_app;
        END IF;
    END $$""")


def downgrade() -> None:
    op.execute("DROP TABLE estimate_reservation, estimate_spend, estimate_inflight, estimate_usage")
