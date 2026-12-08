#
# @lc app=leetcode id=2 lang=python3
#
# [2] Add Two Numbers
#

# @lc code=start
# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def convert(self, l: ListNode | None) -> int:
        num = 0
        multiplier = 1
        while l:
            num += l.val * multiplier
            multiplier *= 10
            l = l.next
        return num

    def convert_back(self, num: int) -> ListNode | None:
        if num == 0:
            return ListNode(0)
        head = None
        current = None
        while num > 0:
            digit = num % 10
            new_node = ListNode(digit)
            if not head:
                head = new_node
                current = new_node
            else:
                current.next = new_node
                current = current.next
            num //= 10
        return head

    def addTwoNumbers(
        self, l1: ListNode | None, l2: ListNode | None
    ) -> ListNode | None:
        n1 = self.convert(l1)
        n2 = self.convert(l2)
        l3 = self.convert_back(n1 + n2)
        return l3


# @lc code=end
