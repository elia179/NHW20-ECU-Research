import unittest
from native_can_fields import decode
from native_can_checksum import CHECKSUM_LENGTHS


def checked(identifier, prefix):
    return prefix + bytes([(identifier >> 8) + (identifier & 255) + len(prefix) + 1 + sum(prefix) & 255])


class FieldTest(unittest.TestCase):
    def test_signed_windows(self):
        for raw in range(1024):
            prefix = bytes([0, 0xA0, 99, 0xFC | (raw >> 8), raw & 255])
            self.assertEqual(decode(0x348, checked(0x348, prefix)),
                             {'state_raw': 5, 'speed_raw': 99,
                              'torque_raw': raw if raw < 512 else raw - 1024})
        for raw in range(512):
            prefix = bytes([128, 0x1e | (raw >> 8), raw & 255])
            result = decode(0x039, checked(0x039, prefix))
            self.assertEqual(result['signed9'], raw if raw < 256 else raw - 512)
            self.assertEqual(result['flags_1_to_4'], 15)

    def test_checksums_and_length(self):
        for identifier, length in CHECKSUM_LENGTHS.items():
            payload = checked(identifier, bytes(length - 1))
            self.assertIsInstance(decode(identifier, payload), dict)
            self.assertRaises(ValueError, decode, identifier, payload[:-1])
            self.assertRaises(ValueError, decode, identifier, payload[:-1] + bytes([payload[-1] ^ 1]))
        self.assertRaises(ValueError, decode, 0x529, bytes(5))
        self.assertEqual(decode(0x529, bytes([0, 0, 0, 0x80, 0, 0]))['byte3_upper2'], 2)

    def test_additional_fields(self):
        self.assertEqual(decode(0x3CA, checked(0x3CA, bytes([16, 10, 3, 0])))['byte1_transformed'], -44)
        self.assertEqual(decode(0x120, checked(0x120, bytes([0, 0, 0, 0, 0, 0xab, 0])))['byte5_low4'], 11)
        self.assertEqual(decode(0x3CF, checked(0x3CF, bytes([0, 128, 255, 0])))['byte2_signed'], -1)


if __name__ == '__main__':
    unittest.main()
