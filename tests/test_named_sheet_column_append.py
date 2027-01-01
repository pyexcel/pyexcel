import copy

from pyexcel import Sheet


def test_appending_named_sheet_keeps_its_first_data_row():
    sheet = Sheet(
        [["A", "B"], [1, 2], [3, 4]],
        name_columns_by_row=0,
    )
    extra = Sheet([["C"], [10], [20]], name_columns_by_row=0)

    sheet.column += extra

    assert sheet.colnames == ["A", "B", "C"]
    assert sheet.column["C"] == [10, 20]
    assert sheet.to_array() == [
        ["A", "B", "C"],
        [1, 2, 10],
        [3, 4, 20],
    ]


def test_adding_named_sheet_keeps_its_first_data_row():
    sheet = Sheet(
        [["A", "B"], [1, 2], [3, 4]],
        name_columns_by_row=0,
    )
    extra = Sheet([["C"], [10], [20]], name_columns_by_row=0)

    combined = sheet.column + extra

    assert combined.colnames == ["A", "B", "C"]
    assert combined.column["C"] == [10, 20]
    assert sheet.colnames == ["A", "B"]


def test_extend_columns_with_last_row_as_header():
    sheet = Sheet([[1], [2], ["A"]])
    sheet.name_columns_by_row(-1)
    sheet.extend_columns_with_rows([[3], [4], ["B"]])
    assert sheet.to_array() == [["A", "B"], [1, 3], [2, 4]]


def test_extend_columns_after_transpose_uses_original_header_column():
    sheet = Sheet([[1, "A", 2]], name_rows_by_column=1)
    sheet.transpose()
    sheet.extend_columns_with_rows([[3], ["B"], [4]])
    assert sheet.to_array() == [["A", "B"], [1, 3], [2, 4]]


def test_column_addition_keeps_the_last_row_as_header():
    sheet = Sheet([[1], [2], ["A"]])
    sheet.name_columns_by_row(-1)
    extra = Sheet([[3], [4], ["B"]])

    combined = sheet.column + extra

    assert combined.to_array() == [["A", "B"], [1, 3], [2, 4]]
    assert sheet.to_array() == [["A"], [1], [2]]
    assert extra.to_array() == [[3], [4], ["B"]]


def test_deepcopy_keeps_the_header_column_for_later_transpose():
    sheet = Sheet([[1, "A", 2]], name_rows_by_column=1)
    copied = copy.deepcopy(sheet)
    copied.transpose()

    copied.extend_columns_with_rows([[3], ["B"], [4]])

    assert copied.to_array() == [["A", "B"], [1, 3], [2, 4]]


def test_reinit_resets_header_row_before_column_addition():
    sheet = Sheet([[1], [2], ["old"]])
    sheet.name_columns_by_row(-1)
    sheet.init([[100], [200]], colnames=["amount"])
    extra = Sheet([["tax"], [9], [23]])

    combined = sheet.column + extra

    expected = [["amount", "tax"], [100, 9], [200, 23]]
    assert combined.to_array() == expected
    assert list(combined.to_records()) == [
        {"amount": 100, "tax": 9},
        {"amount": 200, "tax": 23},
    ]
    assert sheet.to_array() == [["amount"], [100], [200]]
    assert extra.to_array() == [["tax"], [9], [23]]


def test_reinit_resets_header_row_before_inplace_addition():
    sheet = Sheet([[1], [2], ["old"]])
    sheet.name_columns_by_row(-1)
    sheet.init([[100], [200]], colnames=["amount"])

    sheet.column += Sheet([["tax"], [9], [23]])

    assert sheet.to_array() == [["amount", "tax"], [100, 9], [200, 23]]


def test_reinit_resets_header_column_before_transpose():
    sheet = Sheet([[1, "old", 2]], name_rows_by_column=1)
    sheet.init([[100, 200]], rownames=["amount"])
    sheet.transpose()

    combined = sheet.column + Sheet([["tax"], [9], [23]])

    assert combined.to_array() == [["amount", "tax"], [100, 9], [200, 23]]


def test_extend_columns_with_rows_uses_first_row_as_header():
    # External names and a copy of a first-row header both use row zero.
    for sheet in (
        Sheet([[1, 2], [3, 4]], colnames=["A", "B"]),
        Sheet(
            [["A", "B"], [1, 2], [3, 4]],
            name_columns_by_row=0,
        ).clone(),
    ):
        rows = [["C"], [10], [20]]
        sheet.extend_columns_with_rows(rows)

        assert sheet.colnames == ["A", "B", "C"]
        assert sheet.column["C"] == [10, 20]
        assert rows == [["C"], [10], [20]]
