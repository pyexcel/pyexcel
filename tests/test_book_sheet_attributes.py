import pytest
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


@pytest.mark.parametrize(
    "name",
    ["sheets", "name_array", "filename", "path", "to_dict", "sheet_names"],
)
def test_a_sheet_can_have_the_name_of_a_book_attribute(tmp_path, name):
    content = {name: [[1]], "other": [[2]]}
    file_name = str(tmp_path / "test.xlsx")
    pe.save_book_as(bookdict=content, dest_file_name=file_name)

    assert pe.get_book_dict(file_name=file_name) == content
    book = pe.get_book(file_name=file_name)
    assert book.filename == "test.xlsx"
    assert sorted(book.sheet_names()) == sorted(content)
    assert book[name].to_array() == [[1]]
    assert book.other is book["other"]
    stream = pe.iget_book(file_name=file_name)
    assert sorted(stream.sheet_names()) == sorted(content)
    pe.free_resources()
