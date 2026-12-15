import unittest
from decimal import Decimal

from ar_tafqeet import spell, spell_amount, spell_integer


class TestSpellInteger(unittest.TestCase):
    CASES = {
        0: "صفر",
        1: "واحد",
        2: "اثنان",
        3: "ثلاثة",
        9: "تسعة",
        10: "عشرة",
        11: "أحد عشر",
        12: "اثنا عشر",
        15: "خمسة عشر",
        20: "عشرون",
        21: "واحد وعشرون",
        40: "أربعون",
        99: "تسعة وتسعون",
        100: "مئة",
        101: "مئة وواحد",
        110: "مئة وعشرة",
        200: "مئتان",
        300: "ثلاثمئة",
        555: "خمسمئة وخمسة وخمسون",
        999: "تسعمئة وتسعة وتسعون",
        1000: "ألف",
        2000: "ألفان",
        3000: "ثلاثة آلاف",
        10000: "عشرة آلاف",
        11000: "أحد عشر ألفاً",
        20000: "عشرون ألفاً",
        100000: "مئة ألف",
        200000: "مئتا ألف",
        150000: "مئة وخمسون ألفاً",
        1000000: "مليون",
        2000000: "مليونان",
        3000000: "ثلاثة ملايين",
        11000000: "أحد عشر مليوناً",
        1000000000: "مليار",
        2000000000: "ملياران",
        1234567: "مليون ومئتان وأربعة وثلاثون ألفاً وخمسمئة وسبعة وستون",
    }

    def test_table(self):
        for number, expected in self.CASES.items():
            with self.subTest(number=number):
                self.assertEqual(spell_integer(number), expected)

    def test_negative(self):
        self.assertEqual(spell_integer(-5), "سالب خمسة")

    def test_rejects_non_integer(self):
        with self.assertRaises(TypeError):
            spell_integer("12")
        with self.assertRaises(TypeError):
            spell_integer(True)

    def test_rejects_above_one_trillion(self):
        with self.assertRaises(ValueError):
            spell_integer(10 ** 12)


class TestSpell(unittest.TestCase):
    def test_decimal(self):
        self.assertEqual(spell(Decimal("12.50")), "اثنا عشر وخمسون")

    def test_float_is_not_trusted(self):
        self.assertEqual(spell(0.1 + 0.2), "صفر وثلاثون")

    def test_integral_decimal_has_no_fraction(self):
        self.assertEqual(spell(Decimal("7.00")), "سبعة")

    def test_string_input(self):
        self.assertEqual(spell("125"), "مئة وخمسة وعشرون")


class TestSpellAmount(unittest.TestCase):
    def test_whole_amount(self):
        self.assertEqual(spell_amount(1500, "EGP", wrap=False), "ألف وخمسمئة جنيه")

    def test_amount_with_piastres(self):
        self.assertEqual(
            spell_amount("1234.50", "EGP"),
            "فقط ألف ومئتان وأربعة وثلاثون جنيهاً وخمسون قرشاً لا غير",
        )

    def test_zero_amount(self):
        self.assertEqual(spell_amount(0, "EGP", wrap=False), "صفر جنيه")

    def test_only_piastres(self):
        self.assertEqual(spell_amount("0.75", "EGP", wrap=False), "خمسة وسبعون قرشاً")

    def test_other_currencies(self):
        self.assertEqual(spell_amount(10, "SAR", wrap=False), "عشرة ريالات")
        self.assertEqual(spell_amount(10, "USD", wrap=False), "عشرة دولارات")

    def test_negative_amount(self):
        self.assertEqual(spell_amount("-20", "EGP", wrap=False), "سالب عشرون جنيهاً")

    def test_unknown_currency(self):
        with self.assertRaises(ValueError):
            spell_amount(10, "XYZ")


class TestInvariants(unittest.TestCase):
    def test_no_digits_in_output(self):
        for number in list(range(0, 2000)) + [10 ** k for k in range(1, 12)] + [123456789, 999999999, 999999999999]:
            text = spell_integer(number)
            self.assertFalse(any(ch.isdigit() for ch in text), number)

    def test_no_double_spaces(self):
        for number in range(0, 5000):
            text = spell_integer(number)
            self.assertNotIn("  ", text)
            self.assertEqual(text, text.strip())

    def test_spellings_are_unique_under_100(self):
        words = [spell_integer(n) for n in range(1, 100)]
        self.assertEqual(len(words), len(set(words)))


if __name__ == "__main__":
    unittest.main()
