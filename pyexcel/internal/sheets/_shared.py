"""
pyexcel.internal.sheets._shared
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Locally shared utility functions

:copyright: (c) 2014-2026 by C Wang
:license: New BSD License
"""

import re
from typing import Tuple
from operator import index
from functools import partial

from .formatters import to_format


class CommonPropertyAmongRowNColumn:
    """
    Group reusable functions from row and column
    """

    def __init__(self, matrix):
        self._ref = matrix

    def __iadd__(self, other):
        raise NotImplementedError("Not implemented")

    def __add__(self, other):
        """Overload + sign

        :return: self
        """
        self.__iadd__(other)
        return self._ref

    @staticmethod
    def get_converter(theformatter):
        """return the actual converter or a built-in converter"""
        converter = None
        if callable(theformatter) and not isinstance(theformatter, type):
            converter = theformatter
        else:
            converter = partial(to_format, theformatter)
        return converter


def analyse_slice(aslice, upper_bound):
    """An internal function to analyze a given slice"""
    step = 1 if aslice.step is None else index(aslice.step)
    if step <= 0 or (aslice.start or 0) < 0 or (aslice.stop or 0) < 0:
        # Normalize reversed or relative slices as Python lists do.
        return list(range(*aslice.indices(upper_bound)))
    if aslice.start is None:
        start = 0
    else:
        start = max(aslice.start, 0)
    if aslice.stop is None:
        stop = upper_bound
    else:
        stop = min(aslice.stop, upper_bound)
    if start > stop:
        raise ValueError
    if start < stop:
        my_range = list(range(start, stop, step))
    else:
        my_range = [start]
    return my_range


def excel_cell_position(pos_chars: str) -> Tuple[int, int]:
    """
    translate MS excel position to index
    Return: (row: int, column: int)
    """
    match = re.fullmatch("([A-Za-z]+)([0-9]+)", pos_chars)

    if match and int(match.group(2)) > 0:
        return int(match.group(2)) - 1, excel_column_index(match.group(1))
    raise KeyError(f"invalid index: {pos_chars}")


"""
In order to easily compute the actual index of 'X' or 'AX', these utility
functions were written
"""
INDEX_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
INDEX_BASE = len(INDEX_CHARS)


def excel_column_index(index_chars: str) -> int:
    index = -1
    for i, char in enumerate(index_chars.upper()[::-1]):
        # going from right to left, the multiplicator is:
        # 26^0 = 1
        # 26^1 = 26
        index += (1 + INDEX_CHARS.index(char)) * INDEX_BASE**i

    return index


def names_to_indices(names, series):
    """translate names to indices"""
    if isinstance(names, str):
        indices = series.index(names)
    elif isinstance(names, list) and isinstance(names[0], str):
        # translate each row name to index
        indices = [series.index(astr) for astr in names]
    else:
        return names
    return indices


def selected_indices(indices, size, names):
    """Resolve names and negative indices against the current axis."""
    if isinstance(indices, str):
        indices = [indices]
    selected = set()
    for i in indices:
        if isinstance(i, str):
            i = names.index(i)
        elif i < 0:
            i += size
        selected.add(i)
    return selected


def unselected_indices(indices, size, names):
    """Resolve the selection and return the positions to remove."""
    selected = selected_indices(indices, size, names)
    return [i for i in range(size) if i not in selected]


def abs(value):
    if value < 0:
        return value * -1
    return value
