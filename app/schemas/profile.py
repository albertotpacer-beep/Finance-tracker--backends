# Date type used for the account's membership date.
from datetime import date

# BaseModel defines validated schemas; ConfigDict enables ORM serialization.
from pydantic import BaseModel, ConfigDict


# ProfileCreate:
# - username: unique account name.
# - full_name: display name.
# - email: account email address.
# - initials: short display initials.
# - password: account password.
# - plan: subscription plan; defaults to "Free".
# - member_since: date the account was created.

class ProfileCreate(BaseModel):
    username: str
    full_name: str
    email: str
    initials: str
    password: str
    plan: str = "Free"
    member_since: date


# ProfileUpdate:
# - Optional username, full_name, email, initials, plan, and member_since values.
class ProfileUpdate(BaseModel):
    username: str | None = None
    full_name: str | None = None
    email: str | None = None
    initials: str | None = None
    plan: str | None = None
    member_since: date | None = None


# ProfileRead:
# - ProfileCreate fields without password, plus an integer id.
class ProfileRead(BaseModel):
    id: int
    username: str
    full_name: str
    email: str
    initials: str
    plan: str
    member_since: date

    model_config = ConfigDict(from_attributes=True)