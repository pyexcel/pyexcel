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


@pytest.mark.parametrize(
    "header, row, expected",
    [
        (
            ["name", "score"],
            ["alice", 10, "extra1", "extra2"],
            [
                ("name", "alice"),
                ("score", 10),
                ("", "extra1"),
                ("-1", "extra2"),
            ],
        ),
        (
            ["name", "", "score"],
            ["alice", "middle", 10, "extra"],
            [
                ("name", "alice"),
                ("", "middle"),
                ("score", 10),
                ("-1", "extra"),
            ],
        ),
        (
            ["name", "-1", "score"],
            ["alice", "orig-1", 10, "extra1", "extra2"],
            [
                ("name", "alice"),
                ("-1", "orig-1"),
                ("score", 10),
                ("", "extra1"),
                ("-2", "extra2"),
            ],
        ),
        (
            ["name", "", "-1", "score"],
            ["alice", "b", "orig-1", 10, "extra1", "extra2"],
            [
                ("name", "alice"),
                ("", "b"),
                ("-1", "orig-1"),
                ("score", 10),
                ("-2", "extra1"),
                ("-3", "extra2"),
            ],
        ),
        (
            ["", "-1", "-2"],
            ["a", "b", "c", "d", "e"],
            [("", "a"), ("-1", "b"), ("-2", "c"), ("-3", "d"), ("-4", "e")],
        ),
        ([], [1, 2, 3], [("", 1), ("-1", 2), ("-2", 3)]),
        (
            ["a", "a", "a-1"],
            [1, 2, 3, 4, 5],
            [("a", 1), ("a-2", 2), ("a-1", 3), ("", 4), ("-1", 5)],
        ),
    ],
)
def test_iget_records_deduplicates_extra_columns(header, row, expected):
    original_header = header[:]
    records = iget_records(array=[header, row])
    assert list(next(records).items()) == expected
    assert header == original_header


def test_iget_records_csv_extra_columns_and_start_row():
    records = iget_records(
        file_type="csv",
        file_content="name,score\nalice,10,extra1,extra2\n",
    )
    assert [list(record.items()) for record in records] == [
        [("name", "alice"), ("score", 10), ("", "extra1"), ("-1", "extra2")]
    ]

    records = iget_records(
        file_type="csv",
        file_content="skip,this\nname,,score\nalice,middle,10,extra\n",
        start_row=1,
    )
    assert [list(record.items()) for record in records] == [
        [("name", "alice"), ("", "middle"), ("score", 10), ("-1", "extra")]
    ]


def test_iget_records_custom_headers_with_extra_columns():
    custom_headers = ["name", ""]
    records = iget_records(
        array=[["name", "score"], ["alice", 10, "extra1", "extra2"]],
        custom_headers=custom_headers,
    )
    assert list(next(records).items()) == [("name", "alice"), ("", "extra1")]
    assert custom_headers == ["name", ""]


def test_iget_records_wider_row_does_not_expand_later_shorter_rows():
    records = iget_records(
        array=[
            ["name", "score"],
            ["alice", 10, "extra1", "extra2"],
            ["bob"],
        ]
    )
    assert [list(record.items()) for record in records] == [
        [("name", "alice"), ("score", 10), ("", "extra1"), ("-1", "extra2")],
        [("name", "bob"), ("score", "")],
    ]


def test_iget_records_extra_columns_keep_non_string_and_whitespace_headers():
    records = iget_records(
        array=[[None, " ", 1, "1"], ["n", "sp", "i", "s", "extra1", "extra2"]]
    )
    assert list(next(records).items()) == [
        (None, "n"),
        (" ", "sp"),
        (1, "i"),
        ("1", "s"),
        ("", "extra1"),
        ("-1", "extra2"),
    ]
