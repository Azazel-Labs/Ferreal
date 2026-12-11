import unittest

from version import next_version


class Versions(unittest.TestCase):
    def test_bump(self):
        self.assertEqual(next_version("1.2.3", "patch"), "1.2.4")
        self.assertEqual(next_version("1.2.3", "minor"), "1.3.0")
        self.assertEqual(next_version("1.2.3", "major"), "2.0.0")
        self.assertEqual(next_version("1.2.3", "1.4.7"), "1.4.7")

    def test_reject_invalid_or_reused_versions(self):
        for change in ["1.2.3", "1.0.0", "1.2", "1.2.04", "v2.0.0", "2.0.0-rc.1", "2.0.0\n"]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                next_version("1.2.3", change)


if __name__ == "__main__":
    unittest.main()
