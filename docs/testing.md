# Testing

Run the tests with `make python-test`. It also reports the coverage.

- Keep each test simple: it checks one thing, and its name says what.
- Write the fewest tests that reach full coverage. One test covers the main path through the code, and each smaller branch, such as an error or an edge case, gets a test of its own.
- Cases that differ only in their inputs are one parametrized test, with `pytest.mark.parametrize`.
- Put a module's tests in their own file under `tests/`, at the same path as the module, for example `tests/widgets/test_form.py` for `dramatispersonae/widgets/form.py`.

## The database

Test against a real SQLite file, not mocks. Every test gets an empty one of its own, along with default preferences, so no test can reach what you saved in `data`.

Reach the database through the `session` fixture in `tests/conftest.py`. The `series`, `book` and `character` fixtures each give a saved one.

Put values several tests use, such as `DUNE`, in `tests/constants.py`.

## Windows

The `app` fixture starts the real app, in a window that can't be seen. Errors in what a button or an event calls fail the test, where Tkinter would only print them.

Use the helpers in `tests/helpers.py`: `find` to find widgets, `press` to press a button by its text, `read_labels` to read what is shown, and `open_first` to click the first row of a table.

Replace only what opens a window of its own or waits for an answer: the delete question, messages and menus.
