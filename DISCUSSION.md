# Final Discussion Guide

Everyone must attend. Each member explains their own features, code, branches, pull requests and commits.

## Before the discussion

- [ ] The discussion slot is confirmed
- [ ] The live link opens and is in the README
- [ ] The latest run on `main` is green in the [Actions tab](https://github.com/omarrhamam/student-task-managerr/actions)
- [ ] All finished issues are closed and the project board is up to date
- [ ] Each member has read their own code line by line and practised explaining it
- [ ] The app also runs on one laptop, in case the internet fails
- [ ] Demo tasks are ready: one overdue, one due today, one completed, one with an Arabic title

## Demo order

| Step | Show | Speaker |
| --- | --- | --- |
| 1 | What Studywell is, and the live link | Omar |
| 2 | Add a task, edit it and complete it. Filter by priority and by date | Omar |
| 3 | Search while typing, then sort by priority | Moataz |
| 4 | Duplicate a task, then delete all completed tasks | Amr |
| 5 | Open the overdue view and export it to CSV | Nour |
| 6 | Switch to the calendar, add a task from a day, then turn on dark mode | Menna |
| 7 | Tests and the deployment pipeline in GitHub Actions | Menna |
| 8 | Diagrams, SRS and milestones | Omar |

## Who explains what

| Member | Features | Main code | Pull requests |
| --- | --- | --- | --- |
| Omar | Priority filter, due-date filter | `list_tasks()` in `main.py` | [#12](https://github.com/omarrhamam/student-task-managerr/pull/12), [#13](https://github.com/omarrhamam/student-task-managerr/pull/13) |
| Moataz | Search debounce, priority sorting | `static/app.js` | [#15](https://github.com/omarrhamam/student-task-managerr/pull/15), [#16](https://github.com/omarrhamam/student-task-managerr/pull/16) |
| Amr | Task duplication, bulk deletion | `task_duplication.py`, `bulk_delete.py`, `static/duplicate-task.js`, `static/bulk-delete.js` | [#17](https://github.com/omarrhamam/student-task-managerr/pull/17), [#18](https://github.com/omarrhamam/student-task-managerr/pull/18) |
| Menna | Dark mode, calendar view | `static/theme.js`, `static/theme.css`, `static/calendar-view.js`, `static/calendar-view.css` | [#19](https://github.com/omarrhamam/student-task-managerr/pull/19), [#20](https://github.com/omarrhamam/student-task-managerr/pull/20) |
| Nour | CSV export, overdue view | `exportTasksToCSV()` in `static/app.js`, `static/overdue-tasks.js` | [#42](https://github.com/omarrhamam/student-task-managerr/pull/42), [#44](https://github.com/omarrhamam/student-task-managerr/pull/44) |

## Questions for each member

### Omar

**How do several filters work together?**
Each filter adds a condition to a list. The conditions are joined with `AND` into one SQL query.

**How is SQL injection prevented?**
Values are never written into the SQL text. The query contains `?`, and SQLite receives the values separately.

**What happens to tasks without a date when the date filter is on?**
They are left out, because an empty date is not inside any range.

### Moataz

**What is debounce, and why use it?**
The app waits 300 milliseconds after the last key press before it searches. Typing one word sends one request instead of one per letter.

**What if an old answer arrives after a new one?**
Each load gets a number in `latestLoad`. An answer with an older number is ignored.

**Where does sorting happen?**
In the browser, on tasks that are already loaded. It needs no new request.

### Amr

**What changes in a duplicated task?**
It gets a new ID and new timestamps, and its status becomes `todo`. The other fields are copied.

**Why does the app ask before bulk deletion?**
It cannot be undone, and it also removes completed tasks hidden by the current filters.

**Why are these features in separate Python files?**
Each file registers its own route, so `main.py` stays shorter and members change different files.

### Menna

**How does dark mode change the colors?**
`theme.js` sets `data-theme="dark"` on the page, and `theme.css` changes the colors for that value.

**How is the choice remembered?**
It is saved in the browser's `localStorage`. On a first visit, the app follows the device setting.

**How does the calendar build a month?**
`daysToShow()` lists full weeks from Sunday to Saturday. `groupByDueDate()` puts each task under its date, and `renderCalendar()` draws the result.

**What do the browser tests do?**
They open the real page in Chrome and use it like a student: add tasks, search, sort, open the calendar and export.

### Nour

**When is a task overdue?**
When its due date is before today and it is not completed. A task due today is not overdue.

**Why use the browser's date and not the server's?**
The server can be in another time zone. The student's own date gives the correct answer.

**How does Arabic text stay correct in Excel?**
The file starts with a UTF-8 mark that tells Excel how to read it.

**Why does the export sometimes add `'` before a value?**
Text that starts with `=`, `+`, `-` or `@` could run as a formula in Excel. The mark keeps it as text.

## Questions for everyone

**Why Flask and SQLite?**
Both are small and simple to set up, and they are enough for this project. SQLite allows one write at a time, so a larger system would need a database server.

**What is the difference between `POST`, `PATCH` and `DELETE`?**
`POST` creates a task, `PATCH` changes some of its fields and `DELETE` removes it.

**Why check input on the server if the form already checks it?**
Anyone can send requests to the API without using the form.

**Why use branches and pull requests?**
Work stays separate until it is tested and reviewed, and the history shows who did what.

**What happens after a merge into `main`?**
GitHub Actions runs the tests. If they pass and hosting is configured, it deploys the app and checks `/api/health`.

**Why is there no login?**
It is outside the scope of this version, and the SRS lists it as a limitation. The next step would be user accounts and an owner for each task.

**What would you improve next?**
User accounts, reminders before a due date, and a database server for more users.
