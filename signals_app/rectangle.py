"""Topic: Custom Classes in Python - the Rectangle class."""


class Rectangle:
    """A rectangle that can be iterated over.

    Iteration first yields {'length': <length>},
    then yields {'width': <width>}.
    """

    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
