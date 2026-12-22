import unittest
from ecm_request_reference import stage_requests


class RequestTest(unittest.TestCase):
    def test_domain_and_scale(self):
        for power in range(1024):
            expected = 0 if power < 4 else min(16 * power, 3648)
            self.assertEqual(stage_requests(power, 255, -512, 0, False, False, 0),
                             (expected, 6400, -16384))
        for speed in range(256):
            self.assertEqual(stage_requests(0, speed, 0, 0, False, False, 0)[1], min(speed, 200) * 32)
        for torque in range(-512, 512):
            self.assertEqual(stage_requests(0, 0, torque, 0, False, False, 0)[2], torque * 32)

    def test_gates(self):
        for flags in range(256):
            self.assertEqual(stage_requests(100, 0, 0, flags, False, False, 0)[0],
                             0 if flags & 0x8c else 1600)
        self.assertEqual(stage_requests(10, 0, 0, 0, True, False, 45)[0], 0)
        self.assertEqual(stage_requests(10, 0, 0, 0, True, False, 46)[0], 160)
        self.assertEqual(stage_requests(10, 0, 0, 0, True, True, 45)[0], 160)
        self.assertEqual(stage_requests(12, 0, 0, 0, True, False, 45)[0], 192)
        self.assertRaises(ValueError, stage_requests, 1024, 0, 0, 0, False, False, 0)


if __name__ == '__main__':
    unittest.main()
