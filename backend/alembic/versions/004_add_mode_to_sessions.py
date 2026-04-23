"""Add mode column to sessions table."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    
    # Check if mode column exists before adding
    result = conn.execute(sa.text("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_name = 'sessions' AND column_name = 'mode'
    """))
    if not result.fetchone():
        conn.execute(sa.text("""
            ALTER TABLE sessions ADD COLUMN mode VARCHAR(20) DEFAULT 'ai_auto'
        """))


def downgrade() -> None:
    conn = op.get_bind()
    result = conn.execute(sa.text("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_name = 'sessions' AND column_name = 'mode'
    """))
    if result.fetchone():
        conn.execute(sa.text("ALTER TABLE sessions DROP COLUMN mode"))
