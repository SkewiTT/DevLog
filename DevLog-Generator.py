import re
import subprocess
from collections import defaultdict
from pathlib import Path

OUTPUT_DIR = Path("DevLog")
OUTPUT_DIR.mkdir(exist_ok=True)

TYPE_TRANSLATIONS = {
    "feat": "Feature",
    "fix": "Bug Fix",
    "doc": "Documentation",
    "docs": "Documentation",
    "style": "Styling",
    "refactor": "Refactoring",
    "perf": "Performance",
    "test": "Testing",
    "build": "Build",
    "ci": "Continuous Integration",
    "chore": "Maintenance",
    "revert": "Revert",
}

log = subprocess.check_output(
    ["git", "log", "--pretty=format:%ad|%s%n%b", "--date=short"],
    text=True,
    encoding="utf-8",
    errors="ignore",
)

pattern = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})\|"
    r"(?P<type>\w+)\((?P<context>.+?)\): (?P<title>.+)\n"
    r"\[(?P<time>\d+)\]"
    r"(?: \[(?P<status>.+?)\])?",
    re.MULTILINE,
)

entries_by_date = defaultdict(list)

for match in pattern.finditer(log):
    data = match.groupdict()
    original_type = data["type"].lower()
    data["translated_type"] = TYPE_TRANSLATIONS.get(
        original_type, original_type.capitalize()
    )
    entries_by_date[data["date"]].append(data)

grand_total = sum(
    int(entry["time"])
    for entries in entries_by_date.values()
    for entry in entries
)

with open(OUTPUT_DIR / "DevLog.md", "w", encoding="utf-8") as md:
    md.write("# Dev Log\n\n")
    md.write(
        f"**Total time (all days): {grand_total} min "
        f"({grand_total // 60}h{grand_total % 60:02d})**\n\n"
    )

    for date in sorted(entries_by_date.keys()):
        md.write(f"## {date}\n\n")

        total_time = 0
        for entry in entries_by_date[date]:
            total_time += int(entry["time"])
            md.write(
                f"- **Type**: {entry['translated_type']}\n\n"
                f"  - **Module**: {entry['context']}\n"
                f"  - **Description**: {entry['title']}\n"
                f"  - **Time**: {entry['time']} min\n"
            )
            if entry.get("status"):
                md.write(f"  - **Status**: {entry['status']}\n")

        md.write(f"\n**Total time: {total_time} min**\n\n")

print("DevLog/DevLog.md created")
