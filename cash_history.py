"""Tracks Erin's cash-saved amount over time so the savings history chart
can use the correct cash level for each date (step jumps when allowance or
other income is added) instead of applying today's total to the whole window.

Changes are recorded automatically when web_edit.py saves a new cash amount.
The history file is seeded on first use with the current cash level backdated
to PROJECT_START_DATE so existing chart dates have a defined baseline."""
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


def ensure_seeded(current_cash_nt, earliest_date=None):
    """Create a baseline entry if no history exists yet."""
    if STATE_FILE.exists():
        return
    baseline_date = earliest_date or PROJECT_START_DATE
    _save_changes([{
        "date": baseline_date,
        "cash_nt": current_cash_nt,
        "delta_nt": 0,
    }])
    logging.info("Seeded cash history: NT$%s from %s", f"{current_cash_nt:,}", baseline_date)


def record_change(old_cash_nt, new_cash_nt, date_str=None):
    """Append or replace today's entry when the saved cash amount changes."""
    if old_cash_nt == new_cash_nt:
        return
    date_str = date_str or datetime.now().strftime("%Y-%m-%d")
    changes = [c for c in load_changes() if c["date"] != date_str]
    changes.append({
        "date": date_str,
        "cash_nt": new_cash_nt,
        "delta_nt": new_cash_nt - old_cash_nt,
    })
    changes.sort(key=lambda c: c["date"])
    _save_changes(changes)
    logging.info(
        "Cash history updated: %s -> NT$%s (delta %+d)",
        date_str, f"{new_cash_nt:,}", new_cash_nt - old_cash_nt,
    )


def cash_on_date(date_str, changes=None):
    """Return the cash-saved amount in effect on date_str (inclusive)."""
    changes = changes if changes is not None else load_changes()
    cash = 0
    for change in sorted(changes, key=lambda c: c["date"]):
        if change["date"] <= date_str:
            cash = change["cash_nt"]
        else:
            break
    return cash


def income_deltas_by_date(changes=None):
    """Map date -> positive cash delta for chart markers."""
    changes = changes if changes is not None else load_changes()
    return {
        c["date"]: c["delta_nt"]
        for c in changes
        if c.get("delta_nt", 0) > 0
    }
