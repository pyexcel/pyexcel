"""
pyexcel.plugins.parsers.excel
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Parsing excel sources

:copyright: (c) 2014-2026 by C Wang
:license: New BSD License
"""

from contextlib import ExitStack

from pyexcel.parser import AbstractParser

from pyexcel_io import get_data, iget_data


class ExcelParser(AbstractParser):
    """get data from excel files"""

    def parse_file(self, file_name, **keywords):
        if self._file_type in ("xlsx", "xlsm") and keywords.get(
            "library"
        ) in (None, "pyexcel-xlsx"):
            with ExitStack() as cleanup:
                stream = cleanup.enter_context(open(file_name, "rb"))
                sheets = self._parse_any(
                    stream, file_type=self._file_type, **keywords
                )
                if keywords.get("on_demand", False):
                    self._free_me_up_later(cleanup.pop_all())
                return sheets
        return self._parse_any(file_name, **keywords)

    def parse_file_stream(self, file_stream, **keywords):
        return self._parse_any(
            file_stream,
            file_type=self._file_type,
            **keywords,
        )

    def parse_file_content(self, file_content, **keywords):
        return self._parse_any(
            file_content,
            file_type=self._file_type,
            **keywords,
        )

    def _parse_any(
        self,
        anything,
        on_demand=False,
        file_type=None,
        **keywords,
    ):
        if on_demand:
            sheets, reader = iget_data(
                anything,
                file_type=file_type,
                **keywords,
            )
            self._free_me_up_later(reader)
        else:
            sheets = get_data(anything, file_type=file_type, **keywords)
        return sheets
