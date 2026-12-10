# LeetCode

My LeetCode solutions in Python, written and submitted from VS Code with the
[LeetCode extension](https://marketplace.visualstudio.com/items?itemName=LeetCode.vscode-leetcode).
Each problem is one file, `p{id}_{name}.py`, with its local tests below the
`@lc code=end` marker (only the code between the markers is submitted).

## Solutions

<!-- solutions:start -->
| # | Problem | Difficulty | Solution |
|--:|---------|------------|----------|
| 1 | [Two Sum](https://leetcode.com/problems/two-sum/) |  | [p1_two_sum.py](p1_two_sum.py) |
| 2 | [Add Two Numbers](https://leetcode.com/problems/add-two-numbers/) |  | [p2_add_two_numbers.py](p2_add_two_numbers.py) |
| 3 | [Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/) |  | [p3_longest_substring_without_repeating_characters.py](p3_longest_substring_without_repeating_characters.py) |
<!-- solutions:end -->

## Setup

Do this once per machine.

1. **Install the tools.** Python comes from Homebrew; the command-line tools
   each get their own environment through pipx:

   ```sh
   pipx install pre-commit
   pipx install pytest
   ```

   Ruff doesn't need installing: pre-commit downloads the version pinned in
   `.pre-commit-config.yaml`, and the VS Code Ruff extension bundles its own.

2. **Install the VS Code extensions** recommended in `.vscode/extensions.json`
   (VS Code offers them when you open the repo): LeetCode, Python and Ruff.

3. **Configure the LeetCode extension** in your *user* `settings.json`. These
   settings are application-scoped, so they can't live in the repo:

   ```json
   "leetcode.endpoint": "leetcode",
   "leetcode.defaultLanguage": "python3",
   "leetcode.workspaceFolder": "/path/to/this/repo",
   "leetcode.filePath": {
     "default": { "folder": "", "filename": "p${id}_${snake_case_name}.${ext}" }
   },
   "leetcode.showDescription": "In Webview"
   ```

4. **Sign in to LeetCode.** Open the LeetCode view in the activity bar, click
   *Sign In*, and choose *Third Party* (GitHub, LinkedIn, ...) or *Cookie*.
   The extension saves the session under `~/.lc/leetcode/`, which the commit
   hook also uses for submission stats.

5. **Install the git hooks** from the repo root:

   ```sh
   pre-commit install
   ```

   This installs both hooks: ruff (lint and format) on every commit, and the
   commit-message prefix described below.

6. **Point VS Code's test runner at pytest** (optional, for the Testing
   panel). Run *Python: Select Interpreter* → *Enter interpreter path* and
   choose the pytest environment pipx created; `pipx list` shows where it is,
   usually `~/.local/pipx/venvs/pytest/bin/python`. Running `pytest` in the
   terminal works without this.

## Workflow

1. **Pick a problem.** In the LeetCode view, browse or search (*LeetCode:
   Search Problem*) and open one. The extension creates `p{id}_{name}.py` in
   this repo with LeetCode's starter code between the `@lc` markers, and shows
   the description in a side panel.

2. **Write the solution** between `# @lc code=start` and `# @lc code=end`.
   Import anything beyond LeetCode's built-in names (`List`, `Optional`,
   `ListNode`, `TreeNode`) inside that region, e.g. `from collections import
   deque`, so it runs both locally and on LeetCode.

3. **Test locally.** Add `test_*` functions below `# @lc code=end`; they are
   never submitted. `conftest.py` supplies LeetCode's names plus helpers such
   as `ListNode.of([1, 2, 3])` and `TreeNode.of([1, None, 2])`. Run `pytest`
   (or `pytest p1_two_sum.py`).

   ```python
   # @lc code=end


   def test_examples():
       assert Solution().twoSum([2, 7, 11, 15], 9) == [0, 1]
   ```

4. **Test and submit on LeetCode** with the *Test* and *Submit* links above
   the code (or right-click → *LeetCode*). *Test* runs LeetCode's sample cases
   or your own; *Submit* runs the full suite. Results open in a panel.

5. **Commit what you want to keep.** Stage only the solution files you choose;
   the hooks then:
   - run ruff. If it reformats a file, the commit stops: `git add` it and
     commit again.
   - prefix the message with the problem name, so `git commit -m "solved"`
     becomes `two-sum: solved` (committing without `-m` opens the editor with
     `two-sum: ` filled in).
   - append runtime and memory of your latest accepted Python submission,
     flagged if that code differs from what you're committing. Set
     `LEETCODE_STATS=0` to skip this; a warning instead of stats usually means
     the LeetCode session expired, so sign in again.

6. **Push, then pull.** A GitHub Action rebuilds the solutions table above
   and commits it, so `git pull` before your next push.
