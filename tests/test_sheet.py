from textwrap import dedent

from pyexcel import Sheet

from .nose_tools import eq_


def test_project():
    sheet = Sheet(
        [["A", "B", "C"], [1, 2, 3], [11, 22, 33], [111, 222, 333]],
        name_columns_by_row=0,
    )
    expected = dedent(
        """
    pyexcel sheet:
    +-----+-----+-----+
    |  B  |  A  |  C  |
    +=====+=====+=====+
    | 2   | 1   | 3   |
    +-----+-----+-----+
    | 22  | 11  | 33  |
    +-----+-----+-----+
    | 222 | 111 | 333 |
    +-----+-----+-----+""",
    ).strip()
    sheet = sheet.project(["B", "A", "C"])
    eq_(expected, str(sheet))


def test_project_for_less():
    sheet = Sheet(
        [["A", "B", "C"], [1, 2, 3], [11, 22, 33], [111, 222, 333]],
        name_columns_by_row=0,
    )
    expected = dedent(
        """
    pyexcel sheet:
    +-----+-----+
    |  B  |  C  |
    +=====+=====+
    | 2   | 3   |
    +-----+-----+
    | 22  | 33  |
    +-----+-----+
    | 222 | 333 |
    +-----+-----+""",
    ).strip()
    sheet = sheet.project(["B", "C"])
    eq_(expected, str(sheet))


def test_project_for_exclusion():
    sheet = Sheet(
        [["A", "B", "C"], [1, 2, 3], [11, 22, 33], [111, 222, 333]],
        name_columns_by_row=0,
    )
    expected = dedent(
        """
    pyexcel sheet:
    +-----+
    |  A  |
    +=====+
    | 1   |
    +-----+
    | 11  |
    +-----+
    | 111 |
    +-----+""",
    ).strip()
    sheet = sheet.project(["B", "C"], exclusion=True)
    eq_(expected, str(sheet))


def test_project_excludes_columns_from_an_iterator():
    sheet = Sheet([[1, 2, 3, 4]], colnames=["A", "B", "C", "D"])
    projected = sheet.project(iter(["D", "B"]), exclusion=True)

    assert projected.to_array() == [["A", "C"], [1, 3]]
    assert sheet.colnames == ["A", "B", "C", "D"]


def test_project_excludes_every_column():
    sheet = Sheet([[1], [2]], colnames=["A"], rownames=["x", "y"])
    projected = sheet.project(iter(["A"]), exclusion=True)

    assert projected.colnames == []
    assert projected.to_array() == [["x"], ["y"]]


def test_to_records_reuses_custom_headers_after_transpose():
    sheet = Sheet([[1, 0], [3, 4], [5, 6]], colnames=["A", "B"])
    sheet.transpose()

    records = sheet.to_records(name.lower() for name in sheet.rownames)

    assert list(records) == [
        {"a": 1, "b": 0},
        {"a": 3, "b": 4},
        {"a": 5, "b": 6},
    ]


def test_to_records_reads_only_one_set_of_custom_headers():
    sheet = Sheet([[1, 2], [3, 4]], colnames=["A", "B"])
    headers = iter(["x", "y", "unused"])

    assert list(sheet.to_records(headers)) == [
        {"x": 1, "y": 2},
        {"x": 3, "y": 4},
    ]
    assert next(headers) == "unused"


def test_named_iterators_use_positions_after_renaming_labels():
    sheet = Sheet(
        [[1, 2], [3, 4]],
        colnames=["a", "b", "extra"],
        rownames=["x", "y", "extra"],
    )
    sheet.colnames[1] = "a"
    sheet.rownames[1] = "x"
    assert list(sheet.named_columns()) == [
        {"a": [1, 3]},
        {"a": [2, 4]},
        {"extra": []},
    ]
    assert list(sheet.named_rows()) == [
        {"x": [1, 2]},
        {"x": [3, 4]},
        {"extra": []},
    ]
