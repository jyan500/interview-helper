"""round_types uses_question_bank

Revision ID: d8f0b2c4e6a9
Revises: f7b9d1e3a5c8
Create Date: 2026-12-18

Whether a Job interview round PICKS its questions from the reviewed bank instead of having the LLM write them at
kickoff. On for coding: generated coding problems kept shipping false explanations, missing rules, the wrong
difficulty and repeats (the evals baseline and A/B test, 2026-12-16), so coding rounds now draw from the 62 checked
problems in data/coding_bank.json (tools/coding_bank.py picks them). Off for behavioral and system design, which
are still generated.

BACKFILLED HERE, not left to a re-seed: the column lands false everywhere, then coding is flipped on, so a deploy is
correct before `seed.py` runs.

Apply (from server/):  .venv/Scripts/python.exe -m alembic upgrade head
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd8f0b2c4e6a9'
down_revision: Union[str, Sequence[str], None] = 'f7b9d1e3a5c8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "round_types",
        sa.Column("uses_question_bank", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.execute("UPDATE round_types SET uses_question_bank = true WHERE slug = 'coding'")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("round_types", "uses_question_bank")
