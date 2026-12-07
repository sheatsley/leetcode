"""pytest setup that lets LeetCode solution files import as they are.

LeetCode's generated signatures use names like List, Optional, ListNode and
TreeNode without importing them, because LeetCode's runner provides them. This
file provides the same names as builtins before pytest imports any solution,
and adds small helpers for building and flattening linked lists and trees in
tests. Anything else a solution uses (collections, heapq, ...) should be
imported explicitly inside the @lc code region so it works in both places.
"""

import builtins
import typing
from collections import deque


class ListNode:
    """Singly linked list node, matching LeetCode's definition.

    Holds an integer val and a next pointer. ListNode.of(values) builds a list
    from a Python list and returns its head (or None); node.to_list() returns
    the values from this node to the end as a Python list.
    """

    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    @classmethod
    def of(cls, values):
        # link nodes back to front so each points at the one after it
        head = None
        for value in reversed(values):
            head = cls(value, head)
        return head

    def to_list(self):
        # walk the list collecting values
        values, node = [], self
        while node:
            values.append(node.val)
            node = node.next
        return values


class TreeNode:
    """Binary tree node, matching LeetCode's definition.

    Holds an integer val and left/right children. TreeNode.of(values) builds a
    tree from LeetCode's level-order list form (None for missing children) and
    returns the root (or None); node.to_list() converts back to that form.
    """

    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    @classmethod
    def of(cls, values):
        # create the root, then fill children level by level
        if not values or values[0] is None:
            return None
        root = cls(values[0])
        queue, items = deque([root]), iter(values[1:])
        while queue:
            node = queue.popleft()
            for side in ("left", "right"):
                value = next(items, None)
                if value is not None:
                    child = cls(value)
                    setattr(node, side, child)
                    queue.append(child)
        return root

    def to_list(self):
        # walk level by level, recording None for missing children
        values, queue = [], deque([self])
        while queue:
            node = queue.popleft()
            values.append(node.val if node else None)
            if node:
                queue.extend([node.left, node.right])

        # drop the trailing Nones LeetCode omits
        while values and values[-1] is None:
            values.pop()
        return values


# expose typing names and node classes the way LeetCode's runner does
for name in typing.__all__:
    if not hasattr(builtins, name):
        setattr(builtins, name, getattr(typing, name))
builtins.ListNode = ListNode
builtins.TreeNode = TreeNode
