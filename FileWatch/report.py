
import re
from pathlib import Path
from datetime import datetime
from collections import Counter

LOG_FILE = Path(__file__).parent / "filewatch.log"
REPORT_FILE = Path(__file__).parent / "integrity_report.md"

LOG_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}),(\d+)"
    r"\s+-\s+(INFO|WARNING|ERROR)"
    r"\s+-\s+(.*)$"
)

CHANGE_PATTERN = re.compile(
    r"File (added|modified|deleted):\s*(.+)",
    re.IGNORECASE
)


def parse_logs():
    events = []

    if not LOG_FILE.exists():
        return events

    with LOG_FILE.open("r", encoding="utf-8-sig") as file:
        for line in file:
            match = LOG_PATTERN.match(line.strip())

            if not match:
                continue

            timestamp, milliseconds, level, message = match.groups()

            change = CHANGE_PATTERN.search(message)

            if change:
                event_type = change.group(1).upper()
                filename = change.group(2).strip()

                events.append({
                    "timestamp": datetime.strptime(
                        f"{timestamp},{milliseconds}",
                        "%Y-%m-%d %H:%M:%S,%f"
                    ),
                    "type": event_type,
                    "filename": filename,
                    "level": level,
                    "message": message
                })

    return events


def generate_report():
    events = parse_logs()
    counts = Counter(event["type"] for event in events)

    lines = [
        "# FileWatch - Integrity Report",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Summary",
        "",
        f"- Total detected changes: {len(events)}",
        f"- Added: {counts.get('ADDED', 0)}",
        f"- Modified: {counts.get('MODIFIED', 0)}",
        f"- Deleted: {counts.get('DELETED', 0)}",
        "",
        "## Change History",
        "",
        "| Timestamp | Event | File |",
        "|---|---|---|"
    ]

    for event in events:
        timestamp = event["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        filename = event["filename"].replace("|", "\\|")

        lines.append(
            f"| {timestamp} | {event['type']} | {filename} |"
        )

    if not events:
        lines.append("| No changes detected | - | - |")

    REPORT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(f"Report generated: {REPORT_FILE}")
    print(f"Total changes: {len(events)}")


if __name__ == "__main__":
    generate_report()
