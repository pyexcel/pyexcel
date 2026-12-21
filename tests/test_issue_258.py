import pyexcel as pe
from pyexcel.internal.sheets import Matrix


def test_adding_sheets_saves_both_header_rows(tmp_path):
    orders = pe.Sheet([["item", "quantity"], ["mug", 2]], name="orders")
    stock = pe.Sheet([["sku", "units"], ["B", 0]], name="stock")
    orders.name_columns_by_row(0)
    stock.name_columns_by_row(0)

    workbook = orders + stock
    path = str(tmp_path / "inventory.xlsx")
    workbook.save_as(path)
    saved = pe.get_book(file_name=path, library="pyexcel-xlsx")

    assert saved["orders"].array == [["item", "quantity"], ["mug", 2]]
    assert saved["stock"].array == [["sku", "units"], ["B", 0]]


def test_adding_sheets_keeps_names_for_followup_processing():
    sales = pe.Sheet([["units"], [4]], name="sales")
    sales.name_columns_by_row(0)
    returns = pe.Sheet([[0]], name="returns", colnames=["count"])
    workbook = sales + returns

    assert workbook["sales"].colnames == ["units"]
    assert workbook["sales"].column["units"] == [4]
    assert workbook["returns"].column["count"] == [0]
    workbook["sales"][0, 0] = 7
    assert sales.column["units"] == [4]


def test_in_place_addition_keeps_both_axes_and_empty_headers():
    sheet = pe.Sheet(
        [[3]], name="items", colnames=["units"], rownames=["glass"]
    )
    empty = pe.Sheet([["units"]], name="backlog", name_columns_by_row=0)

    sheet += empty

    assert sheet["items"].rownames == ["glass"]
    assert sheet["items"].colnames == ["units"]
    assert sheet["items"].array == [["", "units"], ["glass", 3]]
    assert sheet["backlog"].array == [["units"]]


def test_duplicate_sheet_names_do_not_alias_labels():
    old = pe.Sheet([["red"], [2]], name="prices", name_columns_by_row=0)
    new = pe.Sheet([["blue"], [6]], name="prices", name_columns_by_row=0)
    book = old + new
    first, second = book.sheet_names()

    assert first == "prices"
    assert first != second
    assert book[second].column["blue"] == [6]
    book[second].colnames[0] = "azure"
    assert new.name == "prices"
    assert new.colnames == ["blue"]


def test_plain_matrix_addition_still_copies_the_data():
    matrix = Matrix([[1, 2]])
    book = matrix + pe.Sheet([[3]], name="extra")
    book["matrix"][0, 0] = 4

    assert matrix.to_array() == [[1, 2]]
    assert book["extra"].array == [[3]]
