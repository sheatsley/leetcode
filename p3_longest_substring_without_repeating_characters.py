#
# @lc app=leetcode id=3 lang=python3
#
# [3] Longest Substring Without Repeating Characters
#

# @lc code=start
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        longest = 0
        min_pos = 1
        substring = {}
        for max_pos, c in enumerate(s, 1):
            if c in substring:
                min_pos = max(min_pos, substring[c] + 1)
            substring[c] = max_pos
            longest = max(longest, max_pos - min_pos + 1)
        return longest


# @lc code=end
