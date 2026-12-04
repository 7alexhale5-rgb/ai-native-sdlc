# CI that never stops for a budget

## What it is

If CI stops when a hosted-minutes budget runs out, every merge waits. Run CI on runners you control or pay per minute, so a pull request is never blocked by a budget.

## Evidence from one developer's history

Moved off metered runners the same week as pieces 1 and 2, so its share of that jump is unclear.

## Start here

Your CI provider's self-hosted runner docs.

## How it goes wrong

Agents waiting on a budget reset with green code ready to merge.
