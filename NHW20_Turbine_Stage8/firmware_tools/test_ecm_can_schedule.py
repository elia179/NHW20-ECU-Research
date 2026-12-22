import unittest
from ecm_can_schedule import SHARED_TX, periodic_due


class ScheduleTest(unittest.TestCase):
    def test_expiries(self):
        counts = dict.fromkeys(SHARED_TX, 0)
        for tick in range(1, 257):
            for identifier in periodic_due(SHARED_TX, tick):
                counts[identifier] += 1
        self.assertEqual(counts, {0x039: 32, 0x3C8: 4, 0x3CF: 2})
        self.assertEqual(periodic_due(SHARED_TX, 64), (0x039, 0x3C8))
        self.assertEqual(periodic_due(SHARED_TX, 128), (0x039, 0x3C8, 0x3CF))
        self.assertEqual(periodic_due(SHARED_TX, 1), ())
        self.assertRaises(ValueError, periodic_due, SHARED_TX, 0)
        self.assertRaises(ValueError, periodic_due, {1: 0}, 1)


if __name__ == '__main__':
    unittest.main()
