"""mix question kind: a mix can hold one question type only

Revision ID: bf05bd10abf1
Revises: 2cff118f037d
Create Date: 2026-12-12 18:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bf05bd10abf1"
down_revision: str | Sequence[str] | None = "2cff118f037d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

KINDS = "'scene', 'daily', 'grammar', 'vocab', 'idiom', 'error_hunt'"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("attempts", sa.Column("question_kind", sa.String(length=10), nullable=True))
    op.create_check_constraint(
        op.f("ck_attempts_question_kind"), "attempts", f"question_kind IN ({KINDS})"
    )
    op.create_check_constraint(
        op.f("ck_attempts_only_mix_has_question_kind"),
        "attempts",
        "kind = 'mix' OR question_kind IS NULL",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(op.f("ck_attempts_only_mix_has_question_kind"), "attempts", type_="check")
    op.drop_constraint(op.f("ck_attempts_question_kind"), "attempts", type_="check")
    op.drop_column("attempts", "question_kind")
