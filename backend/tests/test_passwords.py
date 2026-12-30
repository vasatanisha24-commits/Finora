from unittest import TestCase
from app.passwords import hash_password,verify_password


class PasswordTests(TestCase):
    def test_random_salts_and_verification(self):
        p='a long password example'
        a,b=hash_password(p),hash_password(p)
        self.assertNotEqual(a,b)
        self.assertTrue(verify_password(p,a))
        self.assertFalse(verify_password('incorrect',a))
        self.assertFalse(verify_password(p,'bad-record'))

    def test_short_password_rejected(self):
        with self.assertRaises(ValueError):
            hash_password('short')
