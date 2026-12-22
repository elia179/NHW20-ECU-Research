import unittest
from ecm_speed_reference import elapsed_ticks, reciprocal_speed, speed_state, feedback_byte, TIMER_MASK


class SpeedTest(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(elapsed_ticks(TIMER_MASK - 2, 4), 7)
        self.assertEqual(elapsed_ticks(22, 22), 0)
        self.assertRaises(ValueError, elapsed_ticks, -1, 0)

    def test_reciprocal(self):
        self.assertEqual(reciprocal_speed([1000] * 6), 6400)
        self.assertEqual(reciprocal_speed([2000] * 6), 3200)
        self.assertEqual(reciprocal_speed([0] * 6), 65535)
        self.assertEqual(reciprocal_speed([TIMER_MASK] * 6), 146)
        self.assertRaises(ValueError, reciprocal_speed, [1] * 5)

    def test_all_selector_states(self):
        for previous in range(3):
            for phase in range(-128, 128):
                state, output = speed_state(previous, phase, False, 4000)
                expected = 2 if phase >= 0 or previous == 2 else 1
                self.assertEqual((state, output), (expected, 4000 if expected == 2 else 146))
                self.assertEqual(speed_state(previous, phase, True, 4000), (0, 0))

    def test_feedback_domain(self):
        values = [feedback_byte(raw) for raw in range(32768)]
        self.assertEqual(values[0], 0)
        self.assertEqual(values[4096], 100)
        self.assertEqual(values[10444], 254)
        self.assertEqual(values[-1], 254)
        self.assertTrue(all(a <= b for a, b in zip(values, values[1:])))


if __name__ == '__main__':
    unittest.main()
