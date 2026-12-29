import pytest

from pyexcel import Sheet


def column_sheet():
    return Sheet([["a", "b"], [1, 2], [3, 4]], name_columns_by_row=0)


def row_sheet():
    return Sheet([["x", 1], ["y", 2]], name_rows_by_column=0)


@pytest.mark.parametrize(
    "extend",
    [
        lambda sheet, data: sheet.extend_columns(data),
        lambda sheet, data: sheet.column.__iadd__(data)._ref,
        lambda sheet, data: sheet.column + data,
    ],
)
def test_extend_named_columns_with_plain_dict(extend):
    sheet = column_sheet()

    result = extend(sheet, {"d": [5, 6], "c": [7, 8]}) or sheet

    assert result.colnames == ["a", "b", "d", "c"]
    assert result.to_array() == [
        ["a", "b", "d", "c"],
        [1, 2, 5, 7],
        [3, 4, 6, 8],
    ]


@pytest.mark.parametrize(
    "extend",
    [
        lambda sheet, data: sheet.extend_rows(data),
        lambda sheet, data: sheet.row.__iadd__(data)._ref,
        lambda sheet, data: sheet.row + data,
    ],
)
def test_extend_named_rows_with_plain_dict(extend):
    sheet = row_sheet()

    result = extend(sheet, {"w": [3], "z": [4]}) or sheet

    assert result.rownames == ["x", "y", "w", "z"]
    assert result.to_array() == [["x", 1], ["y", 2], ["w", 3], ["z", 4]]


def test_extend_columns_preserves_duplicate_labels_in_exports():
    sheet = Sheet([["amount", "amount-1"], [100, 20]], name_columns_by_row=0)

    sheet.extend_columns({"amount": [30]})

    assert list(sheet.to_records()) == [
        {"amount": 100, "amount-1": 20, "amount-2": 30}
    ]
    assert sheet.to_dict() == {
        "amount": [100],
        "amount-1": [20],
        "amount-2": [30],
    }


def test_extend_rows_preserves_duplicate_labels_in_exports():
    sheet = row_sheet()

    sheet.row += {"x": [3], "x-1": [4]}

    assert sheet.rownames == ["x", "y", "x-2", "x-1"]
    assert sheet.to_dict(row=True) == {
        "x": [1],
        "y": [2],
        "x-2": [3],
        "x-1": [4],
    }
