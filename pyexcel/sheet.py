"""
pyexcel.sheet
~~~~~~~~~~~~~~~~~~~~~

Building on top of matrix, adding named columns and rows support

:copyright: (c) 2014-2026 by C Wang
:license: New BSD License, see LICENSE for more details
"""

import copy
from itertools import chain, islice, repeat
from collections import defaultdict
from collections.abc import Iterator

from pyexcel import _compact as compact
from pyexcel import constants
from pyexcel._compact import OrderedDict
from pyexcel.internal.sheets.row import Row as NamedRow
from pyexcel.internal.sheets.column import Column as NamedColumn
from pyexcel.internal.sheets.matrix import Matrix


def _deletion_indices(indices, size):
    # Matrix would count any remaining negative index from the end again.
    return [i if i >= 0 else size + i for i in indices if -size <= i < size]


def _extended_names(names, size, additions):
    # Appended data starts after the last row or column, even when some
    # existing rows or columns have no name.
    additions = list(additions)
    if additions and len(names) < size:
        names = names + [constants.DEFAULT_NA] * (size - len(names))
    return names + additions


class Sheet(Matrix):
    """Two dimensional data container for filtering, formatting and iteration

    :class:`~pyexcel.Sheet` is a container for a two dimensional array, where
    individual cell can be any Python types. Other than numbers, value of these
    types: string, date, time and boolean can be mixed in the array. This
    differs from Numpy's matrix where each cell are of the same number type.

    In order to prepare two dimensional data for your computation, formatting
    functions help convert array cells to required types. Formatting can be
    applied not only to the whole sheet but also to selected rows or columns.
    Custom conversion function can be passed to these formatting functions. For
    example, to remove extra spaces surrounding the content of a cell, a custom
    function is required.

    Filtering functions are used to reduce the information contained in the
    array.

    :ivar name: sheet name. use to change sheet name
    :ivar row: access data row by row
    :ivar column: access data column by column

    Example::

        >>> import pyexcel as p
        >>> content = {'A': [[1]]}
        >>> b = p.get_book(bookdict=content)
        >>> b
        A:
        +---+
        | 1 |
        +---+
        >>> b[0].name
        'A'
        >>> b[0].name = 'B'
        >>> b
        B:
        +---+
        | 1 |
        +---+

    """

    def __init__(
        self,
        sheet=None,
        name=constants.DEFAULT_NAME,
        name_columns_by_row=-1,
        name_rows_by_column=-1,
        colnames=None,
        rownames=None,
        transpose_before=False,
        transpose_after=False,
    ):
        """Constructor

        :param sheet: two dimensional array
        :param name: this becomes the sheet name.
        :param name_columns_by_row: use a row to name all columns
        :param name_rows_by_column: use a column to name all rows
        :param colnames: use an external list of strings to name the columns
        :param rownames: use an external list of strings to name the rows
        """
        self.__column_names = []
        self.__row_names = []
        self.__row_index = 0
        self.__column_index = 0
        self.init(
            sheet=sheet,
            name=name,
            name_columns_by_row=name_columns_by_row,
            name_rows_by_column=name_rows_by_column,
            colnames=colnames,
            rownames=rownames,
            transpose_before=transpose_before,
            transpose_after=transpose_after,
        )

    def init(
        self,
        sheet=None,
        name=constants.DEFAULT_NAME,
        name_columns_by_row=-1,
        name_rows_by_column=-1,
        colnames=None,
        rownames=None,
        transpose_before=False,
        transpose_after=False,
    ):
        """custom initialization functions

        examples::

            >>> import pyexcel as pe
            >>> data = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
            >>> sheet = pe.Sheet(data)
            >>> sheet.row[1]
            [4, 5, 6]
            >>> sheet.row[0:3]
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
            >>> sheet.row += [11, 12, 13]
            >>> sheet.row[3]
            [11, 12, 13]
            >>> sheet.row[0:4] = [0, 0, 0] # set all to zero
            >>> sheet.row[3]
            [0, 0, 0]
            >>> sheet.row[0] = ['a', 'b', 'c'] # set one row
            >>> sheet.row[0]
            ['a', 'b', 'c']
            >>> del sheet.row[0] # delete first row
            >>> sheet.row[0] # now, second row becomes the first
            [0, 0, 0]
            >>> del sheet.row[0:]
            >>> sheet.row[0]  # nothing left
            Traceback (most recent call last):
                ...
            IndexError
        """
        # this get rid of phatom data by not specifying sheet
        if sheet is None:
            sheet = []
        Matrix.__init__(self, sheet)
        self.name = name
        self.__column_names = []
        self.__row_names = []
        self.__row_index = 0
        self.__column_index = 0
        if transpose_before:
            self.transpose()
        self.row = NamedRow(self)
        self.column = NamedColumn(self)
        if name_columns_by_row != -1:
            if colnames:
                raise NotImplementedError(constants.MESSAGE_NOT_IMPLEMENTED_02)
            self.name_columns_by_row(name_columns_by_row)
        else:
            if colnames:
                self.__column_names = make_names_unique(colnames)
        if name_rows_by_column != -1:
            if rownames:
                raise NotImplementedError(constants.MESSAGE_NOT_IMPLEMENTED_02)
            self.name_rows_by_column(name_rows_by_column)
        else:
            if rownames:
                self.__row_names = make_names_unique(rownames)
        if transpose_after:
            self.transpose()

    def clone(self):
        new_sheet = Sheet(
            copy.deepcopy(self.get_internal_array()),
            name=self.name,
            colnames=copy.deepcopy(self.colnames),
            rownames=copy.deepcopy(self.rownames),
        )
        # The headers are already separate from the data, but their positions
        # still determine which incoming row to use when adding columns.
        new_sheet.__row_index = self.__row_index
        new_sheet.__column_index = self.__column_index
        return new_sheet

    def __deepcopy__(self, memo):
        return self.clone()

    def transpose(self):
        self.__row_index, self.__column_index = (
            self.__column_index,
            self.__row_index,
        )
        self.__column_names, self.__row_names = (
            self.__row_names,
            self.__column_names,
        )
        Matrix.transpose(self)

    def name_columns_by_row(self, row_index):
        """Use the elements of a specified row to represent individual columns

        The specified row will be deleted from the data. An empty sheet has no
        such row, so it stays as it is.
        :param row_index: the index of the row that has the column names
        """
        if self._is_empty():
            return
        self.__row_index = row_index
        self.__column_names = make_names_unique(self.row_at(row_index))
        del self.row[row_index]

    def name_rows_by_column(self, column_index):
        """Use the elements of a specified column to represent individual rows

        The specified column will be deleted from the data. An empty sheet has
        no such column, so it stays as it is.
        :param column_index: the index of the column that has the row names
        """
        if self._is_empty():
            return
        self.__column_index = column_index
        self.__row_names = make_names_unique(self.column_at(column_index))
        del self.column[column_index]

    def _is_empty(self):
        return not (
            self.number_of_columns() or self.__column_names or self.__row_names
        )

    def group_rows_by_column(self, column_index_or_name):
        """Group rows with similar column into a two-dimensional array.

        Example::

            >>> import pyexcel as p
            >>> sample_data = [
            ...     ["22/09/2017", "morning"],
            ...     ["22/09/2017", "afternoon"],
            ...     ["23/09/2017", "morning"],
            ...     ["23/09/2017", "afternoon"]
            ... ]
            >>> sheet = p.Sheet(sample_data)
            >>> sheet.group_rows_by_column(0)
            22/09/2017:
            +------------+-----------+
            | 22/09/2017 | morning   |
            +------------+-----------+
            | 22/09/2017 | afternoon |
            +------------+-----------+
            23/09/2017:
            +------------+-----------+
            | 23/09/2017 | morning   |
            +------------+-----------+
            | 23/09/2017 | afternoon |
            +------------+-----------+

        :returns: an instance of a Book
        """
        from pyexcel import Book

        groups = defaultdict(list)

        if isinstance(column_index_or_name, int):
            column_index = column_index_or_name
        else:
            if len(self.colnames) == 0:
                self.name_columns_by_row(0)
            column_index = self.colnames.index(column_index_or_name)
        names = {}
        used_names = set()
        for row in self.rows():
            value = row[column_index]
            # Sheet names are text; equal values, e.g. 1 and 1.0, share one
            # group, but distinct values with the same text, e.g. 1 and
            # "1", must not merge into one sheet.
            if value not in names:
                name = str(value)
                suffix = 2
                candidate = name
                while candidate in used_names:
                    candidate = "%s-%d" % (name, suffix)
                    suffix += 1
                names[value] = candidate
                used_names.add(candidate)
            name = names[value]
            if not groups[name] and self.colnames:
                groups[name].append(self.colnames)
            groups[name].append(row)
        return Book(groups)

    def top(self, lines=5):
        """
        Preview top most 5 rows
        """
        sheet = Sheet(self.row[:lines])
        if len(self.rownames) > 0:
            sheet.rownames = self.__row_names[:lines]
        if len(self.colnames) > 0:
            sheet.colnames = self.__column_names
        return sheet

    def top_left(self, rows=5, columns=5):
        """
        Preview top corner: 5x5
        """
        region = Sheet(self.region((0, 0), (rows, columns)))
        if len(self.__row_names) > 0:
            rownames = self.__row_names[:rows]
            region.rownames = rownames
        if len(self.__column_names) > 0:
            columnnames = self.__column_names[:columns]
            region.colnames = columnnames

        return region

    @property
    def colnames(self):
        """Return column names if any"""
        return self.__column_names

    @colnames.setter
    def colnames(self, value):
        """Set column names"""
        self.__column_names = make_names_unique(value)

    @property
    def rownames(self):
        """Return row names if any"""
        return self.__row_names

    @rownames.setter
    def rownames(self, value):
        """Set row names"""
        self.__row_names = make_names_unique(value)

    def named_column_at(self, name):
        """Get a column by its name"""
        index = name
        if isinstance(index, str):
            index = self.colnames.index(name)
        column_array = self.column_at(index)
        return column_array

    def set_named_column_at(self, name, column_array):
        """
        Take the first row as column names

        Given name to identify the column index, set the column to
        the given array except the column name.
        """
        index = name
        if isinstance(index, str):
            index = self.colnames.index(name)
        self.set_column_at(index, column_array)

    def delete_columns(self, column_indices):
        """Delete one or more columns

        :param list column_indices: a list of column indices
        """
        ncols = (
            len(self.__column_names)
            if len(self.__column_names) > 0
            else self.number_of_columns()
        )
        column_indices = _deletion_indices(column_indices, ncols)
        Matrix.delete_columns(self, column_indices)
        if len(self.__column_names) > 0:
            new_series = [
                self.__column_names[i]
                for i in range(0, len(self.__column_names))
                if i not in column_indices
            ]
            self.__column_names = new_series

    def delete_rows(self, row_indices):
        """Delete one or more rows

        :param list row_indices: a list of row indices
        """
        nrows = (
            len(self.__row_names)
            if len(self.__row_names) > 0
            else self.number_of_rows()
        )
        row_indices = _deletion_indices(row_indices, nrows)
        Matrix.delete_rows(self, row_indices)
        if len(self.__row_names) > 0:
            new_series = [
                self.__row_names[i]
                for i in range(0, len(self.__row_names))
                if i not in row_indices
            ]
            self.__row_names = new_series

    def delete_named_column_at(self, name):
        """Delete one column by name or index.

        Other column names and all row names are preserved.
        :param str or int name: a column name or index
        """
        if isinstance(name, int):
            self.delete_columns([name])
        else:
            index = self.colnames.index(name)
            self.colnames.pop(index)
            Matrix.delete_columns(self, [index])

    def named_row_at(self, name):
        """Get a row by its name"""
        index = name
        index = self.rownames.index(name)
        row_array = self.row_at(index)
        return row_array

    def set_named_row_at(self, name, row_array):
        """
        Take the first column as row names

        Given name to identify the row index, set the row to
        the given array except the row name.
        """
        index = name
        if isinstance(index, str):
            index = self.rownames.index(name)
        self.set_row_at(index, row_array)

    def delete_named_row_at(self, name):
        """Delete one row by name or index.

        Other row names and all column names are preserved.
        :param str or int name: a row name or index
        """
        if isinstance(name, int):
            self.delete_rows([name])
        else:
            index = self.rownames.index(name)
            self.rownames.pop(index)
            Matrix.delete_rows(self, [index])

    def extend_rows(self, rows):
        """Take ordereddict to extend named rows

        :param ordereddist/list rows: a list of rows.
        """
        if isinstance(rows, dict):
            size = self.number_of_rows()
            Matrix.extend_rows(self, list(rows.values()))
            self.rownames = _extended_names(self.rownames, size, rows)
        elif len(self.rownames) > 0:
            raise TypeError(
                constants.MESSAGE_DATA_ERROR_ORDEREDDICT_IS_EXPECTED,
            )
        else:
            Matrix.extend_rows(self, rows)

    def extend_columns_with_rows(self, rows, column_names=None):
        """Put rows on the right most side of the data

        When this sheet has column names, the incoming column names
        come from ``column_names`` if given, otherwise from the row
        of ``rows`` at the position the names were taken from (the
        first row when the names were supplied externally). The
        caller's ``rows`` are left unchanged.
        """
        rows = list(rows)
        if len(self.colnames) > 0:
            if column_names is None:
                column_names = rows.pop(self.__row_index)
            self.colnames = _extended_names(
                self.colnames, self.number_of_columns(), column_names
            )
        Matrix.extend_columns_with_rows(self, rows)

    def extend_columns(self, columns):
        """Take ordereddict to extend named columns

        :param ordereddist/list columns: a list of columns
        """
        if isinstance(columns, dict):
            size = self.number_of_columns()
            Matrix.extend_columns(self, list(columns.values()))
            self.colnames = _extended_names(self.colnames, size, columns)
        elif len(self.colnames) > 0:
            raise TypeError(
                constants.MESSAGE_DATA_ERROR_ORDEREDDICT_IS_EXPECTED,
            )
        else:
            Matrix.extend_columns(self, columns)

    def to_array(self):
        """Return the filtered rows, leaving missing row names blank."""
        if self.rownames:
            names = chain(self.rownames, repeat(constants.DEFAULT_NA))
            ret = [[name] + row for name, row in zip(names, self.rows())]
        else:
            ret = list(self.rows())
        if len(self.colnames) > 0:
            if len(self.rownames) > 0:
                ret.insert(0, [constants.DEFAULT_NA] + self.colnames)
            else:
                ret.insert(0, self.colnames)
        return ret

    def to_records(self, custom_headers=None):
        """
        Yield one dictionary per row using column names as keys.
        If only rows are named, yield one dictionary per column instead.
        Custom headers replace the keys for every record, even when
        supplied as an iterator.
        """
        if self.colnames:
            headers = custom_headers or self.colnames
            records = self.rows()
            width = self.number_of_columns()
        elif self.rownames:
            headers = custom_headers or self.rownames
            records = self.columns()
            width = self.number_of_rows()
        elif self._is_empty():
            return
        else:
            raise ValueError(constants.MESSAGE_DATA_ERROR_NO_SERIES)

        if isinstance(headers, Iterator):
            headers = tuple(islice(headers, width))
        for values in records:
            yield OrderedDict(zip(headers, values))

    def project(self, new_ordered_columns, exclusion=False):
        """
        Rearrange the sheet.

        :ivar new_ordered_columns: new columns
        :ivar exclusion: to exclude named column or not. defaults to False

        Example::

           >>> sheet = Sheet(
           ... [["A", "B", "C"], [1, 2, 3], [11, 22, 33], [111, 222, 333]],
           ... name_columns_by_row=0)
           >>> sheet.project(["B", "A", "C"])
           pyexcel sheet:
           +-----+-----+-----+
           |  B  |  A  |  C  |
           +=====+=====+=====+
           | 2   | 1   | 3   |
           +-----+-----+-----+
           | 22  | 11  | 33  |
           +-----+-----+-----+
           | 222 | 111 | 333 |
           +-----+-----+-----+
           >>> sheet.project(["B", "C"])
           pyexcel sheet:
           +-----+-----+
           |  B  |  C  |
           +=====+=====+
           | 2   | 3   |
           +-----+-----+
           | 22  | 33  |
           +-----+-----+
           | 222 | 333 |
           +-----+-----+
           >>> sheet.project(["B", "C"], exclusion=True)
           pyexcel sheet:
           +-----+
           |  A  |
           +=====+
           | 1   |
           +-----+
           | 11  |
           +-----+
           | 111 |
           +-----+

        """
        from pyexcel import get_array

        the_dict = self.to_dict()
        new_dict = OrderedDict()
        if exclusion:
            # A membership check can exhaust an iterator on the first column.
            if isinstance(new_ordered_columns, Iterator):
                new_ordered_columns = set(new_ordered_columns)
            for column in the_dict.keys():
                if column not in new_ordered_columns:
                    new_dict[column] = the_dict[column]
        else:
            for column in new_ordered_columns:
                new_dict[column] = the_dict[column]

        if new_dict:
            array = get_array(adict=new_dict)
        else:
            # The dictionary reader needs a first column to infer the shape.
            array = [[] for _ in self.row_range()]
        return Sheet(
            array,
            name=self.name,
            name_columns_by_row=0,
            rownames=self.rownames[:] if self.colnames else None,
        )

    def to_dict(self, row=False):
        """Returns a dictionary"""
        the_dict = OrderedDict()
        if len(self.colnames) > 0 and row is False:
            for column in self.named_columns():
                the_dict.update(column)
        elif len(self.rownames) > 0:
            for row in self.named_rows():
                the_dict.update(row)
        elif not self._is_empty():
            raise NotImplementedError("Not implemented")
        return the_dict

    def named_rows(self):
        """iterate rows using row names"""
        for row_name in self.__row_names:
            try:
                yield {row_name: self.row[row_name]}
            except IndexError:
                yield {row_name: []}

    def named_columns(self):
        """iterate rows using column names"""
        for column_name in self.__column_names:
            try:
                yield {column_name: self.column[column_name]}
            except IndexError:
                yield {column_name: []}

    @property
    def content(self):
        """
        Plain representation without headers
        """
        content = self.get_texttable(write_title=False)
        return _RepresentedString(content)

    # python magic methods

    def __getitem__(self, aset):
        if isinstance(aset, tuple):
            if isinstance(aset[0], str):
                row = self.rownames.index(aset[0])
            else:
                row = aset[0]

            if isinstance(aset[1], str):
                column = self.colnames.index(aset[1])
            else:
                column = aset[1]
            return self.cell_value(row, column)
        return super().__getitem__(aset)

    def __setitem__(self, aset, c):
        if isinstance(aset, tuple):
            if isinstance(aset[0], str):
                row = self.rownames.index(aset[0])
            else:
                row = aset[0]

            if isinstance(aset[1], str):
                column = self.colnames.index(aset[1])
            else:
                column = aset[1]
            self.cell_value(row, column, c)
        else:
            super().__setitem__(aset, c)

    def __len__(self):
        return self.number_of_rows()


class _RepresentedString:
    """present in text"""

    def __init__(self, text):
        self.text = text

    def __repr__(self):
        return self.text

    def __str__(self):
        return self.text


def make_names_unique(alist):
    """Append the number of occurrences to duplicated names"""
    normalized = []
    for item in alist:
        if not compact.is_string(type(item)):
            item = str(item)
        normalized.append(item.strip())

    return _deduplicate_names(normalized)


def _deduplicate_names(names):
    """Suffix repeated keys without taking names from later columns."""
    reserved = set(names)
    if len(reserved) == len(names):
        return names

    duplicates = {}
    new_names = []
    for item in names:
        if item in duplicates:
            suffix = duplicates[item] + 1
            candidate = "%s-%d" % (item, suffix)
            while candidate in reserved:
                suffix += 1
                candidate = "%s-%d" % (item, suffix)
            duplicates[item] = suffix
            reserved.add(candidate)
            new_names.append(candidate)
        else:
            duplicates[item] = 0
            new_names.append(item)
    return new_names
