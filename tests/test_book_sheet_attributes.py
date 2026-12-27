import pyexcel as pe


def test_sheets_of_an_added_book_are_attributes():
    book = pe.Book({"A": [[1]]})
    book += pe.Book({"B": [[2]], "C 1": [[3]]})

    assert book.B is book["B"]
    assert book.C_1 is book["C 1"]
    assert book.A.to_array() == [[1]]


def test_an_added_sheet_is_an_attribute():
    book = pe.Book({"A": [[1]]})
    book += pe.Sheet([[2]], name="B")

    assert book.B is book["B"]

    del book["B"]
    assert not hasattr(book, "B")
