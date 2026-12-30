import operator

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


@pytest.mark.parametrize("add", [operator.add, operator.iadd])
def test_adding_a_sheet_skips_occupied_suffixes(monkeypatch, add):
    monkeypatch.setattr(p.book, "LOCAL_UUID", 0)
    book = p.Book({"sales": [[1]], "sales_1": [[2]], "sales_2": [[3]]})

    result = add(book, p.Sheet([[4]], name="sales"))

    assert list(result.to_dict().items()) == [
        ("sales", [[1]]),
        ("sales_1", [[2]]),
        ("sales_2", [[3]]),
        ("sales_3", [[4]]),
    ]


def test_adding_a_book_retries_with_the_original_sheet_name(monkeypatch):
    monkeypatch.setattr(p.book, "LOCAL_UUID", 0)
    book = p.Book({"January": [[1]], "sales_1": [[2]]})

    book += p.Book({"sales": [[3]]}, filename="January")

    assert book.sheet_names() == ["January", "sales_1", "sales_2"]
    assert book.sales_1.array == [[2]]
    assert book.sales_2.array == [[3]]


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
