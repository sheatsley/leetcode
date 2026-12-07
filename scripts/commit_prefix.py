"""Prefix commit messages with the LeetCode problem(s) being committed.

This is a prepare-commit-msg hook, run through pre-commit. Git passes it the
path to the commit message file (and, outside pre-commit, the message source).
It finds staged solution files named like p{id}_{snake_name}.py and prepends
their names in kebab case, so "solved" becomes "two-sum: solved". It then tries
to append runtime and memory stats for the latest accepted Python submission of
each problem, using the session the VS Code LeetCode extension saved under
~/.lc/leetcode. Set LEETCODE_STATS=0 to skip the stats lookup. Any failure in
the lookup prints a warning and never blocks the commit; the exit code is 0.
"""

import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request

SOLUTION = re.compile(r"^p(\d+)_(\w+)\.py$")
LC_DIR = pathlib.Path.home() / ".lc" / "leetcode"
GRAPHQL = "https://leetcode.com/graphql"

SUBMISSIONS_QUERY = """
query submissionList($questionSlug: String!, $offset: Int!, $limit: Int!) {
  questionSubmissionList(questionSlug: $questionSlug, offset: $offset, limit: $limit) {
    submissions { id statusDisplay lang }
  }
}
"""

DETAILS_QUERY = """
query submissionDetails($submissionId: Int!) {
  submissionDetails(submissionId: $submissionId) {
    runtimeDisplay runtimePercentile memoryDisplay memoryPercentile code
  }
}
"""


def staged_problems():
    """List the solution files staged in this commit.

    Takes no input. Returns a list of (problem id, kebab-case name, path)
    tuples for top-level files matching p{id}_{snake_name}.py that are added,
    modified or renamed in the index, sorted by problem id.
    """
    # ask git which files are staged
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=AMR"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout

    # keep only solution files and derive their kebab-case names
    problems = []
    for path in out.splitlines():
        match = SOLUTION.match(path)
        if match:
            problems.append((match[1], match[2].replace("_", "-"), path))
    return sorted(problems, key=lambda problem: int(problem[0]))


def graphql(query, variables, user):
    """Run one query against LeetCode's GraphQL endpoint.

    Takes the query string, a dict of variables, and the user dict saved by the
    extension (with sessionId and sessionCSRF). Returns the response's "data"
    dict, or raises on HTTP errors or GraphQL errors.
    """
    # build an authenticated request the same way the extension does
    request = urllib.request.Request(
        GRAPHQL,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Content-Type": "application/json",
            "Cookie": f"LEETCODE_SESSION={user['sessionId']};csrftoken={user['sessionCSRF']};",
            "X-CSRFToken": user["sessionCSRF"],
            "Referer": "https://leetcode.com/",
            "User-Agent": "Mozilla/5.0",
        },
    )

    # send it and surface any GraphQL-level error
    with urllib.request.urlopen(request, timeout=10) as response:
        body = json.load(response)
    if body.get("errors"):
        raise RuntimeError(body["errors"][0].get("message", "GraphQL error"))
    return body["data"]


def code_region(text):
    """Extract the submitted part of a solution, normalized for comparison.

    Takes the full text of a solution file or submission. Returns the
    non-blank lines between the @lc code=start and @lc code=end markers (or of
    the whole text if there are no markers), stripped of trailing whitespace.
    """
    # cut the text down to the region between the markers, if present
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if "@lc code=start" in line]
    ends = [i for i, line in enumerate(lines) if "@lc code=end" in line]
    if starts and ends and starts[0] < ends[0]:
        lines = lines[starts[0] + 1 : ends[0]]

    # drop blank lines and trailing whitespace so formatting noise is ignored
    return [line.rstrip() for line in lines if line.strip()]


