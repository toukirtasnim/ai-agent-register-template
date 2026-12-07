# Permission Matrix

One row per agent × system. Every T2 / T3 agent in the register must have
at least one row here, and every row must name an Agent ID that exists in
the register — the validator checks both.

Copy this table for your own estate, or start from the Permission Matrix sheet in `register.xlsx` / `permission-matrix.csv` — all three formats carry the same 8 columns.

| Agent ID | System / tool | Permission | Scope / limits | Irreversible? | Approval required? | Approved by | Date approved |
| --- | --- | --- | --- | --- | --- | --- | --- |

## What each column means

- **Agent ID** — the ID from the register (for example A-01).
- **System / tool** — the system this row is about.
- **Permission** — Read, Write, Execute, or Send.
- **Scope / limits** — exactly what the agent may do in this system, and
  what it may not do. Vague scope is how an agent quietly gains a new
  system.
- **Irreversible?** — Yes if the agent can do something irreversible in
  this system; No if not.
- **Approval required?** — Yes if a human must approve before the agent
  acts; No if not. Always Yes when Irreversible? is Yes.
- **Approved by** — the person who approved this permission.
- **Date approved** — the date it was approved (YYYY-MM-DD).

## Prove it is governed

```
./register-check register.csv
```

The validator fails if a T2 / T3 agent has no permission-matrix row, or if
any row names an Agent ID that is not in the register. See
`permission-matrix-example.md` for the completed fictional example.
