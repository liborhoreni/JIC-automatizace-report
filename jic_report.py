#!/usr/bin/env python3
"""
JIC Weekly Report Generator
Reads Apple Calendar (Exchange) events via AppleScript and generates
a formatted report for the "Služby pro studenty" section of JIC OneNote weekly report.

Usage:
    python3 jic_report.py           # last week's report
    python3 jic_report.py --this    # this week's report (so far)
"""

import subprocess
import sys
from datetime import datetime, timedelta


# Keywords to filter relevant events (case-insensitive)
KEYWORDS = [
    "mentorská hodinka",
    "úvodní schůzka",
    "přednáška",
    "empower",
    "booster",
    "boost up",
    "konzultace",
]

# Events to exclude (internal/non-client-facing)
EXCLUDE_PATTERNS = [
    "celojicácké",
    "jic hub sync",
    "porada týmu",
    "report",
    "mimo jic",
    "život mimo jic",
    "vibecoding",
    "workshop:",
    "oběd",
    "sport",
    "emaily",
    "synchro",
    "konzilium",
    "crm",
    "příprava",
    "místnost",
    "stěhování",
    "státní svátek",
    "timeblocker",
    "narozky",
    "testování",
    "parkování",
    "přejezd",
]


def get_week_range(offset_weeks=0):
    """Get Monday-Sunday range. offset_weeks=-1 for last week, 0 for this week."""
    today = datetime.now()
    monday = today - timedelta(days=today.weekday()) + timedelta(weeks=offset_weeks)
    sunday = monday + timedelta(days=6)
    return monday, sunday


def fetch_events_applescript(start_date, end_date):
    """Fetch events from Exchange calendar via AppleScript with explicit dates."""
    # Use explicit date setting in AppleScript for reliability
    script = f'''
    set startD to current date
    set year of startD to {start_date.year}
    set month of startD to {start_date.month}
    set day of startD to {start_date.day}
    set hours of startD to 0
    set minutes of startD to 0
    set seconds of startD to 0

    set endD to current date
    set year of endD to {end_date.year}
    set month of endD to {end_date.month}
    set day of endD to {end_date.day}
    set hours of endD to 23
    set minutes of endD to 59
    set seconds of endD to 59

    tell application "Calendar"
        set cal to calendar "Kalendář"
        set evts to (every event of cal whose start date ≥ startD and start date ≤ endD)
        set output to ""
        repeat with evt in evts
            set evtTitle to summary of evt
            set output to output & evtTitle & linefeed
        end repeat
        return output
    end tell
    '''

    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            print(f"AppleScript error: {result.stderr}")
            sys.exit(1)
        return result.stdout
    except subprocess.TimeoutExpired:
        print("Error: AppleScript timed out. Calendar app may need permissions.")
        print("Tip: Open Calendar app manually first, then retry.")
        sys.exit(1)


def filter_events(raw_output):
    """Filter events by keywords, excluding internal meetings."""
    filtered = []
    seen = set()

    for line in raw_output.strip().split("\n"):
        title = line.strip()
        if not title:
            continue

        title_lower = title.lower()

        # Check exclusions
        if any(p in title_lower for p in EXCLUDE_PATTERNS):
            continue

        # Check keywords
        if not any(kw in title_lower for kw in KEYWORDS):
            continue

        # Deduplicate
        if title not in seen:
            seen.add(title)
            filtered.append(title)

    return filtered


def format_report(events, start_date, end_date):
    """Format events as bullet list for OneNote."""
    date_range = f"{start_date.strftime('%d.%m.')}–{end_date.strftime('%d.%m.%Y')}"

    lines = [
        f"Služby pro studenty — týden {date_range}",
        "=" * 55,
        "",
    ]

    if not events:
        lines.append("  (žádné relevantní události)")
    else:
        for event in events:
            lines.append(f"  • {event}")

    lines.append("")
    lines.append(f"Celkem: {len(events)} událostí")
    return "\n".join(lines)


def copy_bullets(events):
    """Copy bullet list to clipboard for pasting into OneNote."""
    if not events:
        return
    text = "\n".join(f"• {e}" for e in events)
    try:
        subprocess.run(["pbcopy"], input=text, text=True, check=True)
        print("✓ Zkopírováno do schránky — Cmd+V pro vložení do OneNote")
    except Exception:
        print("(nepodařilo se zkopírovat do schránky)")


def main():
    this_week = "--this" in sys.argv

    if this_week:
        start, end = get_week_range(0)
        # Cap end date to today
        today = datetime.now()
        if end > today:
            end = today
        label = "tento týden"
    else:
        start, end = get_week_range(-1)
        label = "minulý týden"

    print(f"JIC Report — {label} ({start.strftime('%d.%m.')}–{end.strftime('%d.%m.%Y')})")
    print()

    raw = fetch_events_applescript(start, end)
    events = filter_events(raw)
    report = format_report(events, start, end)

    print(report)
    print()
    copy_bullets(events)


if __name__ == "__main__":
    main()
