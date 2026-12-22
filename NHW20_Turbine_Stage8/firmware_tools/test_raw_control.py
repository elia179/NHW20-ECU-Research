import unittest

from raw_control import smooth, sensor_outputs, wheel_power


class RawControlTest(unittest.TestCase):
    def test_difference_width(self):
        self.assertEqual(smooth(-20000, 20000, 512, hybrid=False), -10000)
        self.assertEqual(smooth(-20000, 20000, 512, hybrid=True), -26384)
        for hybrid in (True, False):
            self.assertEqual(smooth(50, 49, 32767, hybrid=hybrid), 49)
            self.assertEqual(smooth(100, 300, 0, hybrid=hybrid), 300)

    def test_sensor_pair(self):
        self.assertEqual(sensor_outputs(-4097), (-65, 65532))
        self.assertEqual(sensor_outputs(-4096), (-64, 0))
        self.assertEqual(sensor_outputs(12287), (191, 65532))
        self.assertEqual(sensor_outputs(12288), (192, 65535))
        self.assertRaises(ValueError, sensor_outputs, 32768)

    def test_power_sign_and_gates(self):
        for mode in (6, 8):
            self.assertEqual(wheel_power(mode, 200, 3057, 100, -90, 5, False, 120), 105)
            self.assertEqual(wheel_power(mode, -10, 3056, 100, -90, 0, False, 120), -9)
            self.assertEqual(wheel_power(mode, -10, 3056, 100, -90, 0, True, 120), 0)
        self.assertEqual(wheel_power(2, -200, -3057, 100, -90, 5, False, 120), 95)
        self.assertEqual(wheel_power(4, 200, 3057, 100, -90, 5, False, 120), 0)
        self.assertEqual(wheel_power(6, 16000, 30000, 16000, 0, -2, False, 32767), 32765)
        self.assertEqual(wheel_power(6, 200, 3057, 200, 0, 0, False, 120), 120)

    def test_tagged_samples(self):
        from raw_control import unpack_samples
        previous = [0] * 32
        words = [(100 + i) * 64 + 63 - i for i in range(32)]
        samples, errors = unpack_samples(words, previous)
        self.assertEqual(errors, ())
        self.assertEqual(samples[4:6], [127 * 64, 126 * 64])
        for i in range(32):
            corrupt = words.copy()
            corrupt[i] ^= 1
            result, errors = unpack_samples(corrupt, previous)
            self.assertEqual(errors, (31 - i,))
            expected = samples.copy()
            expected[31 - i] = 0
            self.assertEqual(result, expected)
