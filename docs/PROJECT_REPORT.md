# Project Report — IT Job Scheduling System

## 1. Introduction

The IT Job Scheduling System is a web application for organizing work inside an IT team. A user can register, sign in, create jobs, assign them to teams, set priorities and deadlines, define prerequisites, monitor progress, and run a scheduling decision. The project is developed by continuing the existing JobFlow Distributed Job Scheduler Simulator and reshaping it into a normal business application.

## 2. Problem statement

IT teams often coordinate multiple tasks with different priorities, deadlines, owners, and dependencies. Tracking this work manually can make urgent tasks difficult to identify and can allow dependent work to begin too early. This application centralizes job information and applies data structures and algorithms to support search, ordering, dependency validation, and scheduling.

## 3. Objectives

- Provide a simple and responsive website for managing IT jobs.
- Persist job and activity information in SQLite.
- Support job lifecycle operations and progress tracking.
- Respect prerequisite relationships between jobs.
- Apply selected syllabus data structures and algorithms in real application workflows.
- Keep the interface focused on job management; do not expose a separate DS Lab.

## 4. Technology stack

Python, Flask, SQLite, HTML, CSS, and vanilla JavaScript. Flask handles routing, validation, sessions, and application logic. SQLite stores users, jobs, dependencies, and activity. Python modules implement the custom data structures and algorithms.

## 5. Functional modules

1. **Authentication:** registration, login, logout, password hashing, and protected routes.
2. **Dashboard:** total jobs, scheduled/running/completed counts, workload summaries, deadlines, and recent activity.
3. **Job management:** create, edit, view, search, filter, sort, start, update progress, complete, cancel, and delete.
4. **Dependency management:** select prerequisite jobs; reject invalid references and circular dependencies; prevent premature starts.
5. **Schedule:** view jobs by date and deadline.
6. **Team workload:** summarize assignments and progress by team.
7. **Activity history:** retain job actions for traceability.
8. **Greedy scheduler:** choose the next eligible job based on priority and deadline.

## 6. Data structures and algorithm integration

### Phase 1 — Linear data structures

- **Linked list:** in-memory job registry; supports insertion, deletion, traversal, and lookup.
- **FIFO queue:** represents scheduled jobs in arrival order.
- **Priority queue:** orders scheduled jobs by High, Medium, and Low priority.
- **Stack:** assembles activity history in newest-first order.

These structures are backend implementation details used by application operations. They are not exposed as lab exercises or push/pop/enqueue/dequeue screens.

### Phase 2 — Hierarchical and graph structures

- **Binary Search Tree:** indexes job records by their job ID and supports lookup.
- **Dependency graph:** models prerequisite relationships between jobs.
- **Topological ordering:** validates that dependency relationships are acyclic and provides a valid prerequisite ordering.
- **Breadth-first search:** provides graph traversal support.

### Phase 3 — Searching and sorting

- **Linear search:** partial matching across job ID, title, and team.
- **Binary search:** exact job-ID lookup against a sorted sequence.
- **Merge sort:** ordering jobs by title, date, priority, progress, or creation time.

### Phase 4 — Greedy scheduling

The scheduler first filters out jobs that are not in Scheduled status and jobs whose prerequisites are incomplete. From the remaining eligible jobs it chooses the job with the highest priority. If priorities are equal, the earliest deadline is selected; further ties use the earliest start date and then job ID. The selected job is started through the dashboard's Run scheduler action.

## 7. Database design

- **users:** user ID, full name, unique email, password hash, creation timestamp.
- **jobs:** job ID, title, description, team, priority, status, start date, end date, progress, creator, creation timestamp, update timestamp.
- **dependencies:** job ID and prerequisite job ID, with foreign-key constraints.
- **activity:** activity ID, user ID, related job ID, action, details, and timestamp.

## 8. Validation and business rules

- Email format and duplicate email checks during registration.
- Password minimum length and letter/number requirement; passwords are hashed.
- Required job title and team, valid priority, valid dates, and progress between 0 and 100.
- End date cannot precede start date.
- A job can start only when scheduled and all prerequisites are complete.
- Only running jobs can be completed or have progress updated.
- Circular dependency relationships are rejected.

## 9. Limitations

The scheduler simulates decisions and status transitions in a single Flask application. It is not a distributed execution engine and does not run work on multiple physical or virtual machines. The application uses a single local SQLite database, which is suitable for a small academic demonstration.

## 10. Conclusion

The IT Job Scheduling System turns the original simulator into a user-facing job management application. Its selected data structures and algorithms are integrated into real operations rather than presented as isolated lab demonstrations. The project covers meaningful portions of all four syllabus phases while keeping the interface focused on creating, assigning, scheduling, and tracking IT work.
