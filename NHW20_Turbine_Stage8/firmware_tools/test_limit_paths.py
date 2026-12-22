import unittest
import limit_paths as m


class Paths(unittest.TestCase):
    def test_decimation(self):
        state = (0, 40)
        for i in range(9):
            state = m.refresh(*state, 0)
            self.assertEqual(state, (i+1, 40))
        self.assertEqual(m.refresh(*state, 100), (0, 42))
        self.assertEqual(m.refresh(*state, 7), (0, 7))

    def test_retention(self):
        state = (0, 0)
        for i in range(130):
            state, outputs = m.battery(state, (4000, -4000), 128, 300)
        self.assertEqual(state, (2100, -2500))
        self.assertEqual(outputs, (300, -1250))
        self.assertEqual(m.battery(state, (-1, 2), 300, 3000)[1], (2080, -2480))

    def test_level(self):
        self.assertEqual(m.level(6400, 100, 120, True), (6408, 100))
        self.assertEqual(m.level(6400, 100, 120, False), (7680, 113))
        self.assertEqual(m.level(6400, 100, 90, True), (6392, 99))

    def test_hysteresis(self):
        self.assertTrue(m.latch(False, 235, -120))
        self.assertTrue(m.latch(False, 100, 0))
        self.assertTrue(m.latch(True, 231, -100))
        self.assertTrue(m.latch(True, 230, -99))
        self.assertFalse(m.latch(True, 230, -100))

    def test_motor(self):
        args = (80, -60), (90, -70), (40, -30)
        self.assertEqual(m.motor(-200, *args, (20, -20)), (-30, (40, -30), 0))
        self.assertEqual(m.motor(200, *args, (80, -60)), (80, (80, -60), 12))

    def test_accounting(self):
        self.assertEqual(m.fuel(103, True, 256, 1, 3), (51, 25))
        self.assertEqual(m.fuel(103, True, 256, 256, 3), (51, 37))
        self.assertEqual(m.fuel(-1, False, 512, 0, -2), (0, -8))
