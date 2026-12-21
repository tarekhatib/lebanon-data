"""Create the labels and open one wave of issues on GitHub.

Maintainer only. Needs the gh CLI, signed in with write access to the repo.

  python3 scripts/issues/open_issues.py --repo tarekhatib/lebanon-data --labels
  python3 scripts/issues/open_issues.py --repo tarekhatib/lebanon-data --wave 1 --dry-run
  python3 scripts/issues/open_issues.py --repo tarekhatib/lebanon-data --wave 1

Skips any issue whose title already exists (open or closed), so it is safe
to run twice.
"""

import argparse
import json
import time
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    result = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} failed: {result.stderr.strip()}")
    return json.loads(result.stdout) if result.stdout.strip() else None


def existing_titles(repo):
    titles, page = set(), 1
    while True:
        batch = gh(f"repos/{repo}/issues?state=all&per_page=100&page={page}")
        if not batch:
            return titles
        titles.update(i["title"] for i in batch)
        page += 1


LABELS = [
    ("good first issue", "7057ff", "Small, clear, good for a first contribution"),
    ("help wanted", "008672", "Ready for anyone to pick up"),
    ("data", "0e8a16", "Changes to data/"),
    ("arabic", "1d76db", "Needs someone who reads Arabic"),
    ("districts", "c5def5", "Give towns their district"),
    ("enhancement", "a2eeef", "New feature or request"),
    ("documentation", "0075ca", "Improvements or additions to documentation"),
]


def create_labels(repo):
    labels = LABELS
    have = {l["name"] for l in gh(f"repos/{repo}/labels?per_page=100")}
    for name, color, desc in labels:
        if name in have:
            gh("-X", "PATCH", f"repos/{repo}/labels/{name.replace(' ', '%20')}", "--input", "-",
               data={"color": color, "description": desc})
        else:
            gh("-X", "POST", f"repos/{repo}/labels", "--input", "-",
               data={"name": name, "color": color, "description": desc})
        print(f"label: {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--labels", action="store_true")
    ap.add_argument("--wave", type=int)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.labels:
        create_labels(args.repo)
    if args.wave is None:
        return 0

    backlog = json.loads((HERE / "backlog.json").read_text(encoding="utf-8"))
    todo = [i for i in backlog if i["wave"] == args.wave]
    seen = existing_titles(args.repo)
    todo = [i for i in todo if i["title"] not in seen][: args.limit]
    for issue in todo:
        if args.dry_run:
            print(f"would open: {issue['title']}")
            continue
        for attempt in range(3):
            try:
                made = gh("-X", "POST", f"repos/{args.repo}/issues", "--input", "-",
                          data={"title": issue["title"], "body": issue["body"], "labels": issue["labels"]})
                break
            except RuntimeError:
                # GitHub limits how fast issues can be created; check it didn't land, then wait and retry.
                time.sleep(60)
                if issue["title"] in existing_titles(args.repo):
                    made = {"number": "?"}
                    break
        else:
            raise RuntimeError(f"could not open: {issue['title']}")
        print(f"#{made['number']}: {issue['title']}")
        time.sleep(5)
    print(f"{len(todo)} issue(s) {'to open' if args.dry_run else 'opened'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
