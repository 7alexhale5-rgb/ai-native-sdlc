# The demo: one planted bug, fixed the proof-loop way

`cart.py` is a tiny shopping cart. Its tests all pass. A customer still got charged the wrong amount.

## Run the proof loop on it (minutes 10 to 25)

1. **Define fixed before touching code.** Read the customer's report at the top of `cart.py`. Write, in
   plain steps, what a person would do and what they should see when it is fixed. For example:
   "Add 3 mugs at $12.50. Apply the 10% code. Apply it again. The total still reads $33.75."
2. **Reproduce first, and save it.** Run your steps against the current code and save the output
   (`python3 -c "..." > before.txt`). If you cannot reproduce it, it stays "unknown", not "fixed".
3. **Fix the smallest thing.** One change.
4. **Replay the same steps and save it** (`after.txt`). Add a test that would have caught it.
5. **Get a second opinion.** Ask a model from another family to review the diff.
6. **Say "fixed" only with the proof:** the two captures, the new test passing, and the commit sha.

Ask Claude to do all six with the starter installed. Watch the `proof_before_stop` hook send it back if
it says "fixed" without the sha or test result.

The answer is in `SOLUTION.md`. Try first.
