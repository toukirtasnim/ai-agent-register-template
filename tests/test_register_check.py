#!/usr/bin/env python3
"""Tests for register_check.py (stdlib unittest only).

Every test invokes the `register-check` wrapper via sys.executable — never
by executing it directly, and never asserting it is executable (the push
loses the exec bit; Day 3 lesson). Fixtures are built in temp dirs: one
deliberately broken register per validator check, plus the clean example
registers shipped in the repo.

The fixed example date is 2026-12-06 (the SPEC's example window), passed
as --as-of so the suite does not depend on the day it runs.
"""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WRAPPER = REPO / "register-check"
AS_OF = "2026-12-06"

HEADERS = [
    "Agent ID", "Agent name", "Owner", "Business purpose", "Autonomy tier",
    "Data it can access", "Systems / tools it can act on",
    "Irreversible actions", "Approval gate", "Kill switch (how to stop it)",
    "Kill switch last tested", "Last reviewed", "Next review due", "Status",
]
MATRIX_HEADERS = [
    "Agent ID", "System / tool", "Permission", "Scope / limits",
    "Irreversible?", "Approval required?", "Approved by", "Date approved",
]
LOG_HEADERS = [
    "Test ID", "Agent ID", "Date tested", "Tested by", "Method used",
    "Result", "Time to stop", "Notes / follow-up",
]


def agent(aid="A-01", name="Lantern Helper", owner="Amara Osei",
          purpose="Answers customer questions; drafts replies for a human to send",
          tier="T1", data="Customer messages (read only)",
          systems="Helpdesk inbox", irreversible="No",
          gate="Amara Osei sends every reply",
          kill_switch="Disable the agent in the helpdesk settings",
          ks_date="2026-11-25", last="2026-11-25", due="2027-02-23",
          status="Active"):
    return [aid, name, owner, purpose, tier, data, systems, irreversible,
            gate, kill_switch, ks_date, last, due, status]


def run_validator(*args, cwd=None):
    """Run the wrapper via sys.executable; return the CompletedProcess."""
    cmd = [sys.executable, str(WRAPPER), *[str(a) for a in args]]
    return subprocess.run(cmd, capture_output=True, text=True,
                          cwd=cwd or REPO, timeout=60)


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        writer.writerows(rows)


def matching_companions(directory, rows):
    """Write permission-matrix.csv + kill-switch-log.csv that agree with
    the given register rows, so checks 8/9 pass unless a test mutates them."""
    matrix = []
    log = []
    for row in rows:
        aid, tier, status = row[0], row[4], row[13]
        ks_date = row[10]
        if tier in ("T2", "T3"):
            matrix.append([aid, "Orders system", "Read",
                           "Read order history", "No", "No", row[2], "2026-11-25"])
        if status == "Active" and ks_date:
            log.append(["KS-" + aid[2:], aid, ks_date, row[2],
                        row[9], "Pass", "2 minutes", "Stopped cleanly."])
    write_csv(Path(directory) / "permission-matrix.csv", MATRIX_HEADERS, matrix)
    write_csv(Path(directory) / "kill-switch-log.csv", LOG_HEADERS, log)


class ValidatorTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="register-check-test-")
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def register(self, rows, name="register.csv", companions=False):
        path = self.dir / name
        write_csv(path, HEADERS, rows)
        if companions:
            matching_companions(self.dir, rows)
        return path

    def check(self, *args, **kwargs):
        return run_validator(*args, **kwargs)


