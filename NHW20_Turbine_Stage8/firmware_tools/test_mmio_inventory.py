import unittest
from mmio_inventory import inventory


class InventoryTest(unittest.TestCase):
    def test_direct_and_indirect(self):
        instructions = {"2": (4, "ld.bu\t-3072[r0], r7"),
                        "6": (4, "st.h\tr10, -3072[r0]"),
                        "10": (4, "set1\t2, -3072[r0]"),
                        "14": (4, "ld.w\t-3072[r5], r10"),
                        "18": (4, "ld.w\t32[r0], r10"),
                        "22": (4, "movea\t-3072, r0, r10")}
        output = inventory({'nodes': instructions, 'owners': {key: 2 for key in instructions}})
        self.assertEqual(list(output), ['FFFFF400'])
        self.assertEqual([(x['pc'], x['access'], x['width']) for x in output['FFFFF400']],
                         [(2, 'read', 1), (6, 'write', 2), (10, 'modify', 1)])


if __name__ == '__main__':
    unittest.main()
