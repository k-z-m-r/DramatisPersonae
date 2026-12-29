# Testing

Run the tests with `make python-test`. It fails when coverage is under 90%.

- Keep each test simple: it checks one thing, and its name says what.
- Write the fewest tests that reach full coverage. One test covers the main path through the code, and each smaller branch, such as an error or an edge case, gets a test of its own.
- Cases that differ only in their inputs are one parametrized test, with `pytest.mark.parametrize`.
- Put a module's tests in their own file under `tests/`, at the same path as the module, for example `tests/models/test_characters.py` for `dramatis_personae/models/characters.py`.
- Put values several tests use in `tests/constants.py`.

In CI, the Tests workflow skips the tests until the first `test_*.py` file exists, because pytest fails when it finds none.
