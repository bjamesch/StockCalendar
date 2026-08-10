#!/usr/bin/env python3
"""Render the savings history chart to PNG (no Pi hardware needed)."""
import json
import sys
import types
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# Make lib a package without loading epdconfig (needs Pi GPIO/SPI).
lib_pkg = types.ModuleType("lib")
lib_pkg.__path__ = [str(ROOT / "lib")]
sys.modules["lib"] = lib_pkg
sys.modules["lib.epd7in3e"] = types.ModuleType("lib.epd7in3e")

# Stub Pi-only modules before dashboard import.
for name in ("battery_source", "stock_source", "weather_source", "stock_history"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["battery_source"].get_battery_percent = lambda: None

import cash_history
import dashboard

OUT = ROOT / "preview_dashboard.png"


def synthetic_history():
    return [
        {"date": "2026-07-14", "close": 1080.0},
        {"date": "2026-07-15", "close": 1085.0},
        {"date": "2026-07-16", "close": 1075.0},
        {"date": "2026-07-17", "close": 1090.0},
        {"date": "2026-07-18", "close": 1088.0},
        {"date": "2026-07-21", "close": 1095.0},
        {"date": "2026-07-22", "close": 1100.0},
        {"date": "2026-07-23", "close": 1098.0},
        {"date": "2026-07-24", "close": 1105.0},
        {"date": "2026-07-25", "close": 1110.0},
        {"date": "2026-07-28", "close": 1108.0},
        {"date": "2026-07-29", "close": 1115.0},
        {"date": "2026-07-30", "close": 1120.0},
        {"date": "2026-07-31", "close": 1118.0},
        {"date": "2026-08-01", "close": 1125.0},
        {"date": "2026-08-04", "close": 1130.0},
        {"date": "2026-08-05", "close": 1128.0},
        {"date": "2026-08-06", "close": 1135.0},
        {"date": "2026-08-07", "close": 1140.0},
        {"date": "2026-08-08", "close": 1138.0},
        {"date": "2026-08-09", "close": 1145.0},
        {"date": "2026-08-10", "close": 1150.0},
    ]


def main():
    dashboard.ERIN_CASH_NT, dashboard.ERIN_TSMC_SHARES = dashboard.load_erin_savings()
    cash_changes = cash_history.load_changes()
    history_rows = synthetic_history()
    try:
        fonts = dashboard.load_fonts()
    except OSError:
        default = ImageFont.load_default()
        fonts = {k: default for k in (
            "panel_title", "panel_subtitle", "value_hero", "status_line",
            "stock_note", "note", "chart_label", "mini_weekday", "mini_day",
            "mini_day_today", "sidebar_label", "sidebar_temp", "sidebar_small", "battery",
        )}

    img = Image.new("RGB", (800, 480), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    draw.text((20, 20), "Erin's Savings — history chart preview (2026-08-10)",
              font=fonts["panel_subtitle"], fill=(0, 0, 0))
    draw.text((20, 50), f"NT${dashboard.ERIN_CASH_NT:,} saved + {dashboard.ERIN_TSMC_SHARES} TSMC shares",
              font=fonts["panel_subtitle"], fill=(0, 0, 0))
    draw.text((20, 80), "Yellow marker on 08-09 = NT$20,000 allowance added",
              font=fonts["note"], fill=(0, 0, 0))

    chart_box = (20, 110, 780, 460)
    dashboard.draw_history_chart(
        draw, chart_box, history_rows, dashboard.ERIN_TSMC_SHARES,
        fonts["chart_label"], cash_changes=cash_changes,
    )
    img.save(OUT)

    info = {
        "cash_nt_today": dashboard.ERIN_CASH_NT,
        "cash_before_8_9": cash_history.cash_on_date("2026-08-08", cash_changes),
        "cash_on_8_9": cash_history.cash_on_date("2026-08-09", cash_changes),
        "income_on_8_9": cash_history.income_deltas_by_date(cash_changes).get("2026-08-09"),
        "equity_8_8": cash_history.cash_on_date("2026-08-08", cash_changes) + 1138 * 10,
        "equity_8_9": cash_history.cash_on_date("2026-08-09", cash_changes) + 1145 * 10,
        "equity_8_10": cash_history.cash_on_date("2026-08-10", cash_changes) + 1150 * 10,
    }
    print(f"Saved {OUT}")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
