from datetime import date

import pytest
from pyexcel import Sheet


@pytest.mark.parametrize("column", [0, -2])
def test_grouping_by_index_matches_named_column(column):
    sheet = Sheet(
        [["kind", "value"], ["x", 1], ["y", 2], ["x", 3]],
        name_columns_by_row=0,
    )
    expected = sheet.group_rows_by_column("kind").to_dict()
    assert sheet.group_rows_by_column(column).to_dict() == expected
    assert list(expected) == ["x", "y"]
    assert expected["x"] == [["kind", "value"], ["x", 1], ["x", 3]]


def test_grouping_without_labels_preserves_data_rows():
    sheet = Sheet([["x", 1], ["y", 2], ["x", 3]])
    assert sheet.group_rows_by_column(0).to_dict() == {
        "x": [["x", 1], ["x", 3]],
        "y": [["y", 2]],
    }


def test_grouping_by_index_uses_data_columns_with_row_names():
    sheet = Sheet([["x", 1], ["x", 2]], rownames=["first", "second"])
    assert sheet.group_rows_by_column(0).to_dict() == {
        "x": [["x", 1], ["x", 2]]
    }


def test_header_only_sheet_has_no_groups():
    sheet = Sheet([["kind", "value"]], name_columns_by_row=0)
    assert sheet.group_rows_by_column(0).to_dict() == {}


@pytest.mark.parametrize(
    "values, names",
    [
        ([1, 2, 1], ["1", "2"]),
        ([1, 2.5, 1.0], ["1", "2.5"]),
        ([True, False, True], ["True", "False"]),
        (
            [date(2026, 1, 2), date(2026, 1, 3), date(2026, 1, 2)],
            ["2026-01-02", "2026-01-03"],
        ),
    ],
)
def test_grouping_by_values_that_are_not_text(values, names):
    a, b, c = values
    sheet = Sheet(
        [["kind", "value"], [a, 1], [b, 2], [c, 3]],
        name_columns_by_row=0,
    )
    book = sheet.group_rows_by_column("kind")
    assert book.sheet_names() == names
    assert book.to_dict() == {
        names[0]: [["kind", "value"], [a, 1], [c, 3]],
        names[1]: [["kind", "value"], [b, 2]],
    }


def test_grouping_distinct_values_with_same_text_name_do_not_merge():
    """1 and "1" are different groups even though both name a sheet "1"."""
    sheet = Sheet([[1, "a"], ["1", "b"], [1.0, "c"], ["1-2", "d"]])
    book = sheet.group_rows_by_column(0)
    assert book.sheet_names() == ["1", "1-2", "1-2-2"]
    assert book.to_dict() == {
        "1": [[1, "a"], [1.0, "c"]],
        "1-2": [["1", "b"]],
        "1-2-2": [["1-2", "d"]],
    }
