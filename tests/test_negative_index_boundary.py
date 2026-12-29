import pytest
from pyexcel import Sheet


@pytest.mark.parametrize(
    "data", [[[1]], [[1, 2, 3]], [[1], [2], [3]], [[1, 2], [3, 4], [5, 6]]]
)
@pytest.mark.parametrize("axis", ["row", "column"])
@pytest.mark.parametrize("method_access", [False, True])
def test_negative_indices_match_positive_indices(data, axis, method_access):
    sheet = Sheet(data)
    accessor = getattr(sheet, axis)
    size = len(data) if axis == "row" else len(data[0])
    for positive in range(size):
        if method_access:
            read = getattr(sheet, axis + "_at")
            assert read(positive - size) == read(positive)
        else:
            assert accessor[positive - size] == accessor[positive]


@pytest.mark.parametrize("axis", ["row", "column"])
def test_negative_index_outside_axis_still_raises(axis):
    sheet = Sheet([[1, 2], [3, 4]])
    with pytest.raises(IndexError):
        getattr(sheet, axis)[-3]


@pytest.mark.parametrize("axis", ["row", "column"])
def test_negative_index_on_empty_sheet_still_raises(axis):
    with pytest.raises(IndexError):
        getattr(Sheet(), axis)[-1]


def test_first_row_selected_by_negative_index_remains_a_copy():
    sheet = Sheet([[1, 2], [3, 4]])
    row = sheet.row[-2]
    row[0] = 99
    assert sheet.row[0] == [1, 2]


@pytest.mark.parametrize("axis", ["row", "column"])
@pytest.mark.parametrize("named", [False, True])
def test_delete_ignores_indices_before_the_first_item(axis, named):
    names = {"rownames": ["a", "b"], "colnames": ["x", "y"]} if named else {}
    sheet = Sheet([[1, 2], [3, 4]], **names)
    accessor = getattr(sheet, axis)
    del accessor[-3]
    assert list(sheet.rows()) == [[1, 2], [3, 4]]

    del accessor[-3, -2]
    assert list(sheet.rows()) == ([[3, 4]] if axis == "row" else [[2], [4]])
    if named:
        assert sheet.rownames == (["b"] if axis == "row" else ["a", "b"])
        assert sheet.colnames == (["x", "y"] if axis == "row" else ["y"])


def test_negative_column_assignment_extends_sheet():
    sheet = Sheet([[1, 2], [3, 4]])
    sheet.column[-1] = [5, 6, 7, 8]
    assert sheet.array == [[1, 5], [3, 6], ["", 7], ["", 8]]


@pytest.mark.parametrize("index", [-1, -2, -3])
@pytest.mark.parametrize("values", [[7], [7, 8, 9]])
def test_set_negative_column_with_offset_matches_positive(index, values):
    sheet = Sheet([[1, 2, 3], [4, 5, 6]])
    expected = Sheet([[1, 2, 3], [4, 5, 6]])
    sheet.set_column_at(index, values, starting=1)
    expected.set_column_at(index + 3, values, starting=1)
    assert sheet.array == expected.array


@pytest.mark.parametrize("values", [[], [5, 6, 7]])
def test_column_assignment_below_lower_bound_leaves_sheet_unchanged(values):
    sheet = Sheet([[1, 2], [3, 4]])
    with pytest.raises(IndexError):
        sheet.column[-3] = values
    assert sheet.array == [[1, 2], [3, 4]]


@pytest.mark.parametrize(
    "starting, expected",
    [
        (-1, [["A", 1], ["B", 2], ["C", 10], ["", 20], ["", 30], ["", 40]]),
        (-2, [["A", 1], ["B", 10], ["C", 20], ["", 30], ["", 40]]),
        (-3, [["A", 10], ["B", 20], ["C", 30], ["", 40]]),
    ],
)
def test_set_column_negative_start(starting, expected):
    sheet = Sheet([["A", 1], ["B", 2], ["C", 3]])

    sheet.set_column_at(-1, [10, 20, 30, 40], starting=starting)

    assert sheet.array == expected


@pytest.mark.parametrize("values", [[], [3]])
def test_set_column_start_before_first_row(values):
    sheet = Sheet([[1], [2]])
    with pytest.raises(IndexError):
        sheet.set_column_at(0, values, starting=-3)
    assert sheet.array == [[1], [2]]
