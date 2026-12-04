# Solution

`apply_code` adds to the discount (`+=`) instead of replacing it. Applying a 10% code twice gives 20% off:
3 mugs at $12.50 is $37.50, and 20% off is $30.00, not the $33.75 the customer expected. (The receipt the
customer remembered is not exact. That is normal: the report is a lead, the reproduction is the fact.)

The fix is one character: `self.discount_pct = Decimal(str(pct))`.

The test that would have caught it:

```python
def test_code_applied_twice_counts_once(self):
    c = Cart()
    c.add("mug", 12.50, 3)
    c.apply_code(10)
    c.apply_code(10)
    self.assertEqual(c.total(), Decimal("33.75"))
```

Why the passing tests missed it: every test applied the code once. Passing tests prove the code does what
the tests say, not what the customer needs. That is why the loop starts from the customer's steps.
