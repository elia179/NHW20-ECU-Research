import io
import unittest
from can_inventory import inventory

HEADER = "time_s,id,dlc,data_hex\n"


class InventoryTest(unittest.TestCase):
    def test_inventory(self):
        r = inventory(io.StringIO(HEADER +
            "0,038,2,0102\n0,6A0,0,\n0.02,038,2,0304\n0.05,038,2,0506\n"))
        self.assertEqual(r["observed_private_id_collisions"], ["6A0"])
        self.assertEqual(r["message_count"], 4)
        self.assertEqual(r["messages"]["038"]["count"], 3)
        self.assertAlmostEqual(r["messages"]["038"]["median_gap_s"], 0.025)
        self.assertAlmostEqual(r["messages"]["038"]["max_gap_s"], 0.03)
        self.assertIsNone(r["messages"]["6A0"]["max_gap_s"])

    def test_invalid(self):
        for rows in ("", "nan,100,0,\n", "0,800,0,\n",
                     "0,100,1,\n", "0,100,9,000000000000000000\n",
                     "1,100,0,\n0,100,0,\n"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                inventory(io.StringIO(HEADER + rows))


if __name__ == "__main__":
    unittest.main()
