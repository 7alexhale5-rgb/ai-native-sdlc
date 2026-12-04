"""Tests for the demo cart. They all pass, and the bug is still there: that is the lesson.

Run: python3 -m unittest discover -s demo
"""

import unittest
from decimal import Decimal

from cart import Cart


class CartTests(unittest.TestCase):
    def test_subtotal(self):
        c = Cart()
        c.add("mug", 12.50, 3)
        c.add("sticker", 0.99)
        self.assertEqual(c.subtotal(), Decimal("38.49"))

    def test_one_code(self):
        c = Cart()
        c.add("mug", 12.50, 3)
        c.apply_code(10)
        self.assertEqual(c.total(), Decimal("33.75"))

    def test_rejects_zero_qty(self):
        with self.assertRaises(ValueError):
            Cart().add("mug", 12.50, 0)


if __name__ == "__main__":
    unittest.main()
