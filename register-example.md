# AI Agent Register — Completed Example: Project Lantern

*All names, companies, dates and figures in this example are fictional, created only to show how the template works.*

This is the completed example for **Project Lantern** — the rollout of
customer-service and stock agents at **Fernwood Home & Garden**, a made-up
regional home-goods retailer. The example window is **November 2026**
(last reviewed / kill-switch-tested dates) with next reviews due in
**February 2027**; the register is judged as of **2026-12-06**.

Six agents, covering all four autonomy tiers: Lantern Helper (T1, Active),
Stock Watcher (T0, Active), Returns Processor (T2, Active), Price Updater
(T3, Active), Delivery Notifier (T1, Paused for the holiday freeze), and
Old Chatbot (T0, Retired, kept for history). The same agents, owners, and
Agent IDs appear in `permission-matrix-example.md`,
`kill-switch-log-example.md`, and the `register.xlsx` workbook.

This register passes the validator:

```
./register-check --as-of 2026-12-06 register-example.csv
PASS — 11 checks run, 0 failures
```

| Agent ID | Agent name | Owner | Business purpose | Autonomy tier | Data it can access | Systems / tools it can act on | Irreversible actions | Approval gate | Kill switch (how to stop it) | Kill switch last tested | Last reviewed | Next review due | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A-01 | Lantern Helper | Amara Osei | Answers customer questions about orders and deliveries; drafts replies for a human to send | T1 | Customer messages and order history (read only) | Helpdesk inbox | No | Amara Osei sends every reply; nothing is sent by the agent | Disable the agent in the helpdesk settings | 2026-11-25 | 2026-11-25 | 2027-02-23 | Active |
| A-02 | Stock Watcher | Jonas Lindqvist | Reads stock levels each morning and reports low stock to the inventory lead | T0 | Stock levels (read only) | Stock system | No | None — the agent takes no action | Pause the stock feed | 2026-11-20 | 2026-11-20 | 2027-02-18 | Active |
| A-03 | Returns Processor | Sofia Marchetti | Processes customer returns and refunds after a human approves each refund | T2 | Order history and refund records | Orders system; Refunds system | Yes | Sofia Marchetti approves each refund before it is sent | Revoke the refunds system login | 2026-11-25 | 2026-11-25 | 2027-02-23 | Active |
| A-04 | Price Updater | Daniel Reyes | Updates listed prices within the agreed guardrails | T3 | Current prices and stock levels | Price system; Stock system | Yes | Daniel Reyes reviews a sample of price changes each week; any change outside the guardrails needs approval first | Turn off the price-update job | 2026-11-28 | 2026-11-28 | 2027-02-26 | Active |
| A-05 | Delivery Notifier | Amara Osei | Drafts delivery updates for customers | T1 | Delivery status (read only) | Helpdesk inbox | No | Amara Osei sends every update; nothing is sent by the agent | Disable the agent in the helpdesk settings | 2026-11-18 | 2026-11-18 | 2027-02-16 | Paused |
| A-06 | Old Chatbot | Jonas Lindqvist | Answered customer questions before Lantern Helper replaced it | T0 | Customer messages (read only, historic) | Helpdesk inbox (disconnected) | No | None — the agent is retired | Helpdesk login revoked |  |  |  | Retired |

## Notes on the example

- **A-05 Delivery Notifier** is Paused for the holiday freeze. It still has
  a named owner (Amara Osei) and a tested kill switch — Paused agents are
  exempt from the review-freshness checks, not from having an owner and a
  kill switch.
- **A-06 Old Chatbot** is Retired and kept for history. It has no review
  dates and no kill-switch test date — Retired agents are exempt from the
  review and kill-switch checks, and the validator says so instead of
  silently skipping them.
- **A-03 Returns Processor** is the T2 example: it can refund a customer,
  so every refund needs Sofia Marchetti's approval first. **A-04 Price
  Updater** is the T3 example: it changes prices on its own, but only
  inside the listed guardrails, and Daniel Reyes reviews a sample each week.
- Every Active agent's kill-switch test date matches the latest Pass entry
  for that agent in `kill-switch-log-example.md` — the validator checks
  this, so the two files cannot drift apart.
