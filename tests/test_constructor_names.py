from pyexcel import Sheet, get_sheet


def test_repeated_names_keep_all_values():
    sheet = Sheet([[1, 2], [3, 4]], colnames=["a", "a"], rownames=["x", "x"])

    assert sheet.colnames == ["a", "a-1"]
    assert sheet.rownames == ["x", "x-1"]
    assert list(sheet.to_records()) == [{"a": 1, "a-1": 2}, {"a": 3, "a-1": 4}]


def test_numbers_as_names_are_not_positions():
    sheet = get_sheet(array=[[1, 2], [3, 4]], colnames=[1, 2])

    assert sheet.to_dict() == {"1": [1, 3], "2": [2, 4]}
    assert sheet.column["1"] == [1, 3]


def test_the_given_names_do_not_change():
    names = ["a", "b"]
    sheet = Sheet([[1, 2]], colnames=names)
    del sheet.column["a"]

    assert sheet.colnames == ["b"]
    assert names == ["a", "b"]
