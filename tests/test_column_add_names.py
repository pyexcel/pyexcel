import pytest
import pyexcel as p

OTHER = [["Column 4"], [10], [11]]


def named_by_argument():
    return p.Sheet([[1], [2]], colnames=["Column 1"])


def named_by_attribute():
    sheet = p.Sheet([[1], [2]])
    sheet.colnames = ["Column 1"]
    return sheet


def named_by_row():
    return p.Sheet([["Column 1"], [1], [2]], name_columns_by_row=0)


@pytest.mark.parametrize(
    "make_sheet", [named_by_argument, named_by_attribute, named_by_row]
)
def test_column_add_takes_names_from_first_row(make_sheet):
    expected = [["Column 1", "Column 4"], [1, 10], [2, 11]]

    assert (make_sheet().column + p.Sheet(OTHER)).to_array() == expected

    sheet = make_sheet()
    sheet.column += p.Sheet(OTHER)
    assert sheet.to_array() == expected


def test_column_add_keeps_header_row_position():
    sheet = p.Sheet([[0], ["Column 1"], [1]], name_columns_by_row=1)
    other = p.Sheet([[10], ["Column 4"], [11]])

    combined = sheet.column + other

    assert combined.to_array() == [["Column 1", "Column 4"], [0, 10], [1, 11]]
