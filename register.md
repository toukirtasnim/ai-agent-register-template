# AI Agent Register

One row per agent. One named owner, one autonomy tier, one kill-switch
method per row. No ownerless agents, no tierless agents, no unkillable
agents.

Copy this table for your own estate, or start from `register.xlsx` /
`register.csv` — all three formats carry the same 14 columns.

| Agent ID | Agent name | Owner | Business purpose | Autonomy tier | Data it can access | Systems / tools it can act on | Irreversible actions | Approval gate | Kill switch (how to stop it) | Kill switch last tested | Last reviewed | Next review due | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## What each column means

- **Agent ID** — a short unique ID (for example A-01). The permission matrix
  and the kill-switch log link to the register by this ID.
- **Agent name** — what the team calls it.
- **Owner** — one named person who answers for this agent. Never blank:
  if nobody is named, the agent has no owner.
- **Business purpose** — what the agent is for, in one line.
- **Autonomy tier** — T0, T1, T2, or T3 (see below).
- **Data it can access** — what data the agent can read.
- **Systems / tools it can act on** — every system the agent can touch.
- **Irreversible actions** — Yes if the agent can do something that cannot
  be undone (refund a customer, change a price, send a message); No if not.
- **Approval gate** — who approves each irreversible step, and how. Required
  whenever Irreversible actions is Yes.
- **Kill switch (how to stop it)** — the exact way to stop the agent: the
  button, the login to revoke, or the job to turn off.
- **Kill switch last tested** — the date the kill switch was last tested
  (YYYY-MM-DD). Test it at least every 90 days — the pack's rule.
- **Last reviewed** — the date this agent was last reviewed (YYYY-MM-DD).
- **Next review due** — the date the next review is due (YYYY-MM-DD).
  Review at least every 90 days — the pack's rule.
- **Status** — Proposed, Active, Paused, or Retired. Only Active agents must
  pass every validator check. Paused agents must still have an owner and a
  kill switch. Retired agents are kept for history and are exempt from the
  review and kill-switch checks.

## Autonomy tiers

- **T0 — Observe only.** Reads and reports. Takes no action, sends nothing,
  changes nothing.
- **T1 — Draft only.** Drafts replies, summaries, or proposals. A named
  human sends, approves, or files every output.
- **T2 — Act with approval.** Acts only after a named human approves each
  irreversible step. No approval, no action.
- **T3 — Act within guardrails.** Acts autonomously inside the listed
  limits (systems, data, spend/rate caps, hours). A named human reviews a
  sample afterwards, and any action outside the limits needs approval first.
  T3 is never "act without limits".

## Prove it is governed

Run the validator against the CSV twin (no install — Python standard
library only):

```
./register-check register.csv
```

Exit 0 means every check passes. Exit 1 names each failure by Agent ID,
row, exact problem, and exact fix. See `register-example.md` for a
completed fictional register that passes.
