from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, field_validator

CATEGORIES = ('Salary', 'Freelance', 'Housing', 'Food', 'Transport',
              'Health', 'Education', 'Shopping', 'Utilities', 'Entertainment', 'Other')
EXPENSE_CATEGORIES = tuple(c for c in CATEGORIES if c not in ('Salary', 'Freelance'))


class TransactionInput(BaseModel):
    direction: Literal['income', 'expense']
    amount_minor: int = Field(strict=True, ge=1, le=100_000_000_000)
    category: str
    occurred_on: date
    note: str = Field(default='', max_length=180)

    @field_validator('category')
    @classmethod
    def known_category(cls, value):
        if value not in CATEGORIES:
            raise ValueError('Unknown category')
        return value

    @field_validator('note')
    @classmethod
    def strip_note(cls, value):
        return value.strip()


class TransactionOutput(TransactionInput):
    id: int
