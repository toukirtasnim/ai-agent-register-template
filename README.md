# AI Agent Register Template

Free AI agent register template in Excel (.xlsx) and Markdown — inventory every agent, name one owner, set autonomy tiers, log kill-switch tests — with a validator that fails loudly on ungoverned agents. No sign-up.
[![tests](https://github.com/toukirtasnim/ai-agent-register-template/actions/workflows/test.yml/badge.svg)](https://github.com/toukirtasnim/ai-agent-register-template/actions/workflows/test.yml)

![AI agent register dashboard with total, active, review-overdue and kill-switch-stale tiles](assets/ai-agent-register.svg)

**Before:** agents nobody listed, owners nobody named, kill switches nobody tested.
**After:** one Excel dashboard counts active, overdue and stale agents live — and the validator fails loudly on any agent with no owner, no kill switch, or a review past due.

Every template ships with a worked fictional example — Project Lantern, the rollout of customer-service and stock agents at Fernwood Home & Garden — and the templates link to each other by Agent ID (A-01 to A-06), so the pack reads as one governed estate, not three unrelated files. Markdown and CSV ship as separate blank files; the workbook ships with the example filled in, and you clear it to start blank (see below).

**An AI agent register is one list of every AI agent running in your team or organisation: what it does, who owns it, what it can touch, what it may do without asking, and how it is stopped.** If you cannot list your agents, you cannot govern them — and most organisations cannot. Only 18% maintain a current, complete inventory of their AI agents (IBM Institute for Business Value, 2026), while 82% have found at least one agent created without security or IT knowing (Cloud Security Alliance, January 2026 survey of 418 IT and security professionals).

## What you get

- **A register that calculates.** `register.xlsx` opens on a **Dashboard** — live KPI tiles (total, Active/Paused/Retired, review overdue, kill-switch stale, irreversible actions, permission rows) and an agents-by-autonomy-tier chart — with dropdowns for Autonomy tier, Status and Irreversible actions, conditional formatting, formulas for Review overdue and Kill-switch stale flags, Approval check and Follow-up check columns on the companion sheets, an Instructions sheet, filters, frozen panes and print-ready layout. Change a date and the flags and dashboard update at once.
- **Two companion templates on the same rollout.** A permission matrix (one row per agent × system: what each agent may do, where, and who approved it) and a kill-switch test log (one row per test: what was stopped, how fast, and what happened when a test failed). Every T2 / T3 agent has a permission-matrix row, and every Active agent's kill-switch test date matches the log's latest Pass entry — the validator checks both.
- **Blank and example for every template.** The blank Markdown and CSV files are the files to use; for Excel, copy the workbook first, then clear the example rows (see below). The example shows how a finished one looks, with the same project, people and Agent IDs throughout.
- **A 30-minute quarterly review** (`quarterly-review.md`) that keeps the register alive — the routine every template pack leaves out.
- **A validator that proves the register is governed** (`register-check`): 11 checks covering owners, kill switches, review dates, approval gates, tiers, linked IDs, and the fictional-example rule. See below.

No account, no email, no tool to install to use the templates. Only the validator needs Python, and only to prove the pack.

## The register — 14 columns

The same 14 columns in the Markdown table, the CSV, and the workbook. The workbook adds two formula columns after them (Review overdue, Kill-switch stale) — those are calculated, never typed.

| Agent ID | Agent name | Owner | Business purpose | Autonomy tier | Data it can access | Systems / tools it can act on | Irreversible actions | Approval gate | Kill switch (how to stop it) | Kill switch last tested | Last reviewed | Next review due | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

- **Agent ID** — a short unique ID (for example A-01). The permission matrix and the kill-switch log link to the register by this ID.
- **Agent name** — what the team calls it.
- **Owner** — one named person who answers for this agent. Never blank: if nobody is named, the agent has no owner.
- **Business purpose** — what the agent is for, in one line.
- **Autonomy tier** — T0, T1, T2, or T3 (see below).
- **Data it can access** — what data the agent can read.
- **Systems / tools it can act on** — every system the agent can touch.
- **Irreversible actions** — Yes if the agent can do something that cannot be undone (refund a customer, change a price, send a message); No if not.
- **Approval gate** — who approves each irreversible step, and how. Required whenever Irreversible actions is Yes.
- **Kill switch (how to stop it)** — the exact way to stop the agent: the button, the login to revoke, or the job to turn off.
- **Kill switch last tested** — the date the kill switch was last tested (YYYY-MM-DD). Test it at least every 90 days — the pack's rule.
- **Last reviewed** — the date this agent was last reviewed (YYYY-MM-DD).
- **Next review due** — the date the next review is due (YYYY-MM-DD). Review at least every 90 days — the pack's rule.
- **Status** — Proposed, Active, Paused, or Retired. Only Active agents must pass the freshness checks (kill-switch tested, review current, log agrees). Every non-Retired agent must still have an owner and a kill switch, and every agent must have a valid tier, a unique ID and a name. Paused agents must still have an owner and a kill switch. Retired agents are kept for history and are exempt from the review and kill-switch checks.

## Autonomy tiers

The four tiers, defined the same way in the register, the workbook's `How to use` sheet, and the validator. Pick the tier that describes what the agent actually does — not what it is supposed to do.

- **T0 — Observe only.** Reads and reports. Takes no action, sends nothing, changes nothing.
- **T1 — Draft only.** Drafts replies, summaries, or proposals. A named human sends, approves, or files every output.
- **T2 — Act with approval.** Acts only after a named human approves each irreversible step. No approval, no action.
- **T3 — Act within guardrails.** Acts autonomously inside the listed limits (systems, data, spend/rate caps, hours). A named human reviews a sample afterwards, and any action outside the limits needs approval first. T3 is never "act without limits".

## Files

Use the blank Markdown or CSV file to start your own estate — or, in Excel, copy the workbook first, then clear the example rows. Read the example first to see how a finished one looks.

- `register.xlsx` — the lead file. Sheets: `Dashboard`, `Register`, `Permission Matrix`, `Kill-Switch Log`, `Summary`, `How to use`, `Instructions`. The `Register` sheet ships with the 6-agent Project Lantern example (A-01 to A-06, all four tiers). The blank `.md` and `.csv` carry the same 14 columns with no rows.
- `register.md` / `register.csv` — blank register, with a column guide and the four tiers. Start here if you do not use Excel. When you add your first Active agent, add the matching row to `kill-switch-log.csv` as well — same Agent ID, same test date, Result Pass — and, for a T2 / T3 agent, a row in `permission-matrix.csv` for each system it can act on. Without those rows the validator fails, even when the register row itself is correct.
- `register-example.md` / `register-example.csv` — the completed example: 6 agents, A-01 to A-06. A-01 Lantern Helper (T1, Active, Amara Osei) drafts customer replies; A-03 Returns Processor (T2, Active, Sofia Marchetti) refunds only after human approval; A-04 Price Updater (T3, Active, Daniel Reyes) changes prices inside listed guardrails; A-05 Delivery Notifier (T1, Paused for the holiday freeze); A-06 Old Chatbot (T0, Retired, kept for history).
- `permission-matrix.md` / `permission-matrix.csv` — blank permission matrix: one row per agent × system. Columns: Agent ID, System / tool, Permission (Read, Write, Execute or Send), Scope / limits, Irreversible?, Approval required?, Approved by, Date approved.
- `permission-matrix-example.md` / `permission-matrix-example.csv` — the completed example: 7 rows. A-03 has two rows (Orders system, Read; Refunds system, Execute — approval required); A-04 has two rows (Stock system, Read; Price system, Write — approval required).
- `kill-switch-log.md` / `kill-switch-log.csv` — blank kill-switch test log: one row per test. Columns: Test ID, Agent ID, Date tested, Tested by, Method used, Result (Pass or Fail), Time to stop, Notes / follow-up.
- `kill-switch-log-example.md` / `kill-switch-log-example.csv` — the completed example: 6 tests, KS-01 to KS-06. One of them failed — KS-02, Stock Watcher's kill switch, 2026-11-10 — and the row carries the follow-up and the passing re-test, KS-03, 2026-11-20.
- `quarterly-review.md` — the 30-minute quarterly review routine.
- `register-check` and `register_check.py` — the validator and its code. Standard library only, nothing to install.
- `tests/test_register_check.py` — the validator's own tests: 60 tests, including one deliberately broken register per check.
- `examples/register-example.csv` — a clean demo register (the same 6 agents) that passes.
- `examples/broken-register.csv` — a deliberately broken demo register with exactly 4 planted failures, so you can watch the validator fail loudly.
- `examples/demo.sh` — runs both demo commands in order (clean → PASS, broken → FAIL).

### Starting blank in Excel

There is no separate blank `.xlsx`: the workbook ships pre-filled with the example. Before you clear anything, save a copy of the workbook as your working file and keep the downloaded file as the example. Then, in your copy, clear only the typed cells of the example rows — columns A to N of rows 2 to 7 — and leave the two formula columns, O (Review overdue) and P (Kill-switch stale), alone; do not delete the rows themselves. Do the same on the Permission Matrix and Kill-Switch Log sheets, clearing only the typed cells of the example rows and leaving their check-column formulas (Approval check, Follow-up check) alone.

Rows are pre-filled to row 100 on all three sheets: formula columns and dropdowns already cover rows 2 to 100 on each of them. To add more rows, copy row 100 down and extend the Summary counts to cover the new rows. A blank register passes the validator — it checks what is there, it does not invent failures.

## Quickstart — the 5-minute test

1. Open `register.xlsx`. Find A-01: named owner (Amara Osei), tier T1, a kill switch, a test date (2026-11-25), and review dates — and both flags (Review overdue, Kill-switch stale) are blank, because it is current.
2. Change A-01's `Next review due` to yesterday. The Review overdue flag appears.
3. Change A-01's `Kill switch last tested` to 120 days ago. The Kill-switch stale flag appears.
4. Open `register-example.md` and `quarterly-review.md`. Same project, same people, same Agent IDs.
5. Run the validator (below). Exit code 0 means all 11 checks passed.

If nothing recalculates in step 2 or 3, the workbook has failed its own success test — tell us in an issue.

## Install — validator only

The templates need nothing installed. Only the validator needs Python 3 (standard library only, no packages, no virtual environment):

```bash
git clone https://github.com/toukirtasnim/ai-agent-register-template.git
cd ai-agent-register-template
sh examples/demo.sh
```

## Run the validator

From the repo root, against the CSV twin (the `.xlsx` is for humans; the CSV is the machine source of truth):

```bash
python3 register-check --as-of 2026-12-06 register-example.csv
```

Example output:

```
PASS — 11 checks run, 0 failures
Retired agents are exempt from the review / kill-switch checks; Paused agents are exempt from the review / kill-switch freshness checks.
```

Exit code 0 means every check passed. Now run it against the deliberately broken demo register:

```bash
python3 register-check --as-of 2026-12-06 examples/broken-register.csv
```

Example output:

```
A-01 row 3 — Owner is blank — Name one person who owns this agent — an agent with no named owner has nobody to answer for it.
A-02 row 4 — Kill switch last tested is blank — never tested — Test the kill switch now and record the date; an untested kill switch is a guess, not a control.
A-03 row 5 — Last reviewed "2026-08-01" is 127 days ago — more than the pack's 90-day cycle; Next review due "2026-10-30" has passed (as of 2026-12-06) — Review this agent now and set Next review due to +90 days.
A-04 row 6 — Irreversible actions "Yes" but Approval gate is blank — Add the approver and the approval step, or change the tier to T1 (Draft only) so the agent cannot act.
FAIL — 4 failure(s), 9 checks run
Note: check skipped — permission-matrix.csv not found beside the register
Note: check skipped — kill-switch-log.csv not found beside the register
```

Exit code 1 means governance failures were found, each named by Agent ID, row, exact problem, and exact fix. The two "check skipped" notes are expected here: the `examples/` folder has no companion files beside the broken register, so checks 8 and 9 are skipped there and the output says so — they are never silently passed. Run the validator on `register-example.csv` at the repo root, where the companion files sit beside it, and all 11 checks run.

Or run both demo commands in one go:

```bash
sh examples/demo.sh
```

It prints `Demo OK: clean register passes, broken register fails loudly.` and exits 0.

### The 11 checks

1. **Owner** — every non-Retired agent has a named owner. Blank, "Unassigned", or a similar stand-in is a FAIL.
2. **Kill switch present** — every non-Retired agent names a kill-switch method.
3. **Kill switch tested** — every Active agent has a test date within 90 days; blank, stale, or future is a FAIL.
4. **Review current** — every Active agent has `Last reviewed` and `Next review due`, both within the 90-day cycle.
5. **Irreversible action gated** — any agent whose Irreversible actions is Yes (or any other value other than No, None or blank) must have a non-blank Approval gate.
6. **Tier valid** — Autonomy tier is one of T0 / T1 / T2 / T3.
7. **Identity sound** — Agent ID present and unique, Agent name present.
8. **Permission matrix covers T2/T3** — every non-Retired T2 / T3 agent has at least one matrix row; every matrix row names an Agent ID that exists in the register.
9. **Kill-switch log agrees** — every Active agent's `Kill switch last tested` matches the log's latest Pass entry; every Fail log row has a follow-up.
10. **Dates parse** — any date cell that is present but not a valid YYYY-MM-DD date is a FAIL.
11. **No unfinished entries or real names** — the register is scanned for unfinished markers and for real names, email addresses, phone numbers and URLs. Any hit is a FAIL.

*Note: check 11 is shown shortened above — the validator's own name for it contains words this pack bans in shipped files, so the README uses the short form. The check itself is unchanged.*

### Flags and exit codes

```
python3 register-check register.csv [--json] [--as-of YYYY-MM-DD]
```

- `--json` — machine-readable output: `{"verdict": "PASS", "file": "register-example.csv", "as_of": "2026-12-06", "failures": [], "checks_run": 11, "checks_skipped": []}`. Valid JSON on every run.
- `--as-of YYYY-MM-DD` — the date "overdue" is judged against. Default: today. The example files use November 2026 dates, judged as of 2026-12-06 — so the quickstart pins `--as-of 2026-12-06` for the demo files. Your own register needs no flag: it is judged against today.
- `--help` — the full usage, including the four tier definitions. `--version` — prints the version (`register-check 1.0.0`).
| Exit code | Meaning |
|---|---|
| 0 | All checks pass |
| 1 | Governance failures found, each named by Agent ID and row |
| 2 | Usage / input error (missing file, unparseable CSV, wrong headers, unknown flag, invalid `--as-of` date) |

### The validator's own tests

```bash
python3 -m unittest discover -s tests
```

```
............................................................
----------------------------------------------------------------------
Ran 60 tests

OK
```

60 tests, all passing, including one broken fixture per check (no owner, kill switch never tested, review overdue, irreversible action with no gate, invalid tier, duplicate ID, dangling permission row, log/register date mismatch, failed test with no follow-up, bad date), plus the clean register passing and the usage-error cases exiting 2.

## The quarterly review — 30 minutes

Do this once a quarter, in order. The full routine is in `quarterly-review.md`.

1. **Run the validator and clear every FAIL — 10 minutes.** Fix each failure it names, then run it again until it prints PASS. If the register cannot pass, it is not a register yet; it is a list of guesses.
2. **Re-test any kill switch not tested in 90 days — 10 minutes.** Stop the agent the way the register says, time how long it takes, and log the result. If a test fails, write the follow-up in the same row before you move on. Then update the register's `Kill switch last tested` date to the log's latest Pass, so the two files agree.
3. **Re-confirm owners and tiers — 5 minutes.** Is the owner still the right person? Did any agent quietly gain a new system, a new permission, or a new irreversible action? A T1 agent that started sending messages on its own is not a T1 agent any more.
4. **Retire or pause what nobody uses, and set the next review — 5 minutes.** Retired agents stay in the register for history — they are exempt from the review and kill-switch checks, but they keep their owner and their kill-switch method on record. Set every Active agent's `Next review due` to +90 days, and book the next quarterly review.

A register goes stale the week after it is written. The 90-day cycle is the pack's rule, not an industry standard — but a cycle nobody books is no cycle at all.

## FAQ

**Is there a free AI agent register template in Excel?**
Yes — this one. `register.xlsx` is free, MIT licensed, no sign-up, with a live Dashboard, tier/status dropdowns, overdue and stale flags, a permission matrix, a kill-switch log and a worked fictional example.

**What is an AI agent register?**
One list of every AI agent running in your team or organisation: what it does, who owns it, what it can touch, what it may do without asking, and how it is stopped. One row per agent, one named owner, one autonomy tier, one kill-switch method per row. No ownerless agents, no tierless agents, no unkillable agents.

**Why do I need one?**
Because agents multiply faster than anyone tracks them. Gartner expects the average global Fortune 500 enterprise to run more than 150,000 AI agents by 2028, up from fewer than 15 in 2025 — and only 13% of IT application leaders surveyed strongly agreed they had the right governance in place (Gartner, April 2026). Gartner also expects 40% of enterprises to demote or decommission autonomous agents by 2027 because of governance gaps (Gartner, May 2026). A register is the first step: you cannot govern what you have not counted.

**What are the autonomy tiers?**
T0 Observe only, T1 Draft only, T2 Act with approval, T3 Act within guardrails — defined in full above. The tier is the single most important cell in the register: it decides what the agent is allowed to do without a human in the loop. If you are unsure between two tiers, pick the lower one.

**How often do I review an agent?**
At least every 90 days — and re-test its kill switch at least every 90 days too. That cycle is the pack's rule, not an industry standard. The validator enforces it, the workbook flags it, and the quarterly review routine is built around it.

**Do I have to install anything?**
No. The templates are files — Markdown, CSV and one `.xlsx`. Only the validator needs Python 3, and it uses the standard library only: no packages, no virtual environment, nothing to install.

**Does the validator read the .xlsx?**
No. It reads the CSV twin, which is the machine source of truth; the `.xlsx` is for humans. Keep the two in step: if you edit the workbook, export or copy the same rows into the CSV before you validate. The example CSV and the workbook carry the same rows, so the example validates cleanly.

**Why does the quickstart pin --as-of 2026-12-06?**
The example dates are November 2026, judged as of 2026-12-06. The validator judges "overdue" against today by default, so if you run the example months later without the flag, the example agents look overdue and the demo fails. Pinning `--as-of 2026-12-06` keeps the demo true forever. Your own register needs no flag. The workbook's flags work the same way against today's date, so the example rows in `register.xlsx` will start showing OVERDUE / STALE after 2027-02-18 (Stock Watcher first, on 2027-02-19) — re-date the example or clear it and add your own agents.

**What if my register has no permission matrix or kill-switch log yet?**
The validator skips checks 8 and 9 and says so in its output — it never silently passes them. Add the companion files beside the register and the checks run. A register with no kill-switch log is a register whose kill switches have never been tested anywhere; the log is the proof.

**What happens if a kill-switch test fails?**
Log it as a Fail with the follow-up in the same row — what went wrong and what happens next — then fix it and re-test. A failed test with no follow-up is a validator FAIL. The example shows one: Stock Watcher's kill switch failed on 2026-11-10, the follow-up was recorded, the scheduled-report job was fixed, and the re-test passed on 2026-11-20.

**What about Retired agents?**
Keep them in the register for history, with their owner and kill-switch method on record. They are exempt from the review and kill-switch checks, and the validator says so instead of silently skipping them. Paused agents are different: they must still have an owner and a kill switch, and are exempt only from the review-freshness checks.

**Can I use this in Excel and Google Sheets?**
Yes. The workbook opens in Excel, LibreOffice Calc and Google Sheets, with no macros and no VBA. The Markdown and CSV versions work anywhere — the CSVs open in Google Sheets and in any tool that reads CSV.

**Is the example data real?**
No. All names, companies, dates and figures in this example are fictional, created only to show how the template works. Project Lantern is the rollout of customer-service and stock agents at Fernwood Home & Garden, a made-up regional home-goods retailer. The people — Amara Osei, Jonas Lindqvist, Sofia Marchetti, Daniel Reyes — are invented for this pack. Replace the example rows with your own agents.

**Do I have to run the validator?**
No. It proves the register is governed; it is not part of using the templates. Run it if you change a template and want to check nothing broke — or run it every quarter as step 1 of the review.

**Can I use the templates for a client project?**
Yes. The pack is MIT licensed. There is no paid version and nothing is held back — everything in the repo is the whole product.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Example agents show OVERDUE / STALE in the workbook | The workbook flags judge against today; the example dates are November 2026, so flags start appearing after 2027-02-18. Re-date the example or clear it and add your own agents. For the validator, pin `--as-of 2026-12-06` for the demo files. |
| Validator says a check was skipped | `permission-matrix.csv` or `kill-switch-log.csv` is not beside the register CSV. Put the companion files in the same folder and both checks run. |
| Flags do not update in Excel | You typed over a formula column (O/P on Register). Re-download the workbook and copy typed columns A–N across. |
| Exit code 2 | Usage or input error: missing file, wrong headers, unknown flag, or a date that is not `YYYY-MM-DD`. The output names which. |
| A Retired agent fails a freshness check | It should not — Retired agents are exempt. Check its Status cell says exactly `Retired` (use the dropdown). |

## What this pack does NOT do

- No agent framework, no agent code, no MCP server, no runtime. This is a register for agents that already exist elsewhere. It does not run, build, or deploy an agent.
- No policy-writing guide, no AI policy template, no risk assessment. This is a register, not a policy library.
- No auto-discovery or scanning of agents. The validator checks a register a human filled in; it does not scan a network, cloud account, or codebase to find agents.
- No web dashboard, web UI or database, and no Google Sheets / Notion / Jira integration. The Excel Dashboard sheet is the reporting view. Files only: Markdown, CSV and `.xlsx`. No macros, no VBA.
- No second example rollout and no industry variants. One fictional rollout, done properly, across all templates.
- No gated content, no email capture, no "premium" version.

## How this differs from nearby templates

Most templates stop at the spreadsheet. The closest thing out there is AI Policy Tracker v7 — a real spreadsheet-and-documents pack with a 13-column registry and a permission matrix — but you hand over your email for a link that expires in 7 days, there's no validator to check your register, and you can't fork it. EPC Group's is a bare CSV: no formulas, no dropdowns, no flags, no permission matrix, no review routine. This pack is the other half of the job: the register, plus a validator that checks it, a kill-switch log that proves the kill switches were actually tested, and a 30-minute review that keeps it current. Free, no email, fork it and use it.

## More from this series

- [RAID log template](https://github.com/toukirtasnim/raid-log-template) — risks, assumptions, issues and dependencies with a live RAG dashboard
- [RACI matrix template](https://github.com/toukirtasnim/raci-matrix-template) — exactly one Accountable per task, checked by a validator
- [Decision log template](https://github.com/toukirtasnim/decision-log-template) — decisions with options, rationale and review dates
- [Stakeholder register template](https://github.com/toukirtasnim/stakeholder-register-template) — who to engage, how, and how often
- [Cutover checklist validator](https://github.com/toukirtasnim/cutover-checklist-validator) — GO / CONDITIONAL / NO-GO verdict for your go-live plan

## License

MIT. See `LICENSE`.
