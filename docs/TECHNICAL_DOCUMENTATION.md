# Technical Documentation

## 1. Project Overview

Studywell is a student task management web application
with a Flask backend, SQLite database, and JavaScript frontend.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Flask | Web application and REST API |
| SQLite | Persistent data storage |
| HTML and Jinja | Page structure and templates |
| CSS | Styling and responsive layout |
| JavaScript | Client-side interactions |
| Pytest | Automated Python tests |
| Playwright | Browser testing |
| Node.js | JavaScript tests |
| GitHub Actions | Automated testing and deployment |
| Azure App Service | Target hosting platform |
| Gunicorn | Production WSGI server |

## 3. Project Structure

```text
student-task-managerr/
├── main.py
├── task_duplication.py
├── bulk_delete.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   ├── app.css
│   ├── theme.js
│   ├── theme.css
│   ├── calendar-view.js
│   ├── calendar-view.css
│   ├── duplicate-task.js
│   ├── bulk-delete.js
│   └── overdue-tasks.js
├── tests/
├── docs/
└── .github/
    └── workflows/
```

## 4. Backend Components

### main.py

Contains the application factory, database configuration,
task routes, validation, and API error handling.

- create_app(): Initializes Flask.
- get_db(): Manages connections and transactions.
- initialize_database(): Creates the tasks table.
- validate_task(): Validates task input.
- api_error(): Returns JSON error responses.

### task_duplication.py

Registers the duplication endpoint. Copies task information
while generating a new ID and timestamps and resetting
the status to todo.

### bulk_delete.py

Registers the bulk deletion endpoint and returns the number
of completed tasks removed.

## 5. Frontend Components

| File | Responsibility |
|---|---|
| app.js | Task forms, rendering, filtering, searching, sorting, statistics and CSV export |
| app.css | Main application styling |
| theme.js | Theme switching and preference storage |
| theme.css | Dark theme styling |
| calendar-view.js | Calendar rendering and month navigation |
| calendar-view.css | Calendar styling |
| duplicate-task.js | Task duplication controls |
| bulk-delete.js | Bulk deletion controls |
| overdue-tasks.js | Overdue calculation and dedicated overdue view |

## 6. REST API Documentation

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Load homepage |
| GET | /api/health | Application health |
| GET | /api/tasks | Retrieve tasks |
| POST | /api/tasks | Create task |
| PATCH | /api/tasks/{id} | Update task |
| DELETE | /api/tasks/{id} | Delete task |
| POST | /api/tasks/{id}/duplicate | Duplicate task |
| DELETE | /api/tasks/completed | Delete completed tasks |

### Query Parameters

| Parameter | Purpose |
|---|---|
| status | Filter by status |
| priority | Filter by priority |
| search | Search title, course, and description |
| due_from | Inclusive start date |
| due_to | Inclusive end date |

Example:

```text
GET /api/tasks?priority=high&status=todo
```

Filters may be combined. Date filters require YYYY-MM-DD.
Undated tasks are excluded when date filtering is active.

### Create Task Example

```json
{
  "title": "Study algorithms",
  "course": "Algorithms",
  "due_date": "2026-12-30",
  "priority": "high",
  "status": "todo",
  "description": "Review sorting algorithms"
}
```

A successful creation returns the task record, a unique
identifier, timestamps, and HTTP 201.

### Update Task Example

```json
{
  "status": "done"
}
```

PATCH updates only the supplied fields.

### Bulk Deletion Example Response

```json
{
  "deleted_count": 3
}
```

### HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful retrieval, update, or bulk deletion |
| 201 | Task created or duplicated |
| 204 | Task deleted successfully |
| 400 | Invalid request or validation error |
| 404 | Task does not exist |

## 7. Database

SQLite stores records in the tasks table.

Default local database:

`instance/student_tasks.sqlite3`

The DATABASE environment variable can override this path.
The intended Azure database location is:

`/home/data/student_tasks.sqlite3`

Connections use transaction management and parameterized SQL.

See [Database Design](diagrams/database.md).

## 8. Feature Integration

- Search, status, priority, and date filters can be combined.
- Search is debounced by 300 milliseconds.
- Tasks can be sorted by due date or priority.
- Missing due dates appear last when sorting by due date.
- Overall statistics represent all tasks.
- Calendar view respects the active overdue filter.
- CSV export respects the active overdue filter.
- Overdue tasks are unfinished tasks with past due dates.
- Duplicated tasks start with todo status.
- Bulk deletion removes all completed tasks, including
  completed tasks hidden by filters, after confirmation.

## 9. Local Installation

```bash
git clone https://github.com/omarrhamam/student-task-managerr.git
cd student-task-managerr
python -m pip install -r requirements.txt
python main.py
```

Open:

http://127.0.0.1:5000

Flask debug mode is intended for local development only.

## 10. Testing

Install test dependencies:

```bash
python -m pip install pytest pytest-cov playwright
```

Run Python tests:

```bash
python -m pytest -v
```

Run JavaScript tests:

```bash
node --test tests/overdue-tasks.test.cjs
```

Browser tests require Playwright and Google Chrome.

The tests cover core CRUD operations, filtering, validation,
duplication, bulk deletion, calendar, theme, CSV export,
and overdue logic.

GitHub Actions also produces a Python coverage report.

## 11. Continuous Integration and Deployment

The workflow is stored in:

`.github/workflows/tests.yml`

The workflow performs automated Python and JavaScript tests.

The deployment job targets Azure App Service and is designed
to run only after tests pass and changes reach main.

Deployment requires repository configuration and an active
Azure web application.

See [Deployment Instructions](DEPLOYMENT.md).

Actual live availability and automated deployment must be
verified before final submission.

## 12. Git Workflow

1. Update main.
2. Create a dedicated branch.
3. Implement assigned changes.
4. Run relevant tests.
5. Commit and push.
6. Create a pull request.
7. Review changes and check test results.
8. Merge into main.
9. Update GitHub issues and project tracking.

## 13. Maintenance and Limitations

The application uses a shared workspace without authentication
or per-user data separation.

Database files should be backed up before destructive
maintenance.

Production credentials must remain outside the repository.
The deployed application is for educational demonstration
and should not contain sensitive personal data.
