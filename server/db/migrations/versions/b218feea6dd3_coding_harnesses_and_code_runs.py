"""coding harnesses, question examples and turns.code_run

Revision ID: b218feea6dd3
Revises: d8f0b2c4e6a9
Create Date: 2026-12-29

Run candidate code against the bank's examples, Phase 4: the data the run needs, in the database.

    question_examples   each bank coding problem's examples as data: input + the reference's expected result
    coding_harnesses    one per bank coding problem: the harness spec, compare mode and (validate mode) our
                        validate() code
    turns.code_run      what running a turn's code did (Phase 6 writes it; the grader reads it)

Filled by `db.seed` from data/coding_bank.json (authoring/export_bank.py), not here: a migration makes the shape,
the seed loads the bank.

RLS: ON, with NO policies, the same as reference_briefs. Nothing in the browser reads these through PostgREST; the
backend connects as `postgres` and bypasses RLS. The expected results are already in each statement's text, but the
validate code and the specs are grading internals, so they stay deny-all until a real reader needs them.
`turns` already has its owner policy, which covers the new column.

Apply (from server/):  .venv/Scripts/python.exe -m alembic upgrade head
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'b218feea6dd3'
down_revision: Union[str, Sequence[str], None] = 'd8f0b2c4e6a9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "question_examples",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("input", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("expected", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *_timestamps(),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("question_id", "position", name="uq_question_example_position"),
    )
    op.create_index(op.f("ix_question_examples_question_id"), "question_examples", ["question_id"], unique=False)

    op.create_table(
        "coding_harnesses",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("spec", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("compare_mode", sa.String(length=32), nullable=False),
        sa.Column("validate_code", sa.Text(), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "compare_mode IN ('exact', 'unordered', 'unordered_nested', 'validate')",
            name="ck_coding_harness_compare_mode",
        ),
        sa.CheckConstraint(
            "(compare_mode = 'validate') = (validate_code IS NOT NULL)",
            name="ck_coding_harness_validate_code",
        ),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_coding_harnesses_question_id"), "coding_harnesses", ["question_id"], unique=True)

    op.add_column("turns", sa.Column("code_run", postgresql.JSONB(astext_type=sa.Text()), nullable=True))

    # deny-all for anon / authenticated, like reference_briefs (see the docstring)
    for table in ("question_examples", "coding_harnesses"):
        op.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("turns", "code_run")
    op.drop_index(op.f("ix_coding_harnesses_question_id"), table_name="coding_harnesses")
    op.drop_table("coding_harnesses")
    op.drop_index(op.f("ix_question_examples_question_id"), table_name="question_examples")
    op.drop_table("question_examples")
