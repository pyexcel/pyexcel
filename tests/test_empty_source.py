import pytest
import pyexcel as p


@pytest.fixture(params=["array", "records", "file_name", "file_content"])
def empty_source(request, tmp_path):
    if request.param == "file_name":
        empty_file = tmp_path / "empty.csv"
        empty_file.write_text("")
        return {"file_name": str(empty_file)}
    if request.param == "file_content":
        return {"file_content": "\n", "file_type": "csv"}
    return {request.param: []}


@pytest.mark.parametrize(
    "names",
    [{}, {"name_columns_by_row": -1, "name_rows_by_column": 0}],
)
def test_empty_source_has_no_records(empty_source, names):
    assert p.get_records(**empty_source, **names) == []
    assert p.get_dict(**empty_source, **names) == {}


def test_empty_source_as_named_sheet(empty_source):
    sheet = p.get_sheet(name_columns_by_row=0, **empty_source)
    assert sheet.number_of_columns() == 0
    assert list(sheet.colnames) == []


@pytest.mark.parametrize(
    "names", [{"name_columns_by_row": 2}, {"name_rows_by_column": 2}]
)
def test_wrong_index_still_raises(names):
    with pytest.raises(IndexError):
        p.Sheet([["a", "b"], [1, 2]], **names)


def test_records_still_need_names():
    with pytest.raises(ValueError):
        list(p.Sheet([[1, 2]]).to_records())
