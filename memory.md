# Memory: pyexcel (package dir `pyexcel/pyexcel/`)

Read alongside [AGENT.md](AGENT.md) (changelog / version-bump rules — notably, do NOT edit setup.py, setup.cfg, `__init__.py`, `__version__.py`, docs/source/conf.py or CHANGELOG.rst for version bumps).

## What it is
`pyexcel` is a wrapper library giving one API to read, manipulate and write tabular data (csv, ods, xls, xlsx, xlsm, json, html, db, ...). No formulas/styles/charts. Actual file-format work is delegated to `pyexcel-io` (`pyexcel_io`) and plugin packages (`pyexcel-xlsx`, `-ods3`, `-xls`, ...). Core is only the data model + plugin plumbing. Copyright header: `(c) 2014-2026 by C Wang`, BSD.

## Layout (~4.6k lines)
Top level modules:
- `__init__.py` – public API re-exports (`Sheet`, `Book`, `get_*`, `iget_*`, `save_as`, `save_book_as`, `isave_*`, cookbook funcs, deprecated loaders, `free_resources`).
- `core.py` – signature functions. `get_sheet/get_book/iget_book/get_array/get_dict/get_records/get_book_dict/iget_array/iget_records/save_as/save_book_as/isave_as/isave_book_as`. Keyword-driven (`file_name`, `file_type`, `file_content`, `url`, `array`, `records`, `adict`, `bookdict`, `dest_*` prefixed for output). `_split_keywords` splits `dest_` params from source params. Sheet-specific params from `constants.VALID_SHEET_PARAMETERS` (name_columns_by_row, etc.) are popped and passed to `Sheet`.
- `sheet.py` – `Sheet(Matrix)`: 2D table with row/column names, series, formatters, filters, plus `save_as`, `to_array`, `to_dict`, etc. Helper `make_names_unique`.
- `book.py` – `Book(BookMeta)`: ordered collection of Sheets; `to_book(bookstream)`.
- `source.py` – `AbstractSource` (fields/attributes/targets/actions/key; `get_data`, `write_data`, `get_source_info`, `is_my_business`) + `MemorySourceMixin`.
- `parser.py` – `AbstractParser`, `DbParser`. `renderer.py` – `AbstractRenderer`, `Renderer`, `BinaryRenderer`, `DbRenderer`.
- `cookbook.py` – `split_a_book`, `merge_all_to_a_book`, `merge_csv_to_a_book`, `extract_a_sheet_from_a_book`.
- `deprecated.py` – old API (`load`, `load_book`, `Reader`, `BookReader`, ...). Keep for back-compat.
- `constants.py` (messages, `READ_ACTION`/`WRITE_ACTION`, `VALID_SHEET_PARAMETERS`, defaults like `DEFAULT_NA`), `exceptions.py`, `_compact.py` (py compat, `append_doc`, `OrderedDict`), `docstrings/` (shared docstrings injected via `@append_doc`).

`internal/` (unstable internals):
- `core.py` – `get_sheet_stream`, `get_book_stream`, `save_sheet`, `save_book` using `SOURCE` manager.
- `source_plugin.py` – `SourcePluginManager`/`SOURCE` (lml `PluginManager`); registry keyed `"{target}-{action}"` e.g. `sheet-read`; resolves which source matches given keywords; registers dot-notation attributes (`sheet.xls`, `book.csv`) via `attributes.py`.
- `plugins.py` – `RENDERER`, `PARSER` (`IOPluginManager`, keyed by file type, lowercase).
- `meta.py` – `PyexcelObject`, `SheetMeta`, `BookMeta`, presenters/importers (`sheet.csv`, `sheet.set.csv`-style attribute magic), `StreamAttribute`.
- `generators.py` – `SheetStream`, `BookStream` (lazy/on-demand iteration; `to_dict`). See `docs/source/two-liners.rst` for the per-sheet record recipe using `sheet.to_array()`.
- `sheets/` – data model: `matrix.py` (Matrix, 880 lines, biggest), `row.py`, `column.py`, `formatters.py`, `_shared.py`, `extended_list.py`.
- `garbagecollector.py` (`free_resources`), `common.py`, `utils.py`.
- `__init__.py` – exports `PARSER, RENDERER, SOURCE, BookStream, SheetStream`, and calls `lml.loader.scan_plugins_regex` for `^pyexcel_.+$` packages with a black list (pyexcel_io, xlsx, xls, ods, ods3, odsr, xlsxw, webio) and a white list (`pyexcel.plugins.parsers|renderers|sources`).

`plugins/` (built-ins registered through lml):
- `plugins/__init__.py` – `SourceInfo`, `FileSourceInfo`, `InputSourceInfo`, `OutputSourceInfo`, `IOPluginInfo`, `PyexcelPluginChain` (`add_a_source`, `add_an_input_source`, `add_a_output_source`, `add_a_parser`, `add_a_renderer`), `find_file_type_from_file_name`.
- `plugins/sources/` – register in its `__init__.py`: http (`url`), sheet_stream, file_input (`file_name`), memory_input (`file_type`+`file_content`), file_output, output_to_memory, `pydata/` (array, dict, records, bookdict), db sources (django/sqlalchemy/querysets).
- `plugins/parsers/` & `plugins/renderers/` – excel (via pyexcel_io), django, sqlalchemy, `_texttable` (text/plain/rst/etc. output through texttable).