class ShippedExampleTests(unittest.TestCase):
    """The shipped example registers behave exactly as the SPEC requires."""

    def test_clean_example_passes(self):
        proc = run_validator("--as-of", AS_OF, "examples/register-example.csv")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)
        self.assertIn("9 checks run", proc.stdout)
        self.assertIn("skipped", proc.stdout)

    def test_clean_example_json_is_valid(self):
        proc = run_validator("--json", "--as-of", AS_OF,
                             "examples/register-example.csv")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["failures"], [])
        self.assertEqual(data["checks_run"], 9)
        self.assertEqual(len(data["checks_skipped"]), 2)

    def test_broken_example_fails_with_exactly_4(self):
        proc = run_validator("--as-of", AS_OF, "examples/broken-register.csv")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        lines = [ln for ln in proc.stdout.splitlines() if " row " in ln]
        self.assertEqual(len(lines), 4, proc.stdout)
        for aid in ("A-01", "A-02", "A-03", "A-04"):
            self.assertTrue(any(ln.startswith(aid + " row ") for ln in lines),
                            f"no failure for {aid}:\n{proc.stdout}")
        self.assertIn("Owner is blank", proc.stdout)
        self.assertIn("never tested", proc.stdout)
        self.assertIn("127 days ago", proc.stdout)
        self.assertIn('Irreversible actions "Yes" but Approval gate is blank',
                      proc.stdout)

    def test_broken_example_json(self):
        proc = run_validator("--json", "--as-of", AS_OF,
                             "examples/broken-register.csv")
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["verdict"], "FAIL")
        self.assertEqual(len(data["failures"]), 4)
        for failure in data["failures"]:
            for key in ("check", "check_name", "agent_id", "row",
                        "problem", "fix"):
                self.assertIn(key, failure)
        self.assertEqual(sorted(f["check"] for f in data["failures"]),
                         [1, 3, 4, 5])

    def test_repo_root_example_passes_all_11_checks(self):
        proc = run_validator("--as-of", AS_OF, "register-example.csv")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("11 checks run", proc.stdout)

    def test_blank_register_passes(self):
        proc = run_validator("--as-of", AS_OF, "register.csv")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_wrapper_help_and_version(self):
        proc = run_validator("--help")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("T0", proc.stdout)
        proc = run_validator("--version")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("1.0.0", proc.stdout)

    def test_demo_sh(self):
        proc = subprocess.run(["sh", "examples/demo.sh"], capture_output=True,
                              text=True, cwd=REPO, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Demo OK", proc.stdout)


class UsageErrorTests(ValidatorTestCase):
    """Exit code 2: missing file, bad input, bad flags."""

    def test_missing_file(self):
        proc = self.check("--as-of", AS_OF, self.dir / "no-such-file.csv")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("file not found", proc.stderr)

    def test_empty_file(self):
        path = self.dir / "empty.csv"
        path.write_text("", encoding="utf-8")
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("empty file", proc.stderr)

    def test_wrong_headers(self):
        path = self.dir / "wrong.csv"
        path.write_text("ID,Name\nA-01,Lantern Helper\n", encoding="utf-8")
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("header is", proc.stderr)

    def test_ragged_row(self):
        path = self.register([agent()[:10]])  # only 10 of 14 columns
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("columns", proc.stderr)

    def test_bad_as_of(self):
        proc = self.check("--as-of", "2026-13-40",
                          REPO / "examples/register-example.csv")
        self.assertEqual(proc.returncode, 2)

    def test_unknown_flag(self):
        proc = self.check("--frobnicate",
                          REPO / "examples/register-example.csv")
        self.assertEqual(proc.returncode, 2)

    def test_no_arguments(self):
        proc = run_validator()
        self.assertEqual(proc.returncode, 2)

    def test_companion_wrong_headers_is_usage_error(self):
        path = self.register([agent()], companions=False)
        (self.dir / "permission-matrix.csv").write_text(
            "Agent ID,System\nA-01,Helpdesk inbox\n", encoding="utf-8")
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("header is", proc.stderr)


class CheckTests(ValidatorTestCase):
    """One broken register per validator check."""

    def run_rows(self, rows, companions=False):
        path = self.register(rows, companions=companions)
        self._last_path = path
        return self.check("--as-of", AS_OF, path)

    def failures_json(self, path):
        proc = self.check("--json", "--as-of", AS_OF, path)
        return json.loads(proc.stdout)["failures"]

    # -- Check 1: Owner --
    def test_check01_owner_blank(self):
        proc = self.run_rows([agent(owner="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("A-01 row 2 — Owner is blank —", proc.stdout)

    def test_check01_owner_placeholders(self):
        for placeholder in ("TBD", "Unassigned", "TBC", "tbd"):
            with self.subTest(placeholder=placeholder):
                proc = self.run_rows([agent(owner=placeholder)])
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertIn("Owner is", proc.stdout)

    def test_check01_retired_agent_exempt(self):
        proc = self.run_rows([agent(owner="", kill_switch="",
                                    ks_date="", last="", due="",
                                    status="Retired")])
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Check 2: Kill switch present --
    def test_check02_kill_switch_blank(self):
        proc = self.run_rows([agent(kill_switch="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Kill switch (how to stop it) is blank", proc.stdout)

    # -- Check 3: Kill switch tested --
    def test_check03_never_tested(self):
        proc = self.run_rows([agent(ks_date="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("never tested", proc.stdout)

    def test_check03_stale_91_days(self):
        proc = self.run_rows([agent(ks_date="2026-09-06")])  # 91 days before as-of
        self.assertEqual(proc.returncode, 1)
        self.assertIn("91 days ago", proc.stdout)

    def test_check03_exactly_90_days_passes(self):
        proc = self.run_rows([agent(ks_date="2026-09-07",
                                    last="2026-09-07")])  # exactly 90 days
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_check03_future_date(self):
        proc = self.run_rows([agent(ks_date="2027-01-01")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("in the future", proc.stdout)

    # -- Check 4: Review current --
    def test_check04_last_reviewed_stale(self):
        proc = self.run_rows([agent(last="2026-08-01", due="2027-02-23")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("127 days ago", proc.stdout)

    def test_check04_next_review_due_passed(self):
        proc = self.run_rows([agent(last="2026-11-25", due="2026-12-01")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("has passed", proc.stdout)

    def test_check04_blank_review_dates(self):
        proc = self.run_rows([agent(last="", due="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Last reviewed and Next review due are blank", proc.stdout)

    def test_check04_exactly_90_days_passes(self):
        proc = self.run_rows([agent(last="2026-09-07", ks_date="2026-09-07",
                                    due="2027-02-23")])
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Check 5: Irreversible action gated --
    def test_check05_irreversible_no_gate(self):
        proc = self.run_rows([agent(irreversible="Yes", gate="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Irreversible actions "Yes" but Approval gate is blank',
                      proc.stdout)

    def test_check05_irreversible_gate_none(self):
        proc = self.run_rows([agent(irreversible="Yes", gate="None")])
        self.assertEqual(proc.returncode, 1)

    def test_check05_free_text_irreversible_no_gate(self):
        proc = self.run_rows([agent(irreversible="Refunds a customer", gate="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Irreversible actions "Refunds a customer"', proc.stdout)

    def test_check05_no_irreversible_passes(self):
        proc = self.run_rows([agent(irreversible="No", gate="")])
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Check 6: Tier valid --
    def test_check06_invalid_tier(self):
        for tier in ("T4", "", "t1", "Tier 2"):
            with self.subTest(tier=tier):
                proc = self.run_rows([agent(tier=tier)])
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertIn("Autonomy tier", proc.stdout)

    def test_check06_all_four_tiers_pass(self):
        rows = [agent(aid=f"A-0{i}", tier=t) for i, t in
                enumerate(("T0", "T1", "T2", "T3"), start=1)]
        proc = self.run_rows(rows)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Check 7: Identity sound --
    def test_check07_duplicate_id(self):
        proc = self.run_rows([agent(aid="A-01"), agent(aid="A-01", name="Other")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Agent ID "A-01" is duplicated (first used on row 2)',
                      proc.stdout)

    def test_check07_blank_id(self):
        proc = self.run_rows([agent(aid="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Agent ID is blank", proc.stdout)

    def test_check07_blank_name(self):
        proc = self.run_rows([agent(name="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Agent name is blank", proc.stdout)

    # -- Check 8: Permission matrix --
    def test_check08_t2_without_matrix_row(self):
        # The matrix file exists (so the check runs) but has no row for A-01.
        rows = [agent(tier="T2", irreversible="Yes",
                      gate="Sofia Marchetti approves each refund")]
        path = self.register(rows, companions=False)
        write_csv(self.dir / "permission-matrix.csv", MATRIX_HEADERS, [])
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Tier T2 agent has no row in permission-matrix.csv",
                      proc.stdout)

    def test_check08_t2_with_matrix_row_passes(self):
        rows = [agent(tier="T2", irreversible="Yes",
                      gate="Sofia Marchetti approves each refund")]
        proc = self.run_rows(rows, companions=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_check08_dangling_matrix_row(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "permission-matrix.csv", MATRIX_HEADERS,
                  [["A-99", "Orders system", "Read", "Read orders",
                    "No", "No", "Amara Osei", "2026-11-25"]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Agent ID "A-99" does not exist in the register',
                      proc.stdout)
        self.assertIn("permission-matrix.csv A-99 row 2", proc.stdout)

    def test_check08_skipped_when_absent(self):
        path = self.register([agent(tier="T2", irreversible="Yes",
                                    gate="Sofia Marchetti approves each refund")])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("permission-matrix.csv not found beside the register",
                      proc.stdout)

    def test_check08_retired_t2_exempt(self):
        rows = [agent(tier="T2", status="Retired", ks_date="", last="",
                      due="")]
        proc = self.run_rows(rows, companions=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Check 9: Kill-switch log --
    def test_check09_log_mismatch(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-10-02", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Register says tested 2026-11-25, log says 2026-10-02",
                      proc.stdout)

    def test_check09_no_pass_entry(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS, [])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("has no Pass entry for this agent", proc.stdout)

    def test_check09_fail_row_no_followup(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."],
                   ["KS-02", "A-01", "2026-11-20", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Fail",
                    "12 minutes", ""]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Failed kill-switch test has no follow-up", proc.stdout)
        self.assertIn("kill-switch-log.csv A-01 row 3", proc.stdout)

    def test_check09_fail_row_with_followup_passes(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-11-10", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Fail",
                    "12 minutes", "Follow-up: check the job and re-test."],
                   ["KS-02", "A-01", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Re-test passed."]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_check09_latest_pass_wins(self):
        # Register matches the newest Pass, not the older one.
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-11-01", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."],
                   ["KS-02", "A-01", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_check09_dangling_log_row(self):
        path = self.register([agent()], companions=True)
        write_csv(self.dir / "kill-switch-log.csv", LOG_HEADERS,
                  [["KS-01", "A-01", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."],
                   ["KS-02", "A-99", "2026-11-25", "Amara Osei",
                    "Disable the agent in the helpdesk settings", "Pass",
                    "2 minutes", "Stopped cleanly."]])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Agent ID "A-99" does not exist in the register',
                      proc.stdout)

    def test_check09_skipped_when_absent(self):
        path = self.register([agent()])
        proc = self.check("--as-of", AS_OF, path)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("kill-switch-log.csv not found beside the register",
                      proc.stdout)

    # -- Check 10: Dates parse --
    def test_check10_bad_dates(self):
        for bad in ("2026-13-40", "25/11/2026", "2026-02-30", "Nov 25 2026"):
            with self.subTest(bad=bad):
                proc = self.run_rows([agent(ks_date=bad)])
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertIn(f'Kill switch last tested "{bad}" is not a valid YYYY-MM-DD date',
                              proc.stdout)

    def test_check10_bad_date_is_exit_1_not_2(self):
        proc = self.run_rows([agent(due="not-a-date")])
        self.assertEqual(proc.returncode, 1)
        self.assertNotEqual(proc.returncode, 2)

    # -- Check 11: No TODO / placeholder / real names --
    def test_check11_banned_words(self):
        for word in ("TODO", "FIXME", "lorem", "TBD", "placeholder", "[insert"):
            with self.subTest(word=word):
                proc = self.run_rows([agent(purpose=f"Handle {word} items")])
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertIn(word, proc.stdout)

    def test_check11_blocklist_name(self):
        proc = self.run_rows([agent(owner="Toukir Tasnim")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn('blocklisted name "Toukir"', proc.stdout)

    def test_check11_email_pattern(self):
        proc = self.run_rows([agent(purpose="Contact ops@example.com for help")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("email address pattern", proc.stdout)

    def test_check11_url_pattern(self):
        proc = self.run_rows([agent(purpose="See https://example.com/docs")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("URL pattern", proc.stdout)

    # -- Status exemptions --
    def test_paused_agent_exempt_from_freshness(self):
        proc = self.run_rows([agent(status="Paused", ks_date="2026-08-01",
                                    last="2026-08-01", due="2026-09-01")])
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_paused_agent_without_owner_fails(self):
        proc = self.run_rows([agent(status="Paused", owner="")])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Owner is blank", proc.stdout)

    def test_retired_agent_with_blank_dates_passes(self):
        proc = self.run_rows([agent(status="Retired", ks_date="", last="",
                                    due="")])
        self.assertEqual(proc.returncode, 0, proc.stdout)

    # -- Output format --
    def test_failure_format_names_agent_row_problem_fix(self):
        proc = self.run_rows([agent(owner="")])
        line = [ln for ln in proc.stdout.splitlines() if " row " in ln][0]
        parts = line.split(" — ", 2)
        self.assertEqual(len(parts), 3, line)
        self.assertTrue(parts[0].startswith("A-01 row 2"))

    def test_json_failures_carry_all_keys(self):
        path = self.register([agent(owner=""), agent(aid="A-02", ks_date="")])
        failures = self.failures_json(path)
        self.assertEqual(len(failures), 2)
        for failure in failures:
            for key in ("check", "check_name", "agent_id", "row",
                        "problem", "fix"):
                self.assertIn(key, failure)


if __name__ == "__main__":
    unittest.main()
