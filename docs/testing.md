# Testing

Run the tests with `make python-test`. It also reports the coverage.

- Keep each test simple: it checks one thing, and its name says what.
- Write the fewest tests that reach full coverage. One test covers the main path through the code, and each smaller branch, such as an error or an edge case, gets a test of its own.
- Cases that differ only in their inputs are one parametrized test, with `pytest.mark.parametrize`.
- Put a module's tests in their own file under `tests/`, at the same path as the module, for example `tests/widgets/test_form.py` for `dramatispersonae/widgets/form.py`.

## The database

Test against a real SQLite file, not mocks. Every test gets an empty one of its own, so no test can reach what you saved in `data`.

Reach the database through the `session` fixture in `tests/conftest.py`. The `series`, `book` and `character` fixtures each give a saved one.

Put values several tests use, such as `DUNE`, in `tests/constants.py`.
