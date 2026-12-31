from textwrap import dedent
from unittest import TestCase
from unittest.mock import MagicMock, patch

import pyexcel as pe
from pyexcel._compact import BytesIO


class TestHttpBookSource(TestCase):
    def setUp(self):
        self.patcher = patch("pyexcel._compact.request.urlopen")
        self.mock_open = self.patcher.start()
        self.mocked_info = MagicMock()
        self.mock_open.return_value = self.get_response()

    def get_response(self):
        io = BytesIO("1,2,3".encode("utf-8"))
        io.info = self.mocked_info
        return io

    def tearDown(self):
        self.patcher.stop()

    def test_url_source_via_content_type(self):
        book = pe.get_book(url="xx.csv")
        self.mocked_info.get_content_type.return_value = "text/csv"
        content = dedent(
            """
        csv:
        +---+---+---+
        | 1 | 2 | 3 |
        +---+---+---+""",
        ).strip("\n")
        self.assertEqual(str(book), content)

    def test_url_source_via_file_suffix(self):
        book = pe.get_book(url="xx.csv")
        content = dedent(
            """
        csv:
        +---+---+---+
        | 1 | 2 | 3 |
        +---+---+---+""",
        ).strip("\n")
        self.assertEqual(str(book), content)

    def test_url_source_via_file_suffix_get_sheet(self):
        sheet = pe.get_sheet(url="xx.csv")
        content = dedent(
            """
        csv:
        +---+---+---+
        | 1 | 2 | 3 |
        +---+---+---+""",
        ).strip("\n")
        self.assertEqual(str(sheet), content)

    def test_url_source_via_file_suffix_before_query_or_fragment(self):
        for url in (
            "http://localhost/xx.csv?token=abc",
            "http://localhost/xx.CSV?version=1.2",
            "http://localhost/xx.csv#top",
        ):
            with self.subTest(url=url):
                self.mock_open.return_value = self.get_response()
                self.assertEqual(pe.get_array(url=url), [[1, 2, 3]])

    def test_url_source_via_file_suffix_in_query(self):
        url = "http://localhost/download.php?file=xx.csv"
        self.assertEqual(pe.get_array(url=url), [[1, 2, 3]])

    def test_url_source_without_a_path(self):
        with self.assertRaisesRegex(Exception, "No parser is found for com"):
            pe.get_array(url="http://example.com")
