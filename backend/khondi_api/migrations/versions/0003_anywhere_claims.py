"""Add expiring report claims and two detail slots per account."""

from alembic import op

revision = "0003_anywhere_claims"
down_revision = "0002_estimate_limits"
branch_labels = depends_on = None


def upgrade() -> None:
    op.execute("""CREATE TABLE anywhere_claim (
        report_id uuid NOT NULL,
        option_index smallint NOT NULL CHECK (option_index BETWEEN 0 AND 4),
        lease uuid, lease_expires_at timestamptz,
        attempts smallint NOT NULL CHECK (attempts BETWEEN 1 AND 2),
        expires_at timestamptz NOT NULL, PRIMARY KEY (report_id, option_index)
    )""")
    op.execute("CREATE INDEX anywhere_claim_expiry ON anywhere_claim (expires_at)")
    op.execute("""ALTER TABLE estimate_inflight
        ADD COLUMN slot smallint NOT NULL DEFAULT 0 CHECK (slot BETWEEN 0 AND 2),
        DROP CONSTRAINT estimate_inflight_pkey, ADD PRIMARY KEY (subject, slot)
    """)
    op.execute("""DO $$ BEGIN
        IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'khondi_app') THEN
            GRANT SELECT, INSERT, UPDATE, DELETE ON anywhere_claim TO khondi_app;
        END IF;
    END $$""")


def downgrade() -> None:
    op.execute("DROP TABLE anywhere_claim")
    op.execute("DELETE FROM estimate_inflight WHERE slot <> 0")
    op.execute("""ALTER TABLE estimate_inflight DROP CONSTRAINT estimate_inflight_pkey,
        DROP COLUMN slot, ADD PRIMARY KEY (subject)
    """)
