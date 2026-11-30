# Back End Phase 5 tests

Run from this folder (needs Python 3 and pytest):

    pip install pytest
    python -m pytest -v

- Back End source is in this folder; tests are in tests/ (one test file per Back End file).
- Each test name starts with the ID from the Phase 5 test case table (e.g. test_BEBUY04_...).
- PATH COVERAGE method: MasterFiles.find_listing -> class TestFindListingPaths in tests/test_master_files.py.
- results/run1_pytest_output.txt = first run on the original Back End (91 passed, 7 failed).
- results/run2_pytest_output.txt = run after fixing the 7 failures (98 passed).
- The source files here are the ORIGINAL Back End (before the fixes), so run 1 reproduces.
