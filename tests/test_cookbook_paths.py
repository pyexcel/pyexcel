import pytest
import pyexcel as pe
from pyexcel import cookbook


@pytest.fixture(params=[str, lambda path: path], ids=["str", "Path"])
def as_input(request):
    return request.param


@pytest.fixture
def book_file(tmp_path):
    path = tmp_path / "book.xls"
    pe.save_book_as(
        bookdict={"A": [[1, 2]], "B": [[3, 4]]}, dest_file_name=str(path)
    )
    return path


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "data.csv"
    pe.save_as(array=[["X", "Y"], [1, 2]], dest_file_name=str(path))
    return path


def test_split_a_book_in_a_folder(book_file, as_input):
    cookbook.split_a_book(as_input(book_file))

    for name, expected in (("A", [[1, 2]]), ("B", [[3, 4]])):
        saved = book_file.with_name(f"{name}_book.xls")
        assert pe.get_array(file_name=str(saved)) == expected


def test_split_a_book_into_a_folder(book_file, tmp_path, as_input):
    folder = tmp_path / "out"
    folder.mkdir()

    cookbook.split_a_book(as_input(book_file), as_input(folder / "s.csv"))

    assert sorted(path.name for path in folder.iterdir()) == [
        "A_s.csv",
        "B_s.csv",
    ]


def test_extract_a_sheet_in_a_folder(book_file, as_input):
    cookbook.extract_a_sheet_from_a_book(as_input(book_file), "B")

    saved = book_file.with_name("B_book.xls")
    assert pe.get_array(file_name=str(saved)) == [[3, 4]]


def test_update_columns_in_a_folder(csv_file, as_input):
    cookbook.update_columns(as_input(csv_file), {"Y": [5]})

    saved = csv_file.with_name("pyexcel_data.csv")
    assert pe.get_array(file_name=str(saved)) == [["X", "Y"], [1, 5]]


def test_update_rows_in_a_folder(csv_file, as_input):
    cookbook.update_rows(as_input(csv_file), {"X": [5]})

    saved = csv_file.with_name("pyexcel_data.csv")
    assert pe.get_array(file_name=str(saved)) == [["X", 5], [1, 2]]
