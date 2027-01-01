import pytest
from pyexcel import Sheet, iget_records
from pyexcel.sheet import make_names_unique


@pytest.mark.parametrize(
    "names, expected",
    [
        (["a", "a", "a-1"], ["a", "a-2", "a-1"]),
        (["a", "a-1", "a"], ["a", "a-1", "a-2"]),
        (
            ["x", "x", "x-1", "x-2", "x"],
            ["x", "x-3", "x-1", "x-2", "x-4"],
        ),
        ([" a ", "a", "a-1 "], ["a", "a-2", "a-1"]),
        ([1, "1", "1-1"], ["1", "1-2", "1-1"]),
        (["", "", "-1"], ["", "-2", "-1"]),
    ],
)
def test_duplicate_names_do_not_replace_existing_names(names, expected):
    original = names[:]
    assert make_names_unique(names) == expected
    assert names == original


def test_unique_column_names_keep_all_record_values():
    sheet = Sheet([["a", "a", "a-1"], [1, 2, 3]], name_columns_by_row=0)
    record = next(sheet.to_records())
    assert list(record.items()) == [("a", 1), ("a-2", 2), ("a-1", 3)]


def test_unique_row_names_keep_all_record_values():
    sheet = Sheet([["a", 1], ["a", 2], ["a-1", 3]], name_rows_by_column=0)
    record = next(sheet.to_records())
    assert list(record.items()) == [("a", 1), ("a-2", 2), ("a-1", 3)]


def test_iget_records_preserves_duplicate_columns_across_rows():
    records = iget_records(
        file_type="csv", file_content="price,price,price-1\n5,7,11\n8,10,13\n"
    )
    assert [list(record.items()) for record in records] == [
        [("price", 5), ("price-2", 7), ("price-1", 11)],
        [("price", 8), ("price-2", 10), ("price-1", 13)],
    ]


def test_iget_records_can_select_duplicate_columns_by_name():
    records = iget_records(
        array=[["x", "x", "x"], [1, 2, 3]], custom_headers=["x-2", "x"]
    )
    assert list(next(records).items()) == [("x-2", 3), ("x", 1)]


def test_iget_records_keeps_original_header_types_and_whitespace():
    records = iget_records(array=[[1, "1", " x ", "x", "x"], [2, 3, 4, 5, 6]])
    assert list(next(records).items()) == [
        (1, 2),
        ("1", 3),
        (" x ", 4),
        ("x", 5),
        ("x-1", 6),
    ]


def test_to_records_keeps_columns_after_custom_headers_collide():
    sheet = Sheet([[1, 2, 3], [4, 5, 6]], colnames=["A", "a", "a-1"])
    headers = (name.lower() for name in sheet.colnames)

    records = sheet.to_records(headers)

    assert [list(record.items()) for record in records] == [
        [("a", 1), ("a-2", 2), ("a-1", 3)],
        [("a", 4), ("a-2", 5), ("a-1", 6)],
    ]


def test_to_records_only_reserves_custom_headers_used_by_each_column():
    sheet = Sheet([[1, 2], [3, 4]], rownames=["top", "bottom"])
    headers = ["x", "x", "x-1"]

    assert list(sheet.to_records(headers)) == [
        {"x": 1, "x-1": 3},
        {"x": 2, "x-1": 4},
    ]
    assert headers == ["x", "x", "x-1"]
