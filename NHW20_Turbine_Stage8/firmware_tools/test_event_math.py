import unittest
from verify_event_math import execute


class SliceTests(unittest.TestCase):
    def test_signed_branch_after_wrap(self):
        code = {0: (2, "sub r1, r2"), 2: (2, "bp 0x6"), 4: (2, "mov 7, r3")}
        self.assertEqual(execute(code, 0, 6, dict(r1=1, r2=0))["r3"], 7)
        self.assertNotIn("r3", execute(code, 0, 6, dict(r1=1, r2=1)))

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            execute({0: (2, "br 0x0")}, 0, 2, {})
        with self.assertRaises(ValueError):
            execute({0: (2, "unknown r1")}, 0, 2, dict(r1=1))
