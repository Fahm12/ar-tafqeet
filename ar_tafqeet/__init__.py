"""ar-tafqeet: spell amounts in Arabic words for invoices, cheques and receipts."""
from .spell import CURRENCIES, spell, spell_amount, spell_integer

__version__ = "0.1.0"
__all__ = ["CURRENCIES", "spell", "spell_amount", "spell_integer"]
