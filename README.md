# IT Job Scheduling System (JobFlow)

A complete, browser-based IT job scheduling and tracking application developed by extending the existing Distributed Job Scheduler Simulator. It is a practical job-management website—not a data-structure laboratory or a collection of algorithm demonstrations.

## What the application does

- User registration, login, logout, password hashing, and session-protected pages/API routes.
- Create, view, edit, search, filter, sort, start, update progress, complete, cancel, and delete jobs.
- Store job title, description, assigned team, priority, start date, deadline, progress, status, and prerequisite jobs.
- Prevent a job from starting until all prerequisite jobs are completed; reject circular dependencies.
- Dashboard with job totals, status counts, team workload, upcoming deadlines, recent jobs, and activity history.
- Schedule timeline and activity history.
- **Run scheduler** chooses the next eligible job using a greedy rule: High before Medium before Low; ties are resolved by earliest deadline, earliest start date, then job ID. Prerequisites are always respected.
- Persistent SQLite database; data remains after the application restarts.
- Responsive HTML/CSS/vanilla JavaScript frontend; no React and no separate DS Lab page.

## Technology

- Python 3.10+
- Flask
- SQLite (built into Python)
- HTML5, CSS3, vanilla JavaScript

## Run on Windows (VS Code)

1. Extract the ZIP.
2. Open the `jobflow` folder in VS Code.
3. Open Terminal in that folder.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Activate it:

   ```powershell
   .venv\Scripts\activate
   ```

6. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

7. Start the application:

   ```powershell
   py app.py
   ```

8. Open `http://127.0.0.1:5000` in Chrome or Edge.
9. Create your account from the registration page, sign in, and start creating jobs.

Alternatively, double-click `run_windows.bat`; it creates a virtual environment if needed, installs requirements, and starts Flask.

## Syllabus mapping (selected, integrated concepts only)

### Phase 1 — Linear data structures
- Job records are the application input data.
- A custom linked list maintains the in-memory job registry and supports insertion, deletion, traversal, and lookup.
- A linked FIFO queue represents scheduled work in arrival order.
- A linked priority queue orders pending work by priority.
- A linked stack is used internally to assemble the newest-first activity history.
- These structures support application operations; users do not navigate to a DS demonstration screen.

### Phase 2 — Hierarchical and graph structures
- A custom Binary Search Tree indexes job IDs for in-memory lookup.
- A dependency graph represents prerequisite relationships.
- Topological ordering validates prerequisite order and detects circular dependencies.
- Breadth-first traversal is implemented for graph traversal support.

### Phase 3 — Searching and sorting
- Linear search supports partial searches across job ID, title, and team.
- Binary search supports exact job-ID lookup on a sorted ID sequence.
- Merge sort is used for job-list ordering by selected fields.

### Phase 4 — Basic algorithmic problem solving
- A greedy scheduling strategy selects the next eligible job by priority and deadline.
- The algorithm is integrated into the **Run scheduler** action in the dashboard.
- Jobs blocked by unfinished prerequisites are excluded from selection.

The project intentionally omits nonessential syllabus demonstrations, a standalone DS Lab, expression-evaluation tools, and unrelated algorithm exercises.

## Main folder structure

```text
jobflow/
├── app.py
├── requirements.txt
├── run_windows.bat
├── dsa/
│   ├── __init__.py
│   └── structures.py
├── templates/
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
├── static/
│   ├── css/style.css
│   └── js/
│       ├── auth.js
│       └── dashboard.js
├── tests/
│   ├── test_app.py
│   └── test_dsa.py
└── docs/
    ├── PROJECT_REPORT.md
    └── TEST_REPORT.md
```

## Test commands

```powershell
py -m unittest tests.test_dsa -v
py -m unittest discover -s tests -v
```

The DSA unit tests are independently runnable with the Python standard library. The full Flask integration tests require installing Flask first. See `docs/TEST_REPORT.md` for the verification status recorded when this ZIP was prepared.

## Important scope note

This is an academic job scheduling application and scheduler simulator. It manages job records and simulates scheduling decisions in one web application; it does not execute jobs on real distributed worker machines.
