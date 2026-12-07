# Permission Matrix — Completed Example: Project Lantern

*All names, companies, dates and figures in this example are fictional, created only to show how the template works.*

This is the completed example for **Project Lantern** — the rollout of
customer-service and stock agents at **Fernwood Home & Garden**, a made-up
regional home-goods retailer. The example window is **November 2026**.

Every row names an Agent ID from `register-example.md`, and both T2 / T3
agents have rows: Returns Processor (A-03, T2) may execute refunds only
after Sofia Marchetti approves each one, and Price Updater (A-04, T3) may
write prices only inside the guardrails. Lantern Helper (A-01, T1) and
Stock Watcher (A-02, T0) are read-only — a T1 agent drafts, a human sends,
so no Send permission appears anywhere in this matrix.

| Agent ID | System / tool | Permission | Scope / limits | Irreversible? | Approval required? | Approved by | Date approved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-01 | Helpdesk inbox | Read | Read customer messages; drafts replies for a human to send | No | No | Amara Osei | 2026-11-25 |
| A-02 | Stock system | Read | Read stock levels; no changes | No | No | Jonas Lindqvist | 2026-11-20 |
| A-03 | Orders system | Read | Read order history to check a return | No | No | Sofia Marchetti | 2026-11-25 |
| A-03 | Refunds system | Execute | Process a refund only after Sofia Marchetti approves it | Yes | Yes | Sofia Marchetti | 2026-11-25 |
| A-04 | Stock system | Read | Read stock levels before changing a price | No | No | Daniel Reyes | 2026-11-28 |
| A-04 | Price system | Write | Change listed prices within the guardrails only | Yes | Yes | Daniel Reyes | 2026-11-28 |
| A-05 | Helpdesk inbox | Read | Read delivery questions; drafts replies for a human to send | No | No | Amara Osei | 2026-11-18 |
