import unittest
from native_can_checksum import validate, CHECKSUM_LENGTHS
from can_slot_compare import paired_slots, inspect


class ChecksumTest(unittest.TestCase):
    def test_fixed_vectors(self):
        self.assertTrue(validate(0x038, bytes.fromhex('0000000000003f')))
        self.assertTrue(validate(0x348, bytes.fromhex('010203040560')))
        self.assertTrue(validate(0x3c8, bytes.fromhex('ffffffffcc')))
        self.assertIsNone(validate(0x529, bytes(6)))
        self.assertFalse(validate(0x038, bytes(6)))
        self.assertFalse(validate(0x038, bytes(8)))
        self.assertFalse(validate(0x038, bytes(7)))

    def test_single_bit_errors(self):
        for identifier, length in CHECKSUM_LENGTHS.items():
            data = bytearray(range(length))
            data[-1] = (sum(identifier.to_bytes(4, 'little')) + length + sum(data[:-1])) % 256
            self.assertTrue(validate(identifier, data))
            for i in range(length):
                for bit in range(8):
                    changed = data.copy()
                    changed[i] ^= 1 << bit
                    self.assertFalse(validate(identifier, changed))


class PairingTest(unittest.TestCase):
    def test_direction(self):
        ecm = {'tx': [{'id': '039'}, {'id': '529'}], 'rx': [{'id': '038'}]}
        hv = {'rx': [{'id': '039'}], 'tx': [{'id': '038'}, {'id': '529'}]}
        self.assertEqual(paired_slots(ecm, hv), {'ecm_to_hv': ['039'], 'hv_to_ecm': ['038']})

    def test_wrong_image(self):
        with self.assertRaises(ValueError):
            inspect('89663-47051', bytes(507904))


if __name__ == '__main__':
    unittest.main()
