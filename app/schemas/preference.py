"""Request and response schemas for account preferences."""

# BaseModel defines validated schemas, and ConfigDict enables ORM serialization.
from pydantic import BaseModel, ConfigDict

# These enums restrict preference values to supported options.
from app.models.enums import Currency, DateFormat, Theme


class PreferencesCreate(BaseModel):
    # Account these preferences belong to.
    user_id: int
    # Currency used to display monetary values.
    currency: Currency
    # Date format used in the interface.
    date_format: DateFormat
    # Interface color theme.
    theme: Theme
    # Whether email notifications are enabled.
    email_notifications: bool = True
    # Whether push notifications are enabled.
    push_notifications: bool = True
    # Whether budget alerts are enabled.
    budget_alerts: bool = True
    # Whether savings updates are enabled.
    savings_updates: bool = True
    # Whether payment reminders are enabled.
    payment_reminders: bool = True


class PreferencesUpdate(BaseModel):
    # Optional values; provide only the preferences to change.
    currency: Currency | None = None
    date_format: DateFormat | None = None
    theme: Theme | None = None
    email_notifications: bool | None = None
    push_notifications: bool | None = None
    budget_alerts: bool | None = None
    savings_updates: bool | None = None
    payment_reminders: bool | None = None


class PreferencesRead(PreferencesCreate):
    # Database identifier for the preferences record.
    id: int

    model_config = ConfigDict(from_attributes=True)
