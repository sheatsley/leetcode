"""Rebuild the solutions table in README.md from the solution files.

Scans the repo root for files named like p{id}_{snake_name}.py, reads each
file's "[id] Title" header (written by the VS Code LeetCode extension), and
writes a table sorted by problem id between the solutions markers in
README.md. Difficulty and the canonical LeetCode slug come from LeetCode's
public problem list; if that request fails, the slug is guessed from the file
name and difficulty is left blank. Takes no arguments; exits 0 and prints
whether README.md changed.
"""

import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SOLUTION = re.compile(r"^p(\d+)_(\w+)\.py$")
TITLE = re.compile(r"\[(\d+)\]\s+(.+)")
START, END = "<!-- solutions:start -->", "<!-- solutions:end -->"
LEVELS = {1: "Easy", 2: "Medium", 3: "Hard"}


def fetch_problem_index():
    """Download LeetCode's problem list.

    Takes no input. Returns a dict mapping problem id (as a string) to a
    (slug, difficulty) tuple, or an empty dict if the request fails.
    """
    # request the same list endpoint the extension uses
    try:
        request = urllib.request.Request(
            "https://leetcode.com/api/problems/algorithms/",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            pairs = json.load(response)["stat_status_pairs"]
    except (OSError, ValueError, KeyError) as error:
        print(f"could not fetch problem list ({error}); difficulty will be blank")
        return {}

    # index it by the problem number shown on the site
    return {
        str(p["stat"]["frontend_question_id"]): (
            p["stat"]["question__title_slug"],
            LEVELS.get(p["difficulty"]["level"], ""),
        )
        for p in pairs
    }


# collect one table row per solution file
index = fetch_problem_index()
rows = []
for path in ROOT.iterdir():
    match = SOLUTION.match(path.name)
    if not match:
        continue
    problem_id, snake = match[1], match[2]
    header = TITLE.search(path.read_text())
    title = header[2].strip() if header else snake.replace("_", " ").title()
    slug, difficulty = index.get(problem_id, (snake.replace("_", "-"), ""))
    rows.append(
        (
            int(problem_id),
            (
                f"| {problem_id} | [{title}](https://leetcode.com/problems/{slug}/) "
                f"| {difficulty} | [{path.name}]({path.name}) |"
            ),
        )
    )

# assemble the table sorted by problem id
table = [
    "| # | Problem | Difficulty | Solution |",
    "|--:|---------|------------|----------|",
    *(row for _, row in sorted(rows)),
]

# splice it between the markers and write README.md only if it changed
text = README.read_text()
before, rest = text.split(START, 1)
_, after = rest.split(END, 1)
updated = f"{before}{START}\n{chr(10).join(table)}\n{END}{after}"
if updated != text:
    README.write_text(updated)
    print(f"README.md updated ({len(rows)} solutions)")
else:
    print("README.md already up to date")