def problem_stats(problem_id, name, path, user, slugs):
    """Describe the latest accepted Python submission for one problem.

    Takes the problem id, its kebab-case name, the staged file path, the saved
    user session, and a dict mapping problem ids to LeetCode slugs. Returns a
    one-line string with runtime and memory (and how they rank), flagged if the
    submitted code differs from what is being committed, or None if there is
    no accepted Python submission.
    """
    # find the most recent accepted python3 submission for this problem
    slug = slugs.get(problem_id, name)
    submissions = graphql(
        SUBMISSIONS_QUERY, {"questionSlug": slug, "offset": 0, "limit": 20}, user
    )["questionSubmissionList"]["submissions"]
    accepted = [
        s
        for s in submissions
        if s["statusDisplay"] == "Accepted" and s["lang"] == "python3"
    ]
    if not accepted:
        return None

    # fetch its runtime, memory and the code that was submitted
    details = graphql(DETAILS_QUERY, {"submissionId": int(accepted[0]["id"])}, user)[
        "submissionDetails"
    ]

    # format the stats, noting ranks only when LeetCode reports them
    def ranked(value, percentile):
        return f"{value} (beats {percentile:.1f}%)" if percentile is not None else value

    line = (
        f"Runtime: {ranked(details['runtimeDisplay'], details['runtimePercentile'])}, "
        f"Memory: {ranked(details['memoryDisplay'], details['memoryPercentile'])}"
    )

    # flag the stats if the committed code is not what was submitted
    staged = subprocess.run(
        ["git", "show", f":{path}"], capture_output=True, text=True, check=True
    ).stdout
    if code_region(staged) != code_region(details.get("code") or ""):
        line += " [latest accepted submission; differs from committed code]"
    return line


def collect_stats(problems):
    """Gather stats lines for every staged problem, best effort.

    Takes the list from staged_problems(). Returns a list of stats lines
    (prefixed with the problem name when there are several problems). Prints a
    warning to stderr and returns what it has if anything goes wrong.
    """
    # load the session and cached problem list the extension keeps
    user_file = LC_DIR / "user.json"
    if not user_file.exists():
        print(
            "commit-prefix: no LeetCode session in ~/.lc, skipping stats",
            file=sys.stderr,
        )
        return []
    user = json.loads(user_file.read_text())
    cache_file = LC_DIR / "cache" / "problems.json"
    cached = json.loads(cache_file.read_text()) if cache_file.exists() else []
    slugs = {str(p.get("fid")): p.get("slug") for p in cached if p.get("slug")}

    # look up each problem, stopping quietly on the first failure
    lines = []
    for problem_id, name, path in problems:
        try:
            stats = problem_stats(problem_id, name, path, user, slugs)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
            print(
                f"commit-prefix: stats lookup failed ({error}), skipping",
                file=sys.stderr,
            )
            break
        if stats:
            lines.append(f"{name}: {stats}" if len(problems) > 1 else stats)
    return lines


def main():
    """Rewrite the commit message file in place.

    Reads the message file path from argv[1] and the message source from
    pre-commit's environment or argv[2]. Leaves merges, squashes, amends and
    already-prefixed messages alone. Returns 0.
    """
    # read the hook arguments
    message_file = pathlib.Path(sys.argv[1])
    source = os.environ.get("PRE_COMMIT_COMMIT_MSG_SOURCE") or (
        sys.argv[2] if len(sys.argv) > 2 else ""
    )

    # skip commits whose message git or the user already wrote
    if source in {"merge", "squash", "commit"}:
        return 0
    problems = staged_problems()
    if not problems:
        return 0
    prefix = ", ".join(name for _, name, _ in problems) + ": "
    text = message_file.read_text()
    if text.startswith(prefix):
        return 0

    # separate the user's text from git's trailing comment block (editor commits)
    lines = text.split("\n")
    body_end = len(lines)
    if source != "message":
        body_end = next(
            (i for i, line in enumerate(lines) if line.startswith("#")), len(lines)
        )
    content, comments = lines[:body_end], lines[body_end:]
    while content and not content[-1].strip():
        content.pop()

    # prefix the subject and append stats after a blank line
    content = content or [""]
    content[0] = prefix + content[0]
    if os.environ.get("LEETCODE_STATS", "1") != "0":
        stats = collect_stats(problems)
        if stats:
            content += [""] + stats

    # write the message back, keeping git's comments for the editor
    message_file.write_text("\n".join(content + [""] + comments).rstrip("\n") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
