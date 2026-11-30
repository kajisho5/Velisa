#!/usr/bin/env python3
"""Collect every ECOSYSTEM_ROADMAP.md step into one JSON file for the dashboard.

Reads each repo's roadmap on main through `gh api` (REST only) and writes a
list of rows: key, repo, department, dept_order, step, title, status, phase.

Status: [x] -> 完了; otherwise 進行中 (key given on the command line),
保留 (*deferred* on the line), 確認待ち (listed in config.json), else 未着手.

Usage:
  python3 roadmap-steps.py [-o OUT] [--owner kajisho5] [KEY ...]
  KEY is "repo#step" for steps agents are working on now.
"""
import argparse
import base64
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
STEP = re.compile(r"^\s*- \[([ xX])\] \*\*(\d+)\.\s*(.+?)\*\*(.*)$")


def fetch(owner, repo):
    out = subprocess.run(
        ["gh", "api", f"repos/{owner}/{repo}/contents/ECOSYSTEM_ROADMAP.md"],
        capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"{repo}: {out.stderr.strip() or out.stdout.strip()}")
    return base64.b64decode(json.loads(out.stdout)["content"]).decode("utf-8")


def parse(text):
    for line in text.splitlines():
        m = STEP.match(line)
        if m:
            yield m.group(1) != " ", int(m.group(2)), m.group(3).strip(), m.group(4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", default="roadmap_steps.json")
    ap.add_argument("--owner", default="kajisho5")
    ap.add_argument("--config", default=str(HERE / "config.json"))
    ap.add_argument("active", nargs="*", help="repo#step keys in progress")
    a = ap.parse_args()

    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    v1 = set(cfg["v1"])
    waiting = set(cfg["awaiting_check"])
    active = set(a.active)
    rows, failed = [], []
    for r in cfg["repos"]:
        try:
            text = fetch(a.owner, r["repo"])
        except RuntimeError as e:
            failed.append(str(e))
            continue
        seen = set()
        for done, n, title, rest in parse(text):
            key = f'{r["repo"]}#{n}'
            if key in seen:
                continue
            seen.add(key)
            if done:
                status = "完了"
            elif key in active:
                status = "進行中"
            elif "*deferred*" in rest.lower():
                status = "保留"
            elif key in waiting:
                status = "確認待ち"
            else:
                status = "未着手"
            rows.append({"key": key, "repo": r["repo"], "department": r["department"],
                         "dept_order": r["dept_order"], "step": n, "title": title,
                         "status": status, "phase": "v1" if key in v1 else "v2"})
    unknown = active - {x["key"] for x in rows}
    pathlib.Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n",
                                   encoding="utf-8")
    counts = {}
    for x in rows:
        counts[x["status"]] = counts.get(x["status"], 0) + 1
    print(f"{len(rows)} steps -> {a.out} {counts}")
    for f in failed:
        print("FAILED", f, file=sys.stderr)
    for k in sorted(unknown):
        print("UNKNOWN active key", k, file=sys.stderr)
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
