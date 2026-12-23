import argparse
import csv
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a monthly Git churn report.")
    parser.add_argument("output_dir", type=Path)
    output_dir = parser.parse_args().output_dir

    history = subprocess.run(
        [
            "git",
            "log",
            "--all",
            "--no-renames",
            "--format=COMMIT:%ad",
            "--date=format:%Y-%m",
            "--numstat",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    monthly: dict[str, dict[str, int]] = {}
    current_month = None

    for line in history.stdout.splitlines():
        if line.startswith("COMMIT:"):
            current_month = line.removeprefix("COMMIT:")
            counts = monthly.setdefault(
                current_month,
                {"commits": 0, "added": 0, "deleted": 0},
            )
            counts["commits"] += 1
            continue

        if current_month is None:
            continue

        fields = line.split("\t", 2)
        if len(fields) != 3:
            continue

        added, deleted, _ = fields
        if added.isdecimal() and deleted.isdecimal():
            monthly[current_month]["added"] += int(added)
            monthly[current_month]["deleted"] += int(deleted)

    output_dir.mkdir(parents=True, exist_ok=True)
    months = sorted(monthly)
    csv_path = output_dir / "churn-by-month.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as report:
        writer = csv.writer(report)
        writer.writerow(["month", "commits", "added_lines", "deleted_lines", "churn_lines"])
        for month in months:
            counts = monthly[month]
            churn = counts["added"] + counts["deleted"]
            writer.writerow(
                [month, counts["commits"], counts["added"], counts["deleted"], churn]
            )

    total_commits = sum(counts["commits"] for counts in monthly.values())
    total_added = sum(counts["added"] for counts in monthly.values())
    total_deleted = sum(counts["deleted"] for counts in monthly.values())
    markdown_path = output_dir / "churn-by-month.md"
    with markdown_path.open("w", encoding="utf-8") as report:
        report.write("# Historical code churn\n\n")
        report.write(
            "- Scope: commits reachable from fetched branches and tags (`git log --all`).\n"
        )
        report.write("- Grouping: commit author date, by month.\n")
        report.write(
            "- Churn: added lines + deleted lines; binary files are excluded.\n\n"
        )
        report.write("| Month | Commits | Added | Deleted | Churn |\n")
        report.write("| --- | ---: | ---: | ---: | ---: |\n")
        for month in months:
            counts = monthly[month]
            churn = counts["added"] + counts["deleted"]
            report.write(
                f"| {month} | {counts['commits']} | {counts['added']} "
                f"| {counts['deleted']} | {churn} |\n"
            )
        report.write(
            f"| **Total** | **{total_commits}** | **{total_added}** "
            f"| **{total_deleted}** | **{total_added + total_deleted}** |\n"
        )


if __name__ == "__main__":
    main()
