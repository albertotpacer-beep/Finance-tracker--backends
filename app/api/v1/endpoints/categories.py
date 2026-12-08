"""Read-only endpoints for the shared transaction-category catalogue."""

# TODO: Seed the built-in categories through a migration/data migration. If
# categories become editable, add admin-only writes and protect referenced rows.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import Category
from app.models.enums import CategoryId
from app.schemas.category import CategoryRead

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "",
    response_model=list[CategoryRead],
    summary="List transaction categories",
    description="Return category records available for transactions, budgets, and reports.",
)
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    """Return all categories in stable identifier order."""
    return list(db.scalars(select(Category).order_by(Category.id)).all())


@router.get(
    "/{category_id}",
    response_model=CategoryRead,
    summary="Get a transaction category",
    responses={404: {"description": "Category not found"}},
)
def get_category(
    category_id: CategoryId,
    db: Session = Depends(get_db),
) -> Category:
    """Return a category by its stable identifier."""
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category
