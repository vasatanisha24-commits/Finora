from unittest import TestCase
from pydantic import ValidationError
from app.account_schemas import Registration


class AccountSchemaTests(TestCase):
    def test_registration_normalizes_username_and_name(self):
        account=Registration(username='  Tanisha_1 ',display_name=' Tanisha ',password='complex-pass-12')
        self.assertEqual(account.username,'tanisha_1')
        self.assertEqual(account.display_name,'Tanisha')

    def test_invalid_credentials(self):
        for username,password,name in [('a','complex-pass-12','A'),('a b','complex-pass-12','A'),('user','short','A'),('user','complex-pass-12','  ')]:
            with self.assertRaises(ValidationError):
                Registration(username=username,password=password,display_name=name)
