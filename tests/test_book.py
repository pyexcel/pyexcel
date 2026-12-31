from collections import OrderedDict

import pytest
import pyexcel as p

from .nose_tools import eq_


def test_a_dictionary_of_sheet():
    test_data = [["a", "b"]]

    book_dict = {"test": p.Sheet(test_data)}

    book = p.Book(book_dict)
    eq_(book.test.array, test_data)


def test_book_len():
    test_data = [["a", "b"]]

    book_dict = {"test": p.Sheet(test_data)}

    book = p.Book(book_dict)
    eq_(len(book.test.array), 1)


def test_sheet_ordering():
    test_data = [["a", "b"]]

    book_dict = {"first": test_data, "middle": test_data, "last": test_data}

    book = p.Book(book_dict)
    eq_(book.sheet_names(), ["first", "middle", "last"])


def test_remove_sheet_clears_attribute_by_name_and_index():
    book = p.Book({"Sales Data": [[1]], "Totals": [[2]]})

    book.remove_sheet("Sales Data")
    assert not hasattr(book, "Sales_Data")
    assert book.Totals is book[0]

    del book[-1]
    assert not hasattr(book, "Totals")


def test_remove_sheet_preserves_another_sheet_with_the_same_alias():
    book = p.Book({"Sales Data": [[1]], "Sales_Data": [[2]]})

    del book["Sales Data"]
    assert book.Sales_Data is book["Sales_Data"]


def test_remove_sheet_restores_a_shadowed_sheet():
    book = p.Book({"Sales Data": [[1]], "Sales_Data": [[2]]})

    del book["Sales_Data"]
    assert book.Sales_Data is book["Sales Data"]


@pytest.mark.parametrize(
    "key, error",
    [
        (2, IndexError),
        (-2, IndexError),
        ("Missing", KeyError),
        (None, TypeError),
    ],
)
def test_invalid_sheet_removal_keeps_attributes(key, error):
    book = p.Book({"Sales": [[1]]})
    with pytest.raises(error):
        book.remove_sheet(key)
    assert book.Sales is book["Sales"]


def test_assigning_bookdict_replaces_existing_sheets():
    book = p.Book({"Old": [[1, 2]]})

    book.bookdict = {"New": [[3, 4]]}
    assert book.sheet_names() == ["New"]
    assert book.New is book["New"]
    assert book.New.array == [[3, 4]]
    assert not hasattr(book, "Old")


def test_assigning_bookdict_replaces_overlapping_and_removed_sheets():
    book = p.Book({"A": [[1]], "B": [[2]]})

    book.bookdict = {"A": [[9]]}
    assert book.sheet_names() == ["A"]
    assert book.A.array == [[9]]
    assert not hasattr(book, "B")


def test_assigning_bookdict_can_read_the_old_sheets():
    book = p.Book({"A": [[1]], "B": [[2]]})

    def rows():
        yield [book.B[0, 0] + 8]

    book.bookdict = OrderedDict([("C", rows()), ("A", [[3]])])
    assert book.sheet_names() == ["C", "A"]
    assert book.C.array == [[10]]
    assert not hasattr(book, "B")
