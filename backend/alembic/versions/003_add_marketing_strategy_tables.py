"""Add marketing strategy tables and related indexes."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB


revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'marketing_strategy_type_enum') THEN
                CREATE TYPE marketing_strategy_type_enum AS ENUM ('discount', 'new_product', 'cross_sell', 'repurchase');
            END IF;
        END $$;
    """))

    conn.execute(sa.text("""
        CREATE TABLE IF NOT EXISTS marketing_strategies (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            name VARCHAR(255) NOT NULL,
            strategy_type marketing_strategy_type_enum NOT NULL,
            trigger_rules JSONB DEFAULT '{}',
            message_template TEXT NOT NULL,
            budget JSONB DEFAULT '{}',
            status VARCHAR(20) NOT NULL DEFAULT 'draft',
            conversion_count INTEGER NOT NULL DEFAULT 0,
            roi JSONB DEFAULT '{}',
            is_active BOOLEAN NOT NULL DEFAULT true,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            created_by UUID,
            updated_by UUID,
            is_deleted BOOLEAN NOT NULL DEFAULT false,
            deleted_at TIMESTAMPTZ,
            tenant_id UUID NOT NULL
        )
    """))

    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS ix_marketing_strategies_is_active ON marketing_strategies(is_active)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS ix_marketing_strategies_tenant_id ON marketing_strategies(tenant_id)"))
    conn.execute(sa.text("CREATE INDEX IF NOT EXISTS ix_marketing_strategies_strategy_type ON marketing_strategies(strategy_type)"))

    conn.execute(sa.text("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trigger_marketing_strategies_updated_at') THEN
                CREATE TRIGGER trigger_marketing_strategies_updated_at
                    BEFORE UPDATE ON marketing_strategies
                    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            END IF;
        END $$;
    """))


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("DROP TRIGGER IF EXISTS trigger_marketing_strategies_updated_at ON marketing_strategies"))
    conn.execute(sa.text("DROP TABLE IF EXISTS marketing_strategies CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS marketing_strategy_type_enum CASCADE"))
