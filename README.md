# Studywell: Student Task Manager

[![Tests](https://github.com/omarrhamam/student-task-managerr/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/omarrhamam/student-task-managerr/actions/workflows/tests.yml)

**Live app:** [Studywell – Student Task Manager](https://studywell-c2a7duc2acetbgag.austriaeast-01.azurewebsites.net)

## Project overview

Studywell helps students keep their university work in one place. Each task has a title and can have a course, a due date, a priority, a status and notes.

**Features**

- Add, edit, complete, reopen and delete tasks
- Search by title, course or notes
- Filter by status, priority and due-date range
- Sort by due date or priority
- See tasks on a monthly calendar
- See overdue tasks in their own view
- Duplicate a task, or delete all completed tasks at once
- Export tasks to a CSV file for Excel or Google Sheets
- Switch between light and dark mode

**Built with** Python, Flask, SQLite, HTML, CSS and JavaScript.

There are no user accounts in this version. Everyone who opens the same copy of the app sees and can change the same tasks, so do not enter private information in the live app.

## Local setup

You need [Python 3.10 or later](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads).

**1. Get the code**

```sh
git clone https://github.com/omarrhamam/student-task-managerr.git
cd student-task-managerr
```

**2. Start the app**

On Windows, double-click `run.bat`. It installs Flask the first time and opens the app in your browser.

On macOS or Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

**3. Open it** at <http://127.0.0.1:5000>. Press `Ctrl+C` in the terminal to stop.

Tasks are saved in `instance/student_tasks.sqlite3` on your computer.

## Run the tests

Activate the virtual environment first: `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install pytest playwright
python -m pytest
node --test tests/overdue-tasks.test.cjs
```

The browser tests need Google Chrome and are skipped without it. The last command needs [Node.js](https://nodejs.org/).

GitHub Actions runs all tests on every pull request. After a merge into `main`, it also deploys the app once hosting is configured.

## Documentation

| Document | Content |
| --- | --- |
| [Requirements](docs/SRS.md) | What the system must do |
| [Technical documentation](docs/TECHNICAL_DOCUMENTATION.md) | Code structure and API |
| [Deployment](docs/DEPLOYMENT.md) | How the app goes online |
| [Milestones](docs/MILESTONES.md) and [Scrum meetings](docs/SCRUM.md) | How the project was planned |

**Diagrams:** [use case](docs/diagrams/use-case.md), [class](docs/diagrams/class.md), [sequence](docs/diagrams/sequence.md), [activity and state](docs/diagrams/activity.md), [database](docs/diagrams/database.md), [architecture](docs/diagrams/architecture.md)

## Team

| Member | Phase 1 | Phase 2 features |
| --- | --- | --- |
| Omar | Flask backend | Priority filter, due-date filter |
| Moataz | JavaScript | Search debounce, priority sorting |
| Menna | CSS | Dark mode, calendar view |
| Amr | Project setup | Task duplication, bulk deletion |
| Nour | HTML | CSV export, overdue view |
