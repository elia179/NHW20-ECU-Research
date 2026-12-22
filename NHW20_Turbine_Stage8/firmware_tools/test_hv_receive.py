import unittest
from hv_receive import (battery_fields, battery_selection, current_accumulator,
                        axle_difference, axle_value, wheel_ceiling)


class ReceiveTest(unittest.TestCase):
    def test_battery(self):
        for value in range(256):
            data = bytes([value] * 7)
            signed = value if value < 128 else value - 256
            self.assertEqual(battery_fields(data), (20*value, 20*value, 20*signed, value*32//25))
            for hold in (False, True):
                for inhibit in (False, True):
                    self.assertEqual(battery_selection(data, 135, hold, inhibit),
                                     (500 if hold else 20*value,
                                      0 if hold or inhibit else -20*value,
                                      135 if hold else min(256, value*32//25)))
        self.assertRaises(ValueError, battery_fields, bytes(6))

    def test_integrator(self):
        for raw in range(-2048, 2048):
            for old in (-15379, 0, 15379):
                residual, count = current_accumulator(raw, old, 0)
                self.assertEqual(residual - count * 15380, old + int(raw/10))
                self.assertLess(abs(residual), 15380)
        self.assertEqual(current_accumulator(10, 15379, -199), (0, 0))
        self.assertEqual(current_accumulator(-10, -15379, 199), (0, 0))

    def test_pair_exclusions(self):
        for flags in range(256):
            frame = bytes([255, 251, 0, 2, flags, 0])
            expected = {0: -2, 2: 2, 32: -5, 34: None}[flags & 34]
            self.assertEqual(axle_value(frame), expected)
            self.assertEqual(axle_difference(frame, bytes(6)), abs(expected or 0))
        self.assertEqual(axle_difference(bytes.fromhex("800080000000"), bytes(6)), -32768)
        self.assertRaises(ValueError, axle_value, bytes(5))

    def test_ceiling(self):
        self.assertEqual(wheel_ceiling(800, 100, 255, 35, 0, 2), 160)
        self.assertEqual(wheel_ceiling(800, 100, 256, 35, 0, 2), 800)
        self.assertEqual(wheel_ceiling(800, 100, 255, 34, 5, 2), 800)
        self.assertEqual(wheel_ceiling(800, 100, 255, 34, 6, 2), 160)
        self.assertEqual(wheel_ceiling(-12000, 0, 0, 0, 0, -2), -10000)
        self.assertEqual(wheel_ceiling(-12000, 0, 0, 0, 0, -1), 10000)
