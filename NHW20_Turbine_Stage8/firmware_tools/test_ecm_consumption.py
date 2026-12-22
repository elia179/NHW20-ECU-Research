import unittest
from ecm_consumption import update


class ConsumptionTest(unittest.TestCase):
    def test_decimation(self):
        count = total = 0
        for i in range(20):
            self.assertEqual(update(count, total, 1, 1000), (count, total, None))
            count, total, result = update(count, total, 0, 127)
            self.assertEqual(result, 10 if i in (9, 19) else None)
        self.assertEqual((count, total), (0, 0))

    def test_limits(self):
        self.assertEqual(update(9, 65534, 0, 128), (0, 0, 65535))
        self.assertEqual(update(9, 0, 0, 63), (0, 0, 0))
        self.assertEqual(update(1, 1, 0, 0xffffffff), (2, 65535, None))
        self.assertRaises(ValueError, update, 10, 0, 0, 1)
