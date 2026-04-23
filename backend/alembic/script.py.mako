"""Alembic script template."""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

<% if needs_upgrade: %>
<%block name="upgrade">
def upgrade() -> None:
    ${context.get('upgrades', 'pass')}
</%block>
<% else: %>
def upgrade() -> None:
    pass
<% endif %>

<% if needs_downgrade: %>
<%block name="downgrade">
def downgrade() -> None:
    ${context.get('downgrades', 'pass')}
</%block>
<% else: %>
def downgrade() -> None:
    pass
<% endif %>
