# ar-tafqeet

Spell an amount in Arabic words, the way an Egyptian invoice or cheque has to print it.

```python
>>> from ar_tafqeet import spell_amount, spell_integer
>>> spell_amount("1234.50", "EGP")
'فقط ألف ومئتان وأربعة وثلاثون جنيهاً وخمسون قرشاً لا غير'
>>> spell_integer(1234567)
'مليون ومئتان وأربعة وثلاثون ألفاً وخمسمئة وسبعة وستون'
```

```bash
$ python -m ar_tafqeet 1500 --currency EGP
فقط ألف وخمسمئة جنيه لا غير
```

## The problem

In Egypt an invoice, a receipt and a cheque carry the amount twice: in digits, and in words. The words are what stops a `1,500` becoming `15,000` when someone adds a zero. Accounting software writes that line for you in English; in Arabic it is usually typed by hand, every time, and it is exactly the kind of line a person gets wrong at 6pm.

The rules are not hard, but there are a lot of them and they interact: `3` to `10` take a plural (`ثلاثة آلاف`), `11` to `99` take an accusative singular (`أحد عشر ألفاً`), `200` takes a dual with the ن dropped before the counted word (`مئتا ألف`), and the currency word changes with the number in front of it (`جنيه واحد`, `جنيهان`, `ثلاثة جنيهات`, `أحد عشر جنيهاً`).

`ar-tafqeet` is a table of those rules plus the composition logic, in pure standard-library Python, with tests that check the table row by row.

## How it works

Three dictionaries hold the whole grammar: units, teens and tens, and the hundreds. Three more hold the scale words (thousand, million, billion) in their four forms: singular, dual, plural for 3-10, and the accusative singular for 11-99. A number is split into three-digit groups; each group is spelled, then joined to its scale word with the agreement rule that matches the group's last part; the groups are joined with و.

The agreement rule is one function, `_scale_phrase()`, and the same rule is reused for the currency word, which is why `1500` gives `ألف وخمسمئة جنيه` (singular, because the last part is an exact hundred) while `1234` gives `ألف ومئتان وأربعة وثلاثون جنيهاً` (accusative, because the last part is 34).

## Numbers

Everything below comes from `benchmarks/sweep.py`, which is in the repo so the run can be repeated.

| measure | result |
| --- | --- |
| integers spelled (0 to 1,000,000) | 1,000,001 |
| exceptions raised | 0 |
| outputs containing a digit (Latin or Arabic-Indic) | 0 |
| outputs with double or edge spaces | 0 |
| empty outputs | 0 |
| distinct spellings for 1 to 99 | 99 (no collisions) |
| time for the full sweep | 1.81 s (about 552,000 numbers per second) |

The sweep is the real test of a rule table: a wrong row shows up as a digit or an empty string somewhere in a million outputs, not as a unit test that happened to pass.

Unit tests: 22, standard library only, `python -m unittest discover -s tests`. They cover a 36-case table of exact spellings (0 to 1,234,567 plus the scale boundaries), the currency agreement forms, the CLI exit codes, and the invariants above.

## Usage

```python
from ar_tafqeet import spell_integer, spell_amount

spell_integer(0)            # 'صفر'
spell_integer(200000)       # 'مئتا ألف'
spell_integer(11000)        # 'أحد عشر ألفاً'

spell_amount(1, "EGP")               # 'فقط جنيه واحد لا غير'
spell_amount("0.01", "EGP")          # 'فقط قرش واحد لا غير'
spell_amount(1500, "EGP", wrap=False)  # 'ألف وخمسمئة جنيه'
```

Currencies in the table: `EGP`, `SAR`, `AED`, `USD`, `KWD`. Adding one is a single table entry with its four forms; nothing else changes.

## What this does not do

- **No full case agreement (إعراب).** The library fixes the one form Arabic insists on before a counted word, the dropped ن of a dual (`مئتان ألف` -> `مئتا ألف`), and the singular/dual/plural/accusative choice for the scale and currency words. It does not inflect for a following noun beyond that, so it is correct for the invoice pattern and not a grammar engine.
- **No fractions other than hundredths.** Cheques sometimes write نصف or ربع; that is not here.
- **No reverse direction.** It spells numbers; it does not read Arabic words back into a number.
- **Up to one trillion minus one.** Larger values raise `ValueError` rather than guessing.
- **No ordinals** (الأول, الثاني) and no dates.

## License

MIT.
