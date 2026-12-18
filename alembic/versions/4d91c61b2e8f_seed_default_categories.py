"""seed default transaction categories

Revision ID: 4d91c61b2e8f
Revises: 905622a2dc8a
Create Date: 2026-12-15 19:52:13.544000
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4d91c61b2e8f"
down_revision: Union[str, None] = "905622a2dc8a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    categories = sa.table(
        "categories",
        sa.column("id", sa.String()),
        sa.column("label", sa.String()),
        sa.column("short", sa.String()),
        sa.column("type", sa.String()),
    )
    op.bulk_insert(
        categories,
        [
            {"id": "food", "label": "Food", "short": "Food", "type": "expense"},
            {"id": "transport", "label": "Transport", "short": "Transport", "type": "expense"},
            {"id": "shopping", "label": "Shopping", "short": "Shopping", "type": "expense"},
            {"id": "entertainment", "label": "Entertainment", "short": "Entertainment", "type": "expense"},
            {"id": "education", "label": "Education", "short": "Education", "type": "expense"},
            {"id": "housing", "label": "Housing", "short": "Housing", "type": "expense"},
            {"id": "subscriptions", "label": "Subscriptions", "short": "Subscriptions", "type": "expense"},
            {"id": "other", "label": "Other", "short": "Other", "type": "expense"},
            {"id": "salary", "label": "Salary", "short": "Salary", "type": "income"},
            {"id": "freelance", "label": "Freelance", "short": "Freelance", "type": "income"},
            {"id": "investments", "label": "Investments", "short": "Investments", "type": "income"},
            {"id": "gifts", "label": "Gifts", "short": "Gifts", "type": "expense"},
        ],
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM categories "
            "WHERE id IN ('food', 'transport', 'shopping', 'entertainment', "
            "'education', 'housing', 'subscriptions', 'other', 'salary', "
            "'freelance', 'investments', 'gifts') "
            "AND NOT EXISTS ("
            "SELECT 1 FROM transactions WHERE transactions.category_id = categories.id"
            ") AND NOT EXISTS ("
            "SELECT 1 FROM budgets WHERE budgets.category_id = categories.id"
            ")"
        )
    )
