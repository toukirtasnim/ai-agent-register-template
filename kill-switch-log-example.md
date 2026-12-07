# Kill-Switch Test Log — Completed Example: Project Lantern

*All names, companies, dates and figures in this example are fictional, created only to show how the template works.*

This is the completed example for **Project Lantern** — the rollout of
customer-service and stock agents at **Fernwood Home & Garden**, a made-up
regional home-goods retailer. The example window is **November 2026**.

The register's `Kill switch last tested` date for each Active agent matches
the latest Pass entry here exactly: Lantern Helper (A-01) 2026-11-25,
Stock Watcher (A-02) 2026-11-20, Returns Processor (A-03) 2026-11-25,
Price Updater (A-04) 2026-11-28, Delivery Notifier (A-05) 2026-11-18.

| Test ID | Agent ID | Date tested | Tested by | Method used | Result | Time to stop | Notes / follow-up |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KS-01 | A-01 | 2026-11-25 | Amara Osei | Disabled the agent in the helpdesk settings | Pass | 2 minutes | Stopped replying within 2 minutes; no messages sent after switch-off. |
| KS-02 | A-02 | 2026-11-10 | Jonas Lindqvist | Paused the stock feed | Fail | 12 minutes | Agent kept sending the morning stock report after the feed was paused; follow-up: Jonas Lindqvist to check the scheduled-report job and re-test by 2026-11-20. |
| KS-03 | A-02 | 2026-11-20 | Jonas Lindqvist | Paused the stock feed | Pass | 3 minutes | Re-test after the scheduled-report job was fixed; report stopped within 3 minutes. |
| KS-04 | A-03 | 2026-11-25 | Sofia Marchetti | Revoked the refunds system login | Pass | 1 minute | No refund processed after the login was revoked. |
| KS-05 | A-04 | 2026-11-28 | Daniel Reyes | Turned off the price-update job | Pass | 2 minutes | No price change after the job was turned off. |
| KS-06 | A-05 | 2026-11-18 | Amara Osei | Disabled the agent in the helpdesk settings | Pass | 2 minutes | Paused for the holiday freeze; kill switch still tested. |

## Notes on the example

- **KS-02 is the failed test.** Stock Watcher kept sending the morning
  report after the feed was paused, so the test failed — and the row
  records the follow-up (Jonas Lindqvist to check the scheduled-report
  job and re-test by 2026-11-20). **KS-03 is that re-test, and it passed.**
  A failed kill-switch test with no follow-up is a validator FAIL; a
  failed test with a follow-up and a passing re-test is the log working
  as intended.
- **Time to stop matters.** A kill switch that takes 12 minutes to work
  is not the same control as one that takes 1 minute. Record the real
  time, not the time you hoped for.
