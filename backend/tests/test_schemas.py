from unittest import TestCase
from pydantic import ValidationError
from app.schemas import TransactionInput


class SchemaTests(TestCase):
    def test_amount_is_integer_minor_units(self):
        payload = dict(direction='expense', amount_minor=1250, category='Food', occurred_on='2026-01-01')
        self.assertEqual(TransactionInput(**payload).amount_minor, 1250)
        for bad in (0, -1, 1.25, True, '500'):
            with self.assertRaises(ValidationError):
                TransactionInput(**(payload | {'amount_minor': bad}))

    def test_bad_category_and_date(self):
        base = dict(direction='income', amount_minor=1, category='Salary', occurred_on='2026-01-01')
        for changes in ({'category':'invalid'}, {'occurred_on':'2026-02-31'}, {'direction':'transfer'}):
            with self.assertRaises(ValidationError):
                TransactionInput(**(base | changes))
