# Test and Verification Report

## Checks completed while preparing this package

- Python syntax compilation: `app.py`, `dsa/structures.py`, `tests/test_app.py`, and `tests/test_dsa.py` compiled successfully.
- DSA unit tests: 8 tests passed, covering linked list, FIFO queue, stable priority queue, stack, search/sort, dependency graph cycle handling, BST and binary search, breadth-first traversal, and greedy scheduling.
- Full Flask integration suite: **not run in this build environment** because Flask is not installed here and package installation could not reach the package index. Install the packages using `pip install -r requirements.txt` on the target Windows machine, then run the full test command below.

## Run tests on Windows

```powershell
py -m unittest tests.test_dsa -v
py -m unittest discover -s tests -v
```

The second command includes Flask integration tests for registration, login, protected routes, CRUD, dependencies, progress transitions, and the greedy scheduler API.

## Manual browser acceptance checklist

- [ ] Register a new user and sign in.
- [ ] Create a job with a priority and deadline.
- [ ] Create another job with the first job as a prerequisite.
- [ ] Confirm the dependent job cannot start before its prerequisite is completed.
- [ ] Use search, filters, and sorting in All jobs.
- [ ] Run the scheduler and confirm it starts the highest-priority eligible job, using deadline as the tie-breaker.
- [ ] Update progress and complete a running job.
- [ ] Review Schedule, Teams, and Activity log.
- [ ] Restart Flask and confirm the saved jobs remain present.

No browser automation or live deployment is claimed in this report.
