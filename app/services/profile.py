from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_profile(db: Session) -> list[User]:
    return db.scalars(select(User).order_by(User.id)).all()
