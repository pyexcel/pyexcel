from unittest.mock import patch

import pytest

import pyexcel as pe


@pytest.mark.parametrize("file_type", ["xlsx", "xlsm"])
@pytest.mark.parametrize("read_book", [False, True])
def test_eager_xlsx_read_closes_file(tmp_path, file_type, read_book):
    path = tmp_path / ("test." + file_type)
    pe.save_as(dest_file_name=str(path), array=[[1, 2]])

    with path.open("rb") as stream, patch(
        "pyexcel.plugins.parsers.excel.open", return_value=stream
    ) as opened:
        if read_book:
            result = pe.get_book(file_name=str(path))
            assert result[0].array == [[1, 2]]
        else:
            result = pe.get_sheet(file_name=str(path))
            assert result.array == [[1, 2]]
        opened.assert_called_once_with(str(path), "rb")
        assert stream.closed

    path.unlink()


@pytest.mark.parametrize("skip_hidden", [False, True])
def test_streaming_xlsx_read_closes_file_on_free_resources(
    tmp_path, skip_hidden
):
    path = tmp_path / "test.xlsx"
    pe.save_as(dest_file_name=str(path), array=[[1, 2]])

    with path.open("rb") as stream, patch(
        "pyexcel.plugins.parsers.excel.open", return_value=stream
    ) as opened:
        try:
            book = pe.iget_book(
                file_name=str(path), skip_hidden_row_and_column=skip_hidden
            )
            opened.assert_called_once_with(str(path), "rb")
            assert not stream.closed
            assert [list(rows) for rows in book.to_dict().values()] == [
                [[1, 2]]
            ]
        finally:
            pe.free_resources()
        assert stream.closed

    path.unlink()


def test_xlsx_read_failure_closes_file(tmp_path):
    path = tmp_path / "test.xlsx"
    pe.save_as(dest_file_name=str(path), array=[[1]])

    with path.open("rb") as stream, patch(
        "pyexcel.plugins.parsers.excel.open", return_value=stream
    ) as opened:
        with pytest.raises(ValueError):
            pe.iget_book(file_name=str(path), sheet_name="missing")
        opened.assert_called_once_with(str(path), "rb")
        assert stream.closed

    path.unlink()


def test_xlsx_caller_owned_stream_remains_open(tmp_path):
    path = tmp_path / "test.xlsx"
    pe.save_as(dest_file_name=str(path), array=[[1]])

    with path.open("rb") as stream:
        sheet = pe.get_sheet(file_type="xlsx", file_stream=stream)
        assert sheet.array == [[1]]
        assert not stream.closed


def test_forced_xlsx_type_closes_file(tmp_path):
    path = tmp_path / "test.bin"
    pe.save_as(
        dest_file_name=str(path), dest_force_file_type="xlsx", array=[[1]]
    )

    sheet = pe.get_sheet(
        file_name=str(path), force_file_type="xlsx", library="pyexcel-xlsx"
    )
    assert sheet.array == [[1]]
    path.unlink()
