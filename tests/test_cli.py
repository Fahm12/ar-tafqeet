import unittest
from io import StringIO
from unittest import mock

from ar_tafqeet.cli import main


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        with mock.patch("sys.stdout", new_callable=StringIO) as out:
            code = main(argv)
        return code, out.getvalue().strip()

    def test_plain_number(self):
        code, out = self.run_cli(["125"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "مئة وخمسة وعشرون")

    def test_currency_wrapped(self):
        code, out = self.run_cli(["1500", "--currency", "EGP"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("فقط "))
        self.assertTrue(out.endswith(" لا غير"))

    def test_bad_input_exits_two(self):
        with mock.patch("sys.stderr", new_callable=StringIO):
            code, _ = self.run_cli(["not-a-number"])
        self.assertEqual(code, 2)

    def test_json_output(self):
        code, out = self.run_cli(["7", "--json"])
        self.assertEqual(code, 0)
        self.assertIn('"words": "سبعة"', out)


if __name__ == "__main__":
    unittest.main()
