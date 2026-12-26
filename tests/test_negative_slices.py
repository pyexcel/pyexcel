import pytest
import pyexcel as p

NEGATIVE_SLICES = [
    slice(None, None, -1),
    slice(2, 0, -1),
    slice(None, 0, -2),
    slice(-2, None),
    slice(-1, None),
    slice(None, -1),
    slice(None, -3),
    slice(None, -10),
    slice(-10, None),
    slice(-3, -1),
    slice(1, -1),
    slice(-1, -2),
    slice(-1, 1),
]

DATA = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


def make_sheet():
    return p.Sheet([row[:] for row in DATA])


@pytest.mark.parametrize("aslice", NEGATIVE_SLICES)
def test_read_negative_slice(aslice):
    columns = [list(column) for column in zip(*DATA)]

    assert make_sheet().row[aslice] == DATA[aslice]
    assert make_sheet().column[aslice] == columns[aslice]


@pytest.mark.parametrize("aslice", NEGATIVE_SLICES)
def test_delete_negative_row_slice(aslice):
    expected = [row[:] for row in DATA]
    del expected[aslice]

    sheet = make_sheet()
    del sheet.row[aslice]

    assert sheet.array == expected


@pytest.mark.parametrize("aslice", NEGATIVE_SLICES)
def test_delete_negative_column_slice(aslice):
    expected = [row[:] for row in DATA]
    for row in expected:
        del row[aslice]

    sheet = make_sheet()
    del sheet.column[aslice]

    # a sheet with no columns left still holds its empty rows
    assert sheet.array == expected


def test_set_negative_slice():
    sheet = make_sheet()

    sheet.row[-2:] = [0, 0, 0]
    assert sheet.array == [[1, 2, 3], [0, 0, 0], [0, 0, 0]]

    sheet.column[-1:] = [9, 9, 9]
    assert sheet.array == [[1, 2, 9], [0, 0, 9], [0, 0, 9]]


def test_zero_slice_step_does_not_delete_rows_or_columns():
    sheet = make_sheet()

    with pytest.raises(ValueError, match="slice step cannot be zero"):
        del sheet.row[::0]
    with pytest.raises(ValueError, match="slice step cannot be zero"):
        del sheet.column[::0]

    assert sheet.array == DATA
