"""Topic 2: Custom Classes in Python.

Rectangle(length, width) is iterable. Iterating yields the length
first, then the width, each as a single-key dictionary:

    >>> list(Rectangle(3, 5))
    [{'length': 3}, {'width': 5}]
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        # bool is a subclass of int, so reject it explicitly.
        for name, value in (("length", length), ("width", width)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an int, got {type(value).__name__}")
        self.length = length
        self.width = width

    def __iter__(self):
        # A generator: every iter() call starts fresh, so a Rectangle
        # can be iterated more than once.
        yield {"length": self.length}
        yield {"width": self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length}, width={self.width})"

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return NotImplemented
        return (self.length, self.width) == (other.length, other.width)
