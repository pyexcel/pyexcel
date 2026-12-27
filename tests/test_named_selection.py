import pytest
from pyexcel import Sheet


@pytest.mark.parametrize(
    "indices", [("c", "a"), ["c", "a"], (2, 0), [-1, -3], (-1, 0, 2, -5)]
)
def test_select_columns_keeps_matching_data_in_sheet_order(indices):
    sheet = Sheet([[0, 1, 2], [3, 4, 5]], colnames=["a", "b", "c"])

    sheet.column.select(indices)

    assert sheet.colnames == ["a", "c"]
    assert sheet.get_internal_array() == [[0, 2], [3, 5]]


@pytest.mark.parametrize(
    "indices", [("z", "x"), ["z", "x"], (2, 0), (-1, -3), [-1, 0, 2, -5]]
)
def test_select_rows_keeps_matching_data_in_sheet_order(indices):
    sheet = Sheet([[0, 1], [2, 3], [4, 5]], rownames=["x", "y", "z"])

    sheet.row.select(indices)

    assert sheet.rownames == ["x", "z"]
    assert sheet.get_internal_array() == [[0, 1], [4, 5]]


@pytest.mark.parametrize("axis", ["row", "column"])
def test_unknown_name_in_tuple_leaves_sheet_unchanged(axis):
    sheet = Sheet([[0, 1], [2, 3]], rownames=["a", "b"], colnames=["a", "b"])

    with pytest.raises(ValueError):
        getattr(sheet, axis).select(("a", "missing"))

    assert sheet.rownames == sheet.colnames == ["a", "b"]
    assert sheet.get_internal_array() == [[0, 1], [2, 3]]


@pytest.mark.parametrize("axis", ["row", "column"])
@pytest.mark.parametrize("indices", [(), []])
def test_empty_selection_selects_nothing(axis, indices):
    sheet = Sheet([[1]], rownames=["a"], colnames=["b"])

    getattr(sheet, axis).select(indices)

    assert (sheet.rownames if axis == "row" else sheet.colnames) == []


def test_select_with_iterators():
    sheet = Sheet([[0, 1], [2, 3]], rownames=["x", "y"], colnames=["a", "b"])

    sheet.row.select(iter([-1]))
    sheet.column.select(iter(["a"]))

    assert sheet.rownames == ["y"]
    assert sheet.colnames == ["a"]
    assert sheet.get_internal_array() == [[2]]


def test_select_preserves_a_single_name():
    sheet = Sheet([[0, 1]], colnames=["first", "last"])

    sheet.column.select("last")

    assert sheet.colnames == ["last"]
    assert sheet.get_internal_array() == [[1]]
