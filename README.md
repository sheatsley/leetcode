# LeetCode

My LeetCode solutions in Python, written and submitted from VS Code with the
[LeetCode extension](https://marketplace.visualstudio.com/items?itemName=LeetCode.vscode-leetcode).
Each problem is one file, `p{id}_{name}.py`, with its local tests below the
`@lc code=end` marker (only the code between the markers is submitted).

## Solutions

<!-- solutions:start -->
| # | Problem | Difficulty | Solution |
|--:|---------|------------|----------|
<!-- solutions:end -->

## Setup

1. Install the recommended VS Code extensions (`.vscode/extensions.json`) and
   sign in to LeetCode from the extension.
2. Add to your **user** `settings.json` (these settings are application-scoped,
   so they cannot live in the repo):

   ```json
   "leetcode.endpoint": "leetcode",
   "leetcode.defaultLanguage": "python3",
   "leetcode.workspaceFolder": "/path/to/this/repo",
   "leetcode.filePath": {
     "default": { "folder": "", "filename": "p${id}_${snake_case_name}.${ext}" }
   },
   "leetcode.showDescription": "In Webview"
   ```

3. Install the hooks: `pip install pre-commit pytest && pre-commit install`.

## Workflow

1. Pick a problem in the LeetCode sidebar; the file opens in this repo.
2. Solve it, add tests under `@lc code=end`, and run `pytest`.
3. Submit with the CodeLens button above the code.
4. Commit what you want to keep: `git commit -m "solved"` becomes
   `two-sum: solved`, with runtime and memory of the latest accepted
   submission in the body (set `LEETCODE_STATS=0` to skip that lookup).
5. Push; a GitHub Action updates the table above, so `git pull` before your
   next push.
