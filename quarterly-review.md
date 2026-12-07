# Quarterly Review — 30 Minutes

*All names, companies, dates and figures in this example are fictional, created only to show how the template works.*

A register goes stale the week after it is written. This routine keeps
**Project Lantern** — the customer-service and stock agents at **Fernwood Home & Garden** — current in 30 minutes, once a quarter. The same routine
works for any estate: run it, clear every FAIL, and the register is true
again. Book it in the calendar; a review that is not booked does not
happen.

## The routine

### 1. Run the validator and clear every FAIL — 10 minutes

```
./register-check register.csv
```

Fix each failure it names — a missing owner, an untested kill switch, a
review that is overdue, an irreversible action with no approval gate.
Run it again until it prints PASS. If the register cannot pass, it is not
a register yet; it is a list of guesses.

### 2. Re-test any kill switch not tested in 90 days — 10 minutes

The validator already named the stale ones. For each one, stop the agent
the way the register says, time how long it takes, and log the result in
the kill-switch log with a Pass or a Fail. If a test fails, write the
follow-up in the same row before you move on — the follow-up is part of
the test, not an afterthought. Then update the register's `Kill switch
last tested` date to the log's latest Pass, so the two files agree.

In the Project Lantern example this is how Stock Watcher's failed test
(KS-02, 2026-11-10) became a passing re-test (KS-03, 2026-11-20): the
failure was logged with a follow-up, the scheduled-report job was fixed,
and the re-test passed.

### 3. Re-confirm owners and tiers — 5 minutes

For each agent, ask two questions: is the owner still the right person,
and is the tier still true?

- **Owners:** Amara Osei (Lantern Helper, Delivery Notifier), Jonas
  Lindqvist (Stock Watcher, Old Chatbot), Sofia Marchetti (Returns
  Processor), Daniel Reyes (Price Updater). Anyone who left the team, or
  changed roles, needs a new named owner in the register — an agent whose
  owner left is an ownerless agent.
- **Tiers and systems:** did any agent quietly gain a new system, a new
  permission, or a new irreversible action since the last review? Check
  the permission matrix row by row. A T1 agent that started sending
  messages on its own is not a T1 agent any more, and a new system with
  no matrix row is a hole the validator will catch — add the row, or
  take the permission away.

### 4. Retire or pause what nobody uses, and set the next review — 5 minutes

- Pause or retire agents nobody uses any more. Retired agents stay in the
  register for history (like Old Chatbot, A-06) — they are exempt from the
  review and kill-switch checks, but they keep their owner and their
  kill-switch method on record.
- Set every Active agent's `Next review due` to +90 days from today, and
  book the next quarterly review. The 90-day cycle is the pack's rule, not
  an industry standard — but a cycle nobody books is no cycle at all.

## Done when

- `register-check` prints PASS.
- Every Active agent's kill switch was tested in the last 90 days, and the
  log's latest Pass dates match the register.
- Every owner is still the right person, every tier still describes what
  the agent actually does, and every system an agent can touch has a
  permission-matrix row.
- `Next review due` is +90 days for every Active agent, and the next
  quarterly review is in the calendar.
