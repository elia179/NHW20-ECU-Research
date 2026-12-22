import unittest
from event_windows import event, capture, ordered_delta, motor_history, MASK


class Windows(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(event((MASK-9)<<10, 40, 20, 100), (60, 50))
        self.assertEqual(event((MASK-9)<<10, 60, 400, 100, 5<<10), (75, 65))

    def test_order(self):
        self.assertEqual(event(1023, 5, 0, 20), (50, 50))
        self.assertEqual(event(100<<10, 1, 0, 250, 90<<10), (250, 350))

    def test_sign(self):
        self.assertEqual(ordered_delta(0, 1, True), -1)
        self.assertEqual(ordered_delta(0, 4096, False), 1)
        self.assertEqual(ordered_delta(0, 0xfffff000, True), 1)

    def test_window(self):
        for v in (349, 350, 5250, 5251, 65536+350):
            self.assertEqual(capture(17, 0, v<<12, False),
                             {349: 17, 5251: 17}.get(v, v & 65535))
            self.assertEqual(capture(17, 0, v<<12, True), 17)

    def test_history(self):
        self.assertEqual(motor_history(0, -20000, True), -128)
        self.assertEqual(motor_history(0, 20000, False), 2184)
        self.assertEqual(motor_history(-10000, 0, False), -9200)
        self.assertEqual(motor_history(-10000, 0, False, True), -5734)
        self.assertEqual(motor_history(-10000, 0, False, False, True), -5734)
        self.assertEqual(motor_history(10000, 0, False), 5734)
        self.assertEqual(motor_history(-1, -10000, False), -2185)
