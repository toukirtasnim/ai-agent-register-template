#!/usr/bin/env python3
"""register-check — validator for an AI agent register (CSV twin).

Reads the CSV twin of the register (the machine source of truth; the .xlsx
is for humans) and proves the register is governed, not just filled in.

Usage:
    register-check register.csv [--json] [--as-of YYYY-MM-DD]

Exit codes: 0 = all checks pass; 1 = governance failures found, each named
by Agent ID + row + exact problem + exact fix; 2 = usage / input error
(missing file, unparseable CSV, wrong headers, unknown flag, invalid
--as-of date).

Checks (see SPEC.md for the full definitions):
  1  Owner — every non-Retired agent has a named owner
  2  Kill switch present — every non-Retired agent names a kill-switch method
  3  Kill switch tested — every Active agent has a test date within 90 days
  4  Review current — every Active agent has review dates within 90 days
  5  Irreversible action gated — an irreversible action needs an approval gate
  6  Tier valid — Autonomy tier is one of T0 / T1 / T2 / T3
  7  Identity sound — Agent ID present and unique, Agent name present
  8  Permission matrix covers T2/T3 — every T2/T3 agent has a matrix row
  9  Kill-switch log agrees — register test dates match the log's latest Pass
  10 Dates parse — every present date cell is a valid YYYY-MM-DD date
  11 No TODO / placeholder / real names — banned-word and blocklist scan

Autonomy tiers (defined identically in the README, the register, the
"How to use" sheet, and this validator):
  T0 — Observe only. Reads and reports. Takes no action, sends nothing,
       changes nothing.
  T1 — Draft only. Drafts replies, summaries, or proposals. A named human
       sends, approves, or files every output.
  T2 — Act with approval. Acts only after a named human approves each
       irreversible step. No approval, no action.
  T3 — Act within guardrails. Acts autonomously inside the listed limits
       (systems, data, spend/rate caps, hours). A named human reviews a
       sample afterwards, and any action outside the limits needs approval
       first. T3 is never "act without limits".

The 90-day review / kill-switch cycle is the pack's rule, not an industry
standard. Retired agents are kept for history and are exempt from the
review / kill-switch checks (checks 1-4); Paused agents must still have an
owner and a kill switch, but are exempt from the review / kill-switch
freshness checks (checks 3-4).

Standard library only — nothing to install.
"""

import argparse
import csv
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

VERSION = "1.0.0"

REGISTER_HEADERS = [
    "Agent ID", "Agent name", "Owner", "Business purpose", "Autonomy tier",
    "Data it can access", "Systems / tools it can act on",
    "Irreversible actions", "Approval gate", "Kill switch (how to stop it)",
    "Kill switch last tested", "Last reviewed", "Next review due", "Status",
]

PERMISSION_HEADERS = [
    "Agent ID", "System / tool", "Permission", "Scope / limits",
    "Irreversible?", "Approval required?", "Approved by", "Date approved",
]

LOG_HEADERS = [
    "Test ID", "Agent ID", "Date tested", "Tested by", "Method used",
    "Result", "Time to stop", "Notes / follow-up",
]

TIERS = {
    "T0": "Observe only — reads and reports; takes no action, sends nothing, changes nothing.",
    "T1": "Draft only — drafts replies, summaries, or proposals; a named human sends, approves, or files every output.",
    "T2": "Act with approval — acts only after a named human approves each irreversible step; no approval, no action.",
    "T3": "Act within guardrails — acts autonomously inside the listed limits; a named human reviews a sample afterwards, and any action outside the limits needs approval first.",
}

STATUSES = ["Proposed", "Active", "Paused", "Retired"]
REVIEW_WINDOW_DAYS = 90

# Check 1: owner placeholders that mean "nobody owns this agent".
OWNER_PLACEHOLDERS = {"", "tbd", "unassigned", "tbc"}

