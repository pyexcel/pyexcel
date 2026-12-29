import csv
from io import StringIO

from pyexcel import Sheet


def test_export_rows_added_after_naming():
    sheet = Sheet(
        [["A", 1], ["B", 2]],
        rownames=["first", "second"],
        colnames=["sku", "qty"],
    )
    sheet.set_column_at(1, [3, 4, 5, 6])

    assert sheet.to_array() == [
        ["", "sku", "qty"],
        ["first", "A", 3],
        ["second", "B", 4],
        ["", "", 5],
        ["", "", 6],
    ]
    assert sheet.rownames == ["first", "second"]


def test_csv_keeps_rows_without_a_name():
    sheet = Sheet([["A"], ["B"]], rownames=["first"])

    assert list(csv.reader(StringIO(sheet.csv))) == [["first", "A"], ["", "B"]]


def test_extra_names_do_not_create_rows():
    sheet = Sheet([["A"]], rownames=["first", "unused"])

    assert sheet.to_array() == [["first", "A"]]
