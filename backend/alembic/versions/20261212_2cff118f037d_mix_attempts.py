"""mix attempts: a new attempt kind and the level a mix draws from

Revision ID: 2cff118f037d
Revises: a6d91d622860
Create Date: 2026-12-12 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "2cff118f037d"
down_revision: str | Sequence[str] | None = "a6d91d622860"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LEVELS = "'A1', 'A2', 'B1', 'B2', 'C1'"


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(op.f("ck_attempts_attempt_kind"), "attempts", type_="check")
    op.create_check_constraint(
        op.f("ck_attempts_attempt_kind"),
        "attempts",
        "kind IN ('normal', 'placement', 'review', 'mix')",
    )
    op.add_column("attempts", sa.Column("level", sa.String(length=2), nullable=True))
    op.create_check_constraint(op.f("ck_attempts_level"), "attempts", f"level IN ({LEVELS})")
    op.create_check_constraint(
        op.f("ck_attempts_only_mix_has_level"), "attempts", "kind = 'mix' OR level IS NULL"
    )


def downgrade() -> None:
    """Downgrade schema. Mix attempts (and their answers) are removed."""
    op.execute("DELETE FROM attempts WHERE kind = 'mix'")
    op.drop_constraint(op.f("ck_attempts_only_mix_has_level"), "attempts", type_="check")
    op.drop_constraint(op.f("ck_attempts_level"), "attempts", type_="check")
    op.drop_column("attempts", "level")
    op.drop_constraint(op.f("ck_attempts_attempt_kind"), "attempts", type_="check")
    op.create_check_constraint(
        op.f("ck_attempts_attempt_kind"),
        "attempts",
        "kind IN ('normal', 'placement', 'review')",
    )