## Key flow
Read: `core.get_sheet(**kw)` -> `internal.core.get_sheet_stream` -> `SOURCE.get_source(**kw)` (matches by `fields` present in kwargs + file type supported by PARSER) -> `source.get_data()` -> `SheetStream` -> `Sheet`.
Write: `save_as(dest_*=...)` -> split keywords -> read sheet -> `SOURCE.get_writable_source` -> `write_data` -> RENDERER/pyexcel_io.
Extending: write a source/parser/renderer class, register in a `PyexcelPluginChain(__name__)` in the plugin package's `__init__`; package names must start with `pyexcel_` to be auto-scanned.

## Repo conventions
- Dependencies: `lml` (plugin loader), `pyexcel_io`, `texttable`.
- Project scaffolding is generated by moban (`.moban.yml`, `pyexcel.yml`, templates from `pypi-mobans`); edit the yml/templates rather than generated files (setup.py, README, docs conf, etc.).
- Tooling: `test.sh`, `lint.sh`, `format.sh`, `Makefile`; tests in `tests/`, docs in `docs/`. venv at `/Users/jaska/github/pyexcel/.venv`.
- Run Flake8 as well as Black. CI checks the 79-character limit even on single-line docstrings that Black leaves intact.
- In the SQLAlchemy import example, close the session and dispose of the engine before deleting the SQLite file. A pooled connection can keep the file open on Windows.
- Sibling repos in the workspace (pyexcel-io, pyexcel-xlsx, ...) are the plugins used by this core.

## Notes for future tasks
- A sheet becomes an attribute of `Book` and `BookStream` through `internal/common.py:set_sheet_attribute`, which skips the names the book itself uses (`OWN_ATTRIBUTES` and class attributes). List any new instance attribute in `OWN_ATTRIBUTES`.
- Changelog: `changelog.yml` newest first; unreleased -> `date: tbd`; actions `added|updated|removed|fixed`.
- Matrix/Sheet changes: check `internal/sheets/*` and `tests/` for row/column/series behavior.
- New output/input format attribute (e.g. `sheet.xyz`) comes from plugin registration, not hardcoding in Sheet.
- Row and column slicing shares `internal/sheets/_shared.py`: reversed or negative-bound slices follow Python normalization, a zero step raises, and forward slices retain the existing equal-bound single-index behavior.
- Row.select and Column.select resolve names and negative positions in one pass before filtering in sheet order. Empty selections keep nothing, and a single string denotes one name.
- `Sheet` filters deletion indices before passing them to `Matrix` so an index before the start cannot wrap twice and delete data without its label.
- `Sheet.to_array()` exports every data row, padding missing row names with empty strings and ignoring extra names. This also applies to CSV exports.
- Appending labeled rows or columns fills gaps in existing labels with blanks before adding the new names. The usual name setters make repeated blanks unique.
- `core.iget_records` reads the header once, then iterates the remaining rows directly. Using `enumerate` here can retain a raw row while the generator is suspended. The generator drops its previous record before asking the source for another row.
- `core.iget_records` and `sheet.make_names_unique` share `_deduplicate_names` to suffix duplicate headers. Only the sheet path converts names to stripped strings, also for the names given to the `Sheet` constructor.
- `Matrix.set_column_at` resolves negative column indices before writing so appended rows use the same column as existing rows. Other cells in new rows are padded with empty strings.
- Row and column formatting lists share `_shared.selected_indices` with selection so negative indices and names resolve to the same positions.
- `Matrix.set_row_at` checks the width of the stored copy so an iterator needs no length. A multi-row slice materializes the input once, then stores an independent copy in each row.
- `Matrix.cell_value` checks negative indices against the original dimensions before expanding either axis for a write.
- `Sheet` keeps an empty source without names: `name_columns_by_row`/`name_rows_by_column` do nothing, `to_records` yields nothing and `to_dict` returns `{}`. A sheet with data still raises for a wrong index or missing names.
- `Sheet.project(..., exclusion=True)` collects a one-shot iterator of column names before checking membership. The result keeps the sheet order. A projection with no columns keeps the empty rows and any row names.
- `Sheet.to_records` reuses one set of custom headers across records. For an iterator it reads at most one record width, using the row count when only rows are named.
- `Sheet.init()` resets both header positions when replacing data, before applying new header options. Reinitializing a previously named sheet must not carry stale header positions into later copies.
- `Sheet.clone()` preserves both header positions after copying the data and labels. This keeps `sheet.column + other` consistent with `sheet.column += other`, even after a transpose.
- `Sheet.transpose` swaps header positions with the names. External names default to position zero, while `name_columns_by_row(-1)` selects the last incoming row in `extend_columns_with_rows`.
- `HttpSource` uses the content type of the response first, then the end of the URL. If that is not a supported file type, it uses the extension in the URL path, without the query or fragment.
