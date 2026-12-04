"""A tiny shopping cart for the first-hour demo. It has one planted bug.

The bug report, as a customer wrote it:
    "I had 3 mugs at $12.50 and a 10% off code. The total said $33.75. I think it should be $33.75 too,
     but when I added a $0.99 sticker it said $34.64 and my friend's calculator says $34.64... wait,
     no: with the code it should be $34.64? I'm confused, but the receipt for 3 mugs alone with the
     code applied twice by mistake said $30.38."

Step one of the proof loop is to turn a report like that into "what fixed looks like".
"""

from decimal import ROUND_HALF_UP, Decimal


class Cart:
    def __init__(self):
        self.lines = []  # (name, unit_price, qty)
        self.discount_pct = Decimal("0")

    def add(self, name, unit_price, qty=1):
        if qty < 1:
            raise ValueError("qty must be at least 1")
        self.lines.append((name, Decimal(str(unit_price)), qty))

    def apply_code(self, pct):
        """Apply a percent-off code. Only one code can be active."""
        self.discount_pct += Decimal(str(pct))

    def subtotal(self):
        return sum((price * qty for _, price, qty in self.lines), Decimal("0"))

    def total(self):
        off = self.subtotal() * self.discount_pct / Decimal("100")
        return (self.subtotal() - off).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
