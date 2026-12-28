import pyexcel as pe


def test_top_keeps_row_names():
    sheet = pe.Sheet(
        [["", "X", "Y"], ["a", 1, 2], ["b", 3, 4], ["c", 5, 6]],
        name_columns_by_row=0,
        name_rows_by_column=0,
    )

    top = sheet.top(2)

    assert top.rownames == ["a", "b"]
    assert top.colnames == ["X", "Y"]
    assert top.to_array() == sheet.top_left(2, 2).to_array()


def test_top_with_row_names_only():
    sheet = pe.Sheet([["a", 1], ["b", 2]], name_rows_by_column=0)

    assert sheet.top(1).to_array() == [["a", 1]]
    assert sheet.top().to_array() == [["a", 1], ["b", 2]]
