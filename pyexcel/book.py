"""
pyexcel.book
~~~~~~~~~~~~~~~~~~~

Excel book

:copyright: (c) 2014-2026 by C Wang
:license: New BSD License, see LICENSE for more details
"""

from pyexcel.sheet import Sheet
from pyexcel._compact import OrderedDict
from pyexcel.internal.meta import BookMeta
from pyexcel.internal.common import SheetIterator, set_sheet_attribute

LOCAL_UUID = 0


class Book(BookMeta):
    """
    Read an excel book that has one or more sheets

    For csv file, there will be just one sheet
    """

    # a sheet can have one of these names, but must not replace them
    OWN_ATTRIBUTES = ("filename",)

    def __init__(self, sheets=None, filename="memory", path=None):
        """
        Book constructor

        Selecting a specific book according to filename extension

        :param sheets: a dictionary of data
        :param filename: the physical file
        :param path: the relative path or absolute path
        :param keywords: additional parameters to be passed on
        """
        self.filename = None
        self.__path = None
        self.__sheets = OrderedDict()
        self.init(sheets=sheets, filename=filename, path=path)

    def init(self, sheets=None, filename="memory", path=None):
        """independent function so that it could be called multiple times"""
        self.__path = path
        self.filename = filename
        if sheets is None:
            return
        self.load_from_sheets(sheets)
        # the new content replaces the old sheets, which can be read until now
        new_names = list(sheets.keys())
        for name in new_names:
            self.__sheets.move_to_end(name)
        for name in self.sheet_names():
            if name not in new_names:
                self.remove_sheet(name)

    def load_from_sheets(self, sheets):
        """
        Load content from existing sheets

        :param dict sheets: a dictionary of sheets. Each sheet is
                            a list of lists
        """
        if sheets is None:
            return
        for name in sheets.keys():
            value = sheets[name]
            if isinstance(value, Sheet):
                sheet = value
                sheet.name = name
            else:
                # array
                sheet = Sheet(value, name)
            self._store_sheet(name, sheet)

    def _store_sheet(self, name, sheet):
        # this sheets keep sheet order
        self.__sheets[name] = sheet
        # this provide the convenience of access the sheet
        set_sheet_attribute(self, name.replace(" ", "_"), sheet)

    def __iter__(self):
        return SheetIterator(self)

    def __len__(self):
        return len(self.__sheets)

    def sort_sheets(self, key=None, reverse=False):
        sorted_sheet_names = sorted(
            self.__sheets.keys(), key=key, reverse=reverse
        )
        self.__sheets = OrderedDict(
            (sheet_name, self.__sheets[sheet_name])
            for sheet_name in sorted_sheet_names
        )

    def number_of_sheets(self):
        """
        Return the number of sheets
        """
        return len(self)

    def sheet_names(self):
        """
        Return all sheet names
        """
        return list(self.__sheets.keys())

    def sheet_by_name(self, name):
        """
        Get the sheet with the specified name
        """
        return self.__sheets[name]

    def sheet_by_index(self, index):
        """
        Get the sheet with the specified index
        """
        sheet_names = self.sheet_names()
        if index < len(sheet_names):
            sheet_name = sheet_names[index]
            return self.sheet_by_name(sheet_name)

    def remove_sheet(self, sheet):
        """
        Remove a sheet
        """
        if isinstance(sheet, int):
            sheet = self.sheet_names()[sheet]
        elif not isinstance(sheet, str):
            raise TypeError

        removed = self.__sheets.pop(sheet)
        alias = sheet.replace(" ", "_")
        if self.__dict__.get(alias) is removed:
            del self.__dict__[alias]
            # Different sheet names can share an attribute, e.g. A B and A_B.
            if "_" in alias:
                for name in reversed(self.__sheets):
                    if name.replace(" ", "_") == alias:
                        self.__dict__[alias] = self.__sheets[name]
                        break

    def __getitem__(self, key):
        """Override operator[]"""
        if isinstance(key, int):
            return self.sheet_by_index(key)
        return self.sheet_by_name(key)

    def __delitem__(self, other):
        """
        Override del book[index]
        """
        self.remove_sheet(other)
        return self

    def __add__(self, other):
        """
        Override operator +

        example::

            book3 = book1 + book2
            book3 = book1 + book2["Sheet 1"]

        """
        content = OrderedDict()
        current_dict = self.to_dict()
        if len(current_dict) == 1:
            for single_key in current_dict.keys():
                new_key = f"{self.filename}_{single_key}"
                content[new_key] = current_dict[single_key]
        else:
            content.update(current_dict)
        if isinstance(other, Book):
            other_dict = other.to_dict()
            for key in other_dict.keys():
                preferred = (
                    f"{other.filename}_{key}" if len(other_dict) == 1 else key
                )
                new_key = _unique_key(preferred, content, base=key)
                content[new_key] = other_dict[key]
        elif isinstance(other, Sheet):
            new_key = _unique_key(other.name, content)
            content[new_key] = other.array
        else:
            raise TypeError
        output = Book()
        output.load_from_sheets(content)
        return output

    def __iadd__(self, other):
        """
        Operator overloading +=

        example::

            book += book2
            book += book2["Sheet1"]

        """
        if isinstance(other, Book):
            names = other.sheet_names()
            for name in names:
                preferred = other.filename if len(names) == 1 else name
                new_key = _unique_key(preferred, self.__sheets, base=name)
                self._store_sheet(new_key, Sheet(other[name].array, new_key))
        elif isinstance(other, Sheet):
            self._add_a_sheet(other)
        else:
            raise TypeError
        return self

    def _add_a_sheet(self, sheet):
        """
        Add a sheet to the book

        :param sheet: an instance of Sheet
        """
        new_key = _unique_key(sheet.name, self.__sheets)
        self._store_sheet(new_key, Sheet(sheet.array, new_key))

    def to_dict(self):
        """Convert the book to a dictionary"""
        the_dict = OrderedDict()
        for sheet in self:
            the_dict.update({sheet.name: sheet.array})
        return the_dict


def to_book(bookstream):
    """Convert a bookstream to Book"""
    if isinstance(bookstream, Book):
        return bookstream
    return Book(
        bookstream.to_dict(),
        filename=bookstream.filename,
        path=bookstream.path,
    )


def local_uuid():
    """create home made uuid"""
    global LOCAL_UUID
    LOCAL_UUID = LOCAL_UUID + 1
    return LOCAL_UUID


def _unique_key(preferred, existing, base=None):
    """Return preferred if not in existing, else return base (or preferred) s
    uffixed with a local uuid."""
    if base is None:
        base = preferred
    if preferred in existing:
        return f"{base}_{local_uuid()}"
    return preferred
