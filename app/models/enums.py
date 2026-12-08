from enum import Enum


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class PaymentMethod(str, Enum):
    debit_card = "Debit card"
    credit_card = "Credit card"
    apple_pay = "Apple Pay"
    bank_transfer = "Bank transfer"
    direct_debit = "Direct debit"
    cash = "Cash"


class BudgetPeriod(str, Enum):
    monthly = "monthly"
    weekly = "weekly"


class GoalCategory(str, Enum):
    safety = "safety"
    tech = "tech"
    travel = "travel"
    education = "education"
    vehicle = "vehicle"
    home = "home"
    other = "other"


class Currency(str, Enum):
    gbp = "GBP"
    eur = "EUR"
    usd = "USD"


class Theme(str, Enum):
    dark = "dark"
    light = "light"


class NotificationKind(str, Enum):
    budget = "budget"
    savings = "savings"
    payment = "payment"
    income = "income"


class DateFormat(str, Enum):
    text = "dd MMM yyyy"
    iso = "dd/MM/yyyy"
    us = "MM/dd/yyyy"


class CategoryId(str, Enum):
    food = "food"
    transport = "transport"
    shopping = "shopping"
    entertainment = "entertainment"
    education = "education"
    housing = "housing"
    subscriptions = "subscriptions"
    other = "other"
    salary = "salary"
    freelance = "freelance"
    investments = "investments"
    gifts = "gifts"