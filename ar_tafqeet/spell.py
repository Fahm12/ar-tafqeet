"""Spell a number in Arabic words, the way an Egyptian invoice writes the amount.

The rules are data, not code: the three tables below are the whole grammar this
module implements, which is why they are easy to check against a dictionary and
easy to test one row at a time.

Scope, stated plainly: this spells the number. It does not do full case
agreement (إعراب) with a following counted noun - see README "What this does
not do" - except for the one construct form Arabic demands before a scale word
(مئتان ألف -> مئتا ألف).
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

UNITS = {
    0: "صفر", 1: "واحد", 2: "اثنان", 3: "ثلاثة", 4: "أربعة",
    5: "خمسة", 6: "ستة", 7: "سبعة", 8: "ثمانية", 9: "تسعة",
}
TEENS = {
    10: "عشرة", 11: "أحد عشر", 12: "اثنا عشر", 13: "ثلاثة عشر", 14: "أربعة عشر",
    15: "خمسة عشر", 16: "ستة عشر", 17: "سبعة عشر", 18: "ثمانية عشر", 19: "تسعة عشر",
}
TENS = {
    20: "عشرون", 30: "ثلاثون", 40: "أربعون", 50: "خمسون",
    60: "ستون", 70: "سبعون", 80: "ثمانون", 90: "تسعون",
}
HUNDREDS = {
    100: "مئة", 200: "مئتان", 300: "ثلاثمئة", 400: "أربعمئة", 500: "خمسمئة",
    600: "ستمئة", 700: "سبعمئة", 800: "ثمانمئة", 900: "تسعمئة",
}

# scale value -> (singular, dual, plural 3-10, accusative singular 11+)
SCALES = {
    1000: ("ألف", "ألفان", "آلاف", "ألفاً"),
    1000000: ("مليون", "مليونان", "ملايين", "مليوناً"),
    1000000000: ("مليار", "ملياران", "مليارات", "ملياراً"),
}

JOIN = " و"


def _below_hundred(number: int) -> str:
    if number < 10:
        return UNITS[number]
    if number < 20:
        return TEENS[number]
    tens, units = divmod(number, 10)
    if units == 0:
        return TENS[tens * 10]
    return UNITS[units] + JOIN + TENS[tens * 10]


def _below_thousand(number: int) -> str:
    """1..999 as words, without any scale word."""
    if number < 100:
        return _below_hundred(number)
    hundreds, rest = divmod(number, 100)
    word = HUNDREDS[hundreds * 100]
    if rest == 0:
        return word
    return word + JOIN + _below_hundred(rest)


def _construct(word: str) -> str:
    """Drop the final ن of a dual before a scale word: مئتان ألف -> مئتا ألف."""
    if word.endswith("ان"):
        return word[:-1]
    return word


def _scale_phrase(count: int, scale: int) -> str:
    """Arabic agreement for a counted scale word, decided by the last part of the count.

    3-10 take the plural (ثلاثة آلاف), 11-99 the accusative singular (أحد عشر ألفاً),
    exact hundreds and 1/2 take the plain singular (مئة ألف, مئتا ألف).
    """
    singular, dual, plural, accusative = SCALES[scale]
    if count == 1:
        return singular
    if count == 2:
        return dual
    words = _below_thousand(count)
    rest = count % 100
    if 3 <= rest <= 10:
        return words + " " + plural
    if 11 <= rest <= 99:
        return _construct(words) + " " + accusative
    return _construct(words) + " " + singular


def spell_integer(number: int) -> str:
    """Spell a non-negative integer in words."""
    if not isinstance(number, int) or isinstance(number, bool):
        raise TypeError("spell_integer() expects an int")
    if number < 0:
        return "سالب " + spell_integer(-number)
    if number == 0:
        return UNITS[0]
    if number > 999_999_999_999:
        raise ValueError("only numbers below one trillion are supported")

    parts = []
    remainder = number
    for scale in sorted(SCALES, reverse=True):
        chunk, remainder = divmod(remainder, scale)
        if chunk:
            parts.append(_scale_phrase(chunk, scale))
    if remainder:
        parts.append(_below_thousand(remainder))
    return JOIN.join(parts)


def spell(number) -> str:
    """Spell an int or a Decimal, with the fractional part in words too."""
    if isinstance(number, bool):
        raise TypeError("spell() does not take a bool")
    if isinstance(number, float):
        number = Decimal(str(number))
    if isinstance(number, Decimal):
        if number == number.to_integral_value():
            return spell_integer(int(number))
        whole = int(number)
        fraction = abs(number - whole)
        digits = str(fraction.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)).split(".")[1]
        cents = int(digits)
        return spell_integer(whole) + JOIN + spell_integer(cents)
    if isinstance(number, int):
        return spell_integer(number)
    try:
        return spell(Decimal(str(number)))
    except (InvalidOperation, ValueError) as error:
        raise ValueError(f"cannot spell {number!r}") from error


# currency -> (unit forms, subunit forms); each is (singular, dual, plural 3-10, accusative 11+)
CURRENCIES = {
    "EGP": (("جنيه", "جنيهان", "جنيهات", "جنيهاً"), ("قرش", "قرشان", "قروش", "قرشاً")),
    "SAR": (("ريال", "ريالان", "ريالات", "ريالاً"), ("هللة", "هللتان", "هللات", "هللة")),
    "AED": (("درهم", "درهمان", "دراهم", "درهماً"), ("فلس", "فلسان", "فلوس", "فلساً")),
    "USD": (("دولار", "دولاران", "دولارات", "دولاراً"), ("سنت", "سنتان", "سنتات", "سنتاً")),
    "KWD": (("دينار", "ديناران", "دنانير", "ديناراً"), ("فلس", "فلسان", "فلوس", "فلساً")),
}


def _money_phrase(count: int, forms: tuple) -> str:
    """Count + currency word, with the same agreement rule the scale words use."""
    singular, dual, plural, accusative = forms
    if count == 1:
        return singular + " واحد"
    if count == 2:
        return dual
    words = spell_integer(count)
    rest = count % 100
    if 3 <= rest <= 10:
        return words + " " + plural
    if 11 <= rest <= 99:
        return words + " " + accusative
    return words + " " + singular


def spell_amount(value, currency: str = "EGP", *, wrap: bool = True) -> str:
    """Spell an amount the way an invoice prints it: 1,234.50 -> ألف ومئتان ..."""
    spec = CURRENCIES.get(currency.upper())
    if spec is None:
        raise ValueError(f"unknown currency {currency!r}; known: {', '.join(sorted(CURRENCIES))}")
    unit_forms, subunit_forms = spec

    if isinstance(value, float):
        value = Decimal(str(value))
    amount = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    negative = amount < 0
    amount = abs(amount)
    whole = int(amount)
    cents = int((amount - whole) * 100)

    if whole == 0 and cents == 0:
        text = "صفر " + unit_forms[0]
    elif whole == 0:
        text = _money_phrase(cents, subunit_forms)
    elif cents == 0:
        text = _money_phrase(whole, unit_forms)
    else:
        text = _money_phrase(whole, unit_forms) + JOIN + _money_phrase(cents, subunit_forms)

    if negative:
        text = "سالب " + text
    return "فقط " + text + " لا غير" if wrap else text