# Check 11: banned words (case-insensitive) in the register CSV.
BANNED_WORDS = ["TODO", "FIXME", "lorem", "TBD", "placeholder", "[insert"]
# Check 11: sanitisation blocklist — real names / employers that must never
# appear in a shipped register. These strings live here as the enforcement
# mechanism itself, same as the pack-level validator's blocklist.
BLOCKLIST = ["Grameenphone", "Toukir", "toukirtasnim", "Miaki", "Algorizin", "CUET"]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"https?://|www\.")
PHONE_RE = re.compile(r"\+\d[\d\s\-]{8,}|\b\d{3}[- ]\d{3}[- ]\d{4}\b")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

CHECK_NAMES = {
    1: "Owner",
    2: "Kill switch present",
    3: "Kill switch tested",
    4: "Review current",
    5: "Irreversible action gated",
    6: "Tier valid",
    7: "Identity sound",
    8: "Permission matrix covers T2/T3",
    9: "Kill-switch log agrees",
    10: "Dates parse",
    11: "No TODO / placeholder / real names",
}


class UsageError(Exception):
    """Input / usage error — exit code 2."""


def parse_date(text):
    """Strict YYYY-MM-DD date, or None if the text is not a valid date."""
    text = (text or "").strip()
    if not DATE_RE.match(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def read_csv_rows(path):
    """Return (header, [(row_number, row_dict), ...]) for a CSV file.

    Leading '# ...' comment lines (the fictional-example disclaimer) are
    skipped before parsing. Row numbers are the file's line numbers, so a
    failure for the third data row of a file with a header on line 2 is
    reported as row 4. Raises UsageError on a missing file, an undecodable
    file, a missing header, wrong headers, or a ragged data row.
    """
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise UsageError(f"file not found: {path}")
    except (UnicodeDecodeError, OSError) as exc:
        raise UsageError(f"cannot read {path}: {exc}")
    lines = text.splitlines()
    skipped = 0
    while lines and lines[0].startswith("#"):
        lines.pop(0)
        skipped += 1
    if not lines:
        raise UsageError(f"{path}: empty file — no header row")
    try:
        rows = list(csv.reader(lines))
    except csv.Error as exc:
        raise UsageError(f"{path}: unparseable CSV ({exc})")
    if not rows or not any(c.strip() for c in rows[0]):
        raise UsageError(f"{path}: empty file — no header row")
    return rows, skipped


def load_register(path):
    """Load and header-check a register CSV. Returns (header, data_rows).

    data_rows is a list of (row_number, dict) with one entry per non-blank
    data row. Blank lines are skipped.
    """
    rows, skipped = read_csv_rows(path)
    header = rows[0]
    if header != REGISTER_HEADERS:
        raise UsageError(
            f"{path}: header is {header}, expected {REGISTER_HEADERS}")
    data = []
    for i, row in enumerate(rows[1:], start=2 + skipped):
        if len(row) != len(REGISTER_HEADERS):
            raise UsageError(
                f"{path} row {i}: has {len(row)} columns, "
                f"expected {len(REGISTER_HEADERS)}")
        if all(c.strip() == "" for c in row):
            continue
        data.append((i, dict(zip(REGISTER_HEADERS, row))))
    return data


def load_companion(path, expected_headers, label):
    """Load a companion CSV (permission matrix / kill-switch log).

    Returns a list of (row_number, dict), or None if the file does not
    exist. Raises UsageError on wrong headers or ragged rows.
    """
    if not Path(path).exists():
        return None
    rows, skipped = read_csv_rows(path)
    if rows[0] != expected_headers:
        raise UsageError(
            f"{path}: header is {rows[0]}, expected {expected_headers}")
    data = []
    for i, row in enumerate(rows[1:], start=2 + skipped):
        if len(row) != len(expected_headers):
            raise UsageError(
                f"{path} row {i}: has {len(row)} columns, "
                f"expected {len(expected_headers)}")
        if all(c.strip() == "" for c in row):
            continue
        data.append((i, dict(zip(expected_headers, row))))
    return data


def is_retired(row):
    return (row.get("Status") or "").strip() == "Retired"


def is_active(row):
    return (row.get("Status") or "").strip() == "Active"


def irreversible_present(value):
    """True when the Irreversible actions cell names an irreversible action.

    The shipped templates use Yes / No in this column; any other non-blank
    value that is not "None" is also treated as an irreversible action, so a
    user who types the action itself ("Refunds a customer") is still gated.
    """
    return (value or "").strip().lower() not in ("", "none", "no")


def gate_present(value):
    return (value or "").strip().lower() not in ("", "none")


def check_01_owner(data, failures):
    for row_no, row in data:
        if is_retired(row):
            continue
        owner = (row.get("Owner") or "").strip()
        if owner.lower() in OWNER_PLACEHOLDERS:
            failures.append({
                "check": 1, "check_name": CHECK_NAMES[1],
                "agent_id": row.get("Agent ID") or "(no ID)", "row": row_no,
                "problem": "Owner is blank" if not owner else f'Owner is "{owner}"',
                "fix": "Name one person who owns this agent — an agent with no named owner has nobody to answer for it.",
            })


def check_02_kill_switch_present(data, failures):
    for row_no, row in data:
        if is_retired(row):
            continue
        if not (row.get("Kill switch (how to stop it)") or "").strip():
            failures.append({
                "check": 2, "check_name": CHECK_NAMES[2],
                "agent_id": row.get("Agent ID") or "(no ID)", "row": row_no,
                "problem": "Kill switch (how to stop it) is blank",
                "fix": "Write down exactly how this agent is stopped — the button, the login to revoke, or the job to turn off.",
            })


def check_03_kill_switch_tested(data, as_of, failures):
    for row_no, row in data:
        if not is_active(row):
            continue
        agent = row.get("Agent ID") or "(no ID)"
        raw = (row.get("Kill switch last tested") or "").strip()
        if not raw:
            failures.append({
                "check": 3, "check_name": CHECK_NAMES[3],
                "agent_id": agent, "row": row_no,
                "problem": "Kill switch last tested is blank — never tested",
                "fix": "Test the kill switch now and record the date; an untested kill switch is a guess, not a control.",
            })
            continue
        tested = parse_date(raw)
        if tested is None:
            continue  # check 10 reports the unparseable date
        if tested > as_of:
            failures.append({
                "check": 3, "check_name": CHECK_NAMES[3],
                "agent_id": agent, "row": row_no,
                "problem": f'Kill switch last tested "{raw}" is in the future (as of {as_of.isoformat()})',
                "fix": "Correct the date — a test date after today cannot be real.",
            })
        elif (as_of - tested).days > REVIEW_WINDOW_DAYS:
            failures.append({
                "check": 3, "check_name": CHECK_NAMES[3],
                "agent_id": agent, "row": row_no,
                "problem": f'Kill switch last tested "{raw}" is {(as_of - tested).days} days ago — more than the pack\'s 90-day cycle',
                "fix": "Re-test the kill switch now and record today's date.",
            })


def check_04_review_current(data, as_of, failures):
    for row_no, row in data:
        if not is_active(row):
            continue
        agent = row.get("Agent ID") or "(no ID)"
        last = (row.get("Last reviewed") or "").strip()
        due = (row.get("Next review due") or "").strip()
        if not last or not due:
            missing = []
            if not last:
                missing.append("Last reviewed")
            if not due:
                missing.append("Next review due")
            failures.append({
                "check": 4, "check_name": CHECK_NAMES[4],
                "agent_id": agent, "row": row_no,
                "problem": f"{' and '.join(missing)} {'is' if len(missing) == 1 else 'are'} blank",
                "fix": "Fill in both review dates — an Active agent with no review date is not under review.",
            })
            continue
        last_d = parse_date(last)
        due_d = parse_date(due)
        if last_d is None or due_d is None:
            continue  # check 10 reports the unparseable date
        problems = []
        if (as_of - last_d).days > REVIEW_WINDOW_DAYS:
            problems.append(
                f'Last reviewed "{last}" is {(as_of - last_d).days} days ago — '
                "more than the pack's 90-day cycle")
        if due_d < as_of:
            problems.append(
                f'Next review due "{due}" has passed (as of {as_of.isoformat()})')
        if problems:
            failures.append({
                "check": 4, "check_name": CHECK_NAMES[4],
                "agent_id": agent, "row": row_no,
                "problem": "; ".join(problems),
                "fix": "Review this agent now and set Next review due to +90 days.",
            })


def check_05_irreversible_gated(data, failures):
    for row_no, row in data:
        if not irreversible_present(row.get("Irreversible actions")):
            continue
        agent = row.get("Agent ID") or "(no ID)"
        gate = row.get("Approval gate") or ""
        if not gate_present(gate):
            failures.append({
                "check": 5, "check_name": CHECK_NAMES[5],
                "agent_id": agent, "row": row_no,
                "problem": f'Irreversible actions "{(row.get("Irreversible actions") or "").strip()}" but Approval gate is blank',
                "fix": "Add the approver and the approval step, or change the tier to T1 (Draft only) so the agent cannot act.",
            })


def check_06_tier_valid(data, failures):
    valid = ", ".join(
        f"{t} ({TIERS[t].split(' — ')[0]})" for t in ("T0", "T1", "T2", "T3"))
    for row_no, row in data:
        tier = (row.get("Autonomy tier") or "").strip()
        if tier not in TIERS:
            failures.append({
                "check": 6, "check_name": CHECK_NAMES[6],
                "agent_id": row.get("Agent ID") or "(no ID)", "row": row_no,
                "problem": f'Autonomy tier "{tier}" is not valid' if tier else "Autonomy tier is blank",
                "fix": f"Set the tier to one of {valid}.",
            })


def check_07_identity(data, failures):
    seen = {}
    for row_no, row in data:
        agent = (row.get("Agent ID") or "").strip()
        if not agent:
            failures.append({
                "check": 7, "check_name": CHECK_NAMES[7],
                "agent_id": "(no ID)", "row": row_no,
                "problem": "Agent ID is blank",
                "fix": "Give every agent a unique ID (for example A-07) — the permission matrix and kill-switch log link by it.",
            })
        elif agent in seen:
            failures.append({
                "check": 7, "check_name": CHECK_NAMES[7],
                "agent_id": agent, "row": row_no,
                "problem": f'Agent ID "{agent}" is duplicated (first used on row {seen[agent]})',
                "fix": "Give this agent its own unique ID.",
            })
        else:
            seen[agent] = row_no
        if not (row.get("Agent name") or "").strip():
            failures.append({
                "check": 7, "check_name": CHECK_NAMES[7],
                "agent_id": agent or "(no ID)", "row": row_no,
                "problem": "Agent name is blank",
                "fix": "Give the agent a name — an unnamed agent cannot be found in a review.",
            })


def check_08_permission_matrix(data, matrix, matrix_name, failures):
    if matrix is None:
        return f"{matrix_name} not found beside the register"
    covered = {}
    for row_no, row in matrix:
        agent = (row.get("Agent ID") or "").strip()
        if agent:
            covered.setdefault(agent, []).append(row_no)
    register_ids = {(r.get("Agent ID") or "").strip() for _, r in data}
    for row_no, row in matrix:
        agent = (row.get("Agent ID") or "").strip()
        if agent and agent not in register_ids:
            failures.append({
                "check": 8, "check_name": CHECK_NAMES[8],
                "agent_id": agent, "row": row_no, "file": matrix_name,
                "problem": f'Agent ID "{agent}" does not exist in the register',
                "fix": "Correct the Agent ID, or add the agent to the register first.",
            })
    for row_no, row in data:
        if is_retired(row):
            continue
        tier = (row.get("Autonomy tier") or "").strip()
        agent = (row.get("Agent ID") or "").strip()
        if tier in ("T2", "T3") and agent and agent not in covered:
            failures.append({
                "check": 8, "check_name": CHECK_NAMES[8],
                "agent_id": agent or "(no ID)", "row": row_no,
                "problem": f"Tier {tier} agent has no row in {matrix_name}",
                "fix": f"Add at least one row in {matrix_name} for this agent, naming every system it can act on and who approved it.",
            })
    return None


def check_09_kill_switch_log(data, log, log_name, as_of, failures):
    if log is None:
        return f"{log_name} not found beside the register"
    latest_pass = {}
    for row_no, row in log:
        agent = (row.get("Agent ID") or "").strip()
        result = (row.get("Result") or "").strip()
        raw = (row.get("Date tested") or "").strip()
        tested = parse_date(raw)
        if result == "Pass" and agent and tested is not None:
            if agent not in latest_pass or tested > latest_pass[agent][0]:
                latest_pass[agent] = (tested, row_no)
        if result == "Fail" and not (row.get("Notes / follow-up") or "").strip():
            failures.append({
                "check": 9, "check_name": CHECK_NAMES[9],
                "agent_id": agent or "(no ID)", "row": row_no,
                "file": log_name,
                "problem": "Failed kill-switch test has no follow-up in Notes / follow-up",
                "fix": "Record what went wrong and what happens next — a failed kill-switch test with no follow-up is an open hole.",
            })
    register_ids = {(r.get("Agent ID") or "").strip() for _, r in data}
    for row_no, row in log:
        agent = (row.get("Agent ID") or "").strip()
        if agent and agent not in register_ids:
            failures.append({
                "check": 9, "check_name": CHECK_NAMES[9],
                "agent_id": agent, "row": row_no, "file": log_name,
                "problem": f'Agent ID "{agent}" does not exist in the register',
                "fix": "Correct the Agent ID, or add the agent to the register first.",
            })
    for row_no, row in data:
        if not is_active(row):
            continue
        agent = (row.get("Agent ID") or "").strip()
        raw = (row.get("Kill switch last tested") or "").strip()
        registered = parse_date(raw)
        if registered is None:
            continue  # check 3 (blank) or check 10 (unparseable) reports it
        if agent not in latest_pass:
            failures.append({
                "check": 9, "check_name": CHECK_NAMES[9],
                "agent_id": agent or "(no ID)", "row": row_no,
                "problem": f'Register says kill switch tested {raw}, but {log_name} has no Pass entry for this agent',
                "fix": "Test the kill switch and log a Pass entry, or correct the register date to the log's latest Pass.",
            })
        elif latest_pass[agent][0] != registered:
            failures.append({
                "check": 9, "check_name": CHECK_NAMES[9],
                "agent_id": agent or "(no ID)", "row": row_no,
                "problem": f"Register says tested {raw}, log says {latest_pass[agent][0].isoformat()} — update the register",
                "fix": "Set Kill switch last tested to the log's latest Pass date for this agent.",
            })
    return None


def check_10_dates_parse(data, failures):
    date_cols = ["Kill switch last tested", "Last reviewed", "Next review due"]
    for row_no, row in data:
        for col in date_cols:
            raw = (row.get(col) or "").strip()
            if raw and parse_date(raw) is None:
                failures.append({
                    "check": 10, "check_name": CHECK_NAMES[10],
                    "agent_id": row.get("Agent ID") or "(no ID)", "row": row_no,
                    "problem": f'{col} "{raw}" is not a valid YYYY-MM-DD date',
                    "fix": f"Write {col} as a real date in YYYY-MM-DD form (for example 2026-11-25).",
                })


def check_11_no_placeholders(data, failures):
    for row_no, row in data:
        hits = []
        for col in REGISTER_HEADERS:
            value = row.get(col) or ""
            lowered = value.lower()
            for word in BANNED_WORDS:
                if word.lower() in lowered:
                    hits.append(f'"{word}" in {col}')
            for name in BLOCKLIST:
                if name in value:
                    hits.append(f'blocklisted name "{name}" in {col}')
            if EMAIL_RE.search(value):
                hits.append(f"email address pattern in {col}")
            if URL_RE.search(value):
                hits.append(f"URL pattern in {col}")
            if PHONE_RE.search(value):
                hits.append(f"phone number pattern in {col}")
        if hits:
            failures.append({
                "check": 11, "check_name": CHECK_NAMES[11],
                "agent_id": row.get("Agent ID") or "(no ID)", "row": row_no,
                "problem": "Register contains " + "; ".join(sorted(set(hits))),
                "fix": "Replace the placeholder / real name / contact detail with the agent's real, governed value — or remove the row.",
            })


def companion_path(register_path, stem):
    """Path of the companion file that belongs to this register.

    A register named ``register-example.csv`` pairs with
    ``permission-matrix-example.csv`` / ``kill-switch-log-example.csv``;
    any other register pairs with the plain ``permission-matrix.csv`` /
    ``kill-switch-log.csv`` beside it.
    """
    name = register_path.stem
    suffix = "-example" if name.endswith("-example") else ""
    return register_path.parent / f"{stem}{suffix}.csv"


def validate(register_path, as_of):
    """Run all 11 checks. Returns the result dict.

    Raises UsageError for input errors (exit 2).
    """
    register_path = Path(register_path)
    data = load_register(register_path)
    matrix = load_companion(companion_path(register_path, "permission-matrix"),
                            PERMISSION_HEADERS, "permission matrix")
    log = load_companion(companion_path(register_path, "kill-switch-log"),
                         LOG_HEADERS, "kill-switch log")

    failures = []
    skipped = []
    checks_run = 0

    check_01_owner(data, failures)
    check_02_kill_switch_present(data, failures)
    check_03_kill_switch_tested(data, as_of, failures)
    check_04_review_current(data, as_of, failures)
    check_05_irreversible_gated(data, failures)
    check_06_tier_valid(data, failures)
    check_07_identity(data, failures)
    checks_run += 7

    note = check_08_permission_matrix(data, matrix,
                                      companion_path(register_path, "permission-matrix").name,
                                      failures)
    if note:
        skipped.append(note)
    else:
        checks_run += 1
    note = check_09_kill_switch_log(data, log,
                                    companion_path(register_path, "kill-switch-log").name,
                                    as_of, failures)
    if note:
        skipped.append(note)
    else:
        checks_run += 1

    check_10_dates_parse(data, failures)
    check_11_no_placeholders(data, failures)
    checks_run += 2

    verdict = "PASS" if not failures else "FAIL"
    return {
        "verdict": verdict,
        "file": str(register_path),
        "as_of": as_of.isoformat(),
        "failures": failures,
        "checks_run": checks_run,
        "checks_skipped": skipped,
    }


def format_failure(failure):
    where = failure.get("file", "")
    prefix = f"{where} " if where else ""
    return (f"{prefix}{failure['agent_id']} row {failure['row']} — "
            f"{failure['problem']} — {failure['fix']}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="register-check",
        description="Validate an AI agent register (CSV twin) — "
                    "prove the register is governed, not just filled in.",
        epilog="Autonomy tiers: " + " ".join(
            f"{t}: {TIERS[t]}" for t in ("T0", "T1", "T2", "T3")))
    parser.add_argument("register", help="path to the register CSV "
                        "(register.csv or register-example.csv)")
    parser.add_argument("--json", action="store_true",
                        help="emit machine-readable JSON instead of human output")
    parser.add_argument("--as-of", metavar="YYYY-MM-DD", default=None,
                        help="the date 'overdue' is judged against "
                             "(default: today)")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.as_of is None:
        as_of = date.today()
    else:
        as_of = parse_date(args.as_of)
        if as_of is None:
            parser.error(f"--as-of {args.as_of!r} is not a valid YYYY-MM-DD date")
    try:
        result = validate(args.register, as_of)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["verdict"] == "PASS":
            print(f"PASS — {result['checks_run']} checks run, "
                  f"{len(result['failures'])} failures")
            print("Retired agents are exempt from the review / kill-switch "
                  "checks; Paused agents are exempt from the review / "
                  "kill-switch freshness checks.")
        else:
            for failure in result["failures"]:
                print(format_failure(failure))
            print(f"FAIL — {len(result['failures'])} failure(s), "
                  f"{result['checks_run']} checks run")
        for note in result["checks_skipped"]:
            print(f"Note: check skipped — {note}")
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
