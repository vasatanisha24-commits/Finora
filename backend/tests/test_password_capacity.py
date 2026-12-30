from concurrent.futures import ThreadPoolExecutor
import threading
import time
from unittest import TestCase
from unittest.mock import patch
from app.passwords import _derive


class PasswordCapacityTests(TestCase):
    def test_parallel_hashes_are_bounded(self):
        active=maximum=0
        lock=threading.Lock()
        def fake(*args,**kwargs):
            nonlocal active,maximum
            with lock:active+=1;maximum=max(maximum,active)
            time.sleep(.04)
            with lock:active-=1
            return b'x'*32
        with patch('app.passwords.hashlib.scrypt',side_effect=fake),ThreadPoolExecutor(max_workers=8) as pool:
            results=list(pool.map(lambda _: _derive('demo-password',b'x'*16),range(8)))
        self.assertEqual(len(results),8)
        self.assertLessEqual(maximum,2)
