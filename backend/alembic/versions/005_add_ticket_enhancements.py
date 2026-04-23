"""Add ticket enhancement fields (reminder, merge, split, sla)."""

from alembic import op

revision: str = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS reminder_count INTEGER DEFAULT 0")
    op.execute("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS last_reminder_at TIMESTAMP WITH TIME ZONE")
    op.execute("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS merged_into VARCHAR(50)")
    op.execute("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS split_from VARCHAR(50)")
    op.execute("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS sla_breached BOOLEAN DEFAULT false")


def downgrade():
    op.execute("ALTER TABLE tickets DROP COLUMN IF EXISTS reminder_count")
    op.execute("ALTER TABLE tickets DROP COLUMN IF EXISTS last_reminder_at")
    op.execute("ALTER TABLE tickets DROP COLUMN IF EXISTS merged_into")
    op.execute("ALTER TABLE tickets DROP COLUMN IF EXISTS split_from")
    op.execute("ALTER TABLE tickets DROP COLUMN IF EXISTS sla_breached")
