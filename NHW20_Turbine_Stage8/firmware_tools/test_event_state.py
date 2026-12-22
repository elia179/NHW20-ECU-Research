import unittest
from event_state import poll, classify, observed_event, shadow


class State(unittest.TestCase):
    def test_rollover(self):
        self.assertEqual(poll(123, 0, 255, 400, False, 9, True, 9, False),
                         (0, 0, True, 0, 9, True))
        self.assertEqual(poll(122, 0, 255, 400, True, 9, False, 9, True),
                         (0, 400, False, 9, 0, True))

    def test_no_new_count(self):
        for age in (8, 9):
            self.assertEqual(poll(127, 5, 5, 400, True, age, True, 8, False),
                             (5, 400, age == 8, age, 8, False))

    def test_zones(self):
        for sample in range(1024):
            expected = 1 if sample < 369 else 2 if sample >= 737 else 3
            self.assertEqual(classify(sample*64+63, 123, 123, 25)[0], expected)
            self.assertEqual(classify(sample*64, 122, 122, 24)[0], 0)

    def test_status(self):
        for status in range(256):
            for channel in range(4):
                result = observed_event(channel, status, [x<<10 for x in range(4)],
                                        0, 100, 9, 500)
                value = 100 + (channel if (status >> channel) & 1 else 9)
                self.assertEqual(result, (value, value))

    def test_shadow(self):
        for old in range(256):
            for bit in range(8):
                self.assertEqual(shadow(old, bit, 1), old | (1 << bit))
                self.assertEqual(shadow(old, bit, 0), old & ~(1 << bit))


class Fuel(unittest.TestCase):
    def test_mapping_and_accounting(self):
        from itertools import permutations
        from event_state import fuel_event
        for order in permutations(range(4)):
            for index in range(4):
                args = (51, 20, 10, 55, 1 << order[index], [5 << 10]*4, 0)
                self.assertEqual(fuel_event(index, order, 1, *args), ((85, 85), 51))
                self.assertEqual(fuel_event(index, order, 200, *args), ((110, 110), 51))
                self.assertEqual(fuel_event(index, order, 0, *args), (None, 0))
