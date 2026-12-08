"""Request and response schemas for transaction categories."""

# BaseModel defines validated request and response schemas.
from pydantic import BaseModel, ConfigDict

# These enums restrict category identifiers and types to supported values.
from app.models.enums import CategoryId, TransactionType


class CategoryCreate(BaseModel):
    # Stable category identifier used by transactions and budgets.
    id: CategoryId
    # Full category name displayed in forms and lists.
    label: str
    # Compact category name used in charts and summaries.
    short: str
    # Whether the category represents income or expense.
    type: TransactionType


class CategoryRead(CategoryCreate):
    # Read schema has the same fields as the category creation schema.
    model_config = ConfigDict(from_attributes=True)
