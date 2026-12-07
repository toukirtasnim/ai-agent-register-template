# Kill-Switch Test Log

One row per kill-switch test. A kill switch that has never been tested is
a guess, not a control — test every Active agent's kill switch at least
every 90 days (the pack's rule) and log the result here.

Copy this table for your own estate, or start from the sheet in
`register.xlsx` / `kill-switch-log.csv` — all three formats carry the same
8 columns.

| Test ID | Agent ID | Date tested | Tested by | Method used | Result | Time to stop | Notes / follow-up |
| --- | --- | --- | --- | --- | --- | --- | --- |

## What each column means

- **Test ID** — a short unique ID for the test (for example KS-01).
- **Agent ID** — the ID from the register (for example A-01).
- **Date tested** — the date the test ran (YYYY-MM-DD). The register's
  `Kill switch last tested` date for each Active agent must match the
  latest Pass entry here — the validator checks this.
- **Tested by** — the person who ran the test.
- **Method used** — the kill-switch method from the register, as actually
  used.
- **Result** — Pass or Fail.
- **Time to stop** — how long the agent took to stop (for example
  "2 minutes").
- **Notes / follow-up** — what happened, and what happens next. A Fail
  row must have a follow-up — a failed kill-switch test with no follow-up
  is a validator FAIL.

## Prove it is governed

```
./register-check register.csv
```

The validator fails if the register's kill-switch date disagrees with this
log's latest Pass entry, or if a Fail row has no follow-up. See
`kill-switch-log-example.md` for the completed fictional example, including
one failed test with a follow-up.
