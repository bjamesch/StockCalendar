"""Tracks Erin's cash-saved amount over time so the savings history chart
can use the correct cash level for each date (step jumps when allowance or
other income is added) instead of applying today's total to the whole window.

Changes are recorded automatically when web_edit.py saves a new cash amount.
The history file is seeded on first use with the current cash level backdated
to PROJECT_START_DATE so existing chart dates have a defined baseline."""
import bisect
import json
import logging
from datetime import datetime
from pathlib import Path

STATE_FILE = Path(__file__).resolve().parent / "cash_history.json"
PROJECT_START_DATE = "2026-07-26"


def load_changes():
    if not STATE_FILE.exists():
        return []
    try:
        data = json.loads(STATE_FILE.read_text())
    except (json.JSONDecodeError, OSError):
        logging.warning("cash_history.json unreadable, treating as empty", exc_info=True)
        return []
    return data.get("changes", [])


def _save_changes(changes):
    tmp = STATE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"changes": changes}, indent=2))
    tmp.replace(STATE_FILE)


def ensure_seeded(current_cash_nt, current_shares, earliest_date=None):
    """Create a baseline entry if no history exists yet."""
    if STATE_FILE.exists():
        return
    baseline_date = earliest_date or PROJECT_START_DATE
    _save_changes([{
        "date": baseline_date,
        "cash_nt": current_cash_nt,
        "tsmc_shares": current_shares,
        "delta_nt": 0,
    }])
    logging.info(
        "Seeded cash history: NT$%s, %s shares from %s",
        f"{current_cash_nt:,}", current_shares, baseline_date,
    )


def record_change(old_cash_nt, new_cash_nt, old_shares, new_shares, date_str=None):
    """Append or replace today's entry when saved cash or share count changes."""
    if old_cash_nt == new_cash_nt and old_shares == new_shares:
        return
    date_str = date_str or datetime.now().strftime("%Y-%m-%d")
    changes = [c for c in load_changes() if c["date"] != date_str]
    changes.append({
        "date": date_str,
        "cash_nt": new_cash_nt,
        "tsmc_shares": new_shares,
        "delta_nt": new_cash_nt - old_cash_nt,
    })
    changes.sort(key=lambda c: c["date"])
    _save_changes(changes)
    logging.info(
        "Savings history updated: %s -> NT$%s, %s shares (cash delta %+d)",
        date_str, f"{new_cash_nt:,}", new_shares, new_cash_nt - old_cash_nt,
    )


def _value_on_date(date_str, field, changes=None):
    """Return field value in effect on date_str (inclusive step function)."""
    changes = changes if changes is not None else load_changes()
    value = 0
    for change in sorted(changes, key=lambda c: c["date"]):
        if change["date"] <= date_str:
            value = change.get(field, value)
        else:
            break
    return value


def cash_on_date(date_str, changes=None):
    """Return the cash-saved amount in effect on date_str (inclusive)."""
    return _value_on_date(date_str, "cash_nt", changes)


def shares_on_date(date_str, changes=None):
    """Return the TSMC share count in effect on date_str (inclusive)."""
    return _value_on_date(date_str, "tsmc_shares", changes)


def savings_on_dates(target_dates, changes=None):
    """Return (cash_nt, tsmc_shares) for each date in target_dates."""
    changes = sorted(changes or load_changes(), key=lambda c: c["date"])
    if not changes:
        return [(0, 0)] * len(target_dates)
    change_dates = [c["date"] for c in changes]
    cash_vals = [c["cash_nt"] for c in changes]
    share_vals = [c.get("tsmc_shares", 0) for c in changes]
    out = []
    for d in target_dates:
        i = bisect.bisect_right(change_dates, d) - 1
        if i < 0:
            out.append((0, 0))
        else:
            out.append((cash_vals[i], share_vals[i]))
    return out


def income_deltas_by_date(changes=None):
    """Map date -> positive cash delta for chart markers."""
    changes = changes if changes is not None else load_changes()
    return {
        c["date"]: c["delta_nt"]
        for c in changes
        if c.get("delta_nt", 0) > 0
    }
