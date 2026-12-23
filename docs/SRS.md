# Software Requirements Specification

## 1. Introduction

### 1.1 Purpose

Studywell is a web-based task management application designed
to help students organize academic responsibilities, manage
deadlines, and monitor their progress.

This document defines functional requirements, non-functional
requirements, interfaces, constraints, and acceptance criteria.

### 1.2 Scope

The system provides task management, searching, filtering,
sorting, calendar visualization, theme customization,
task duplication, bulk deletion, CSV export, and overdue
task tracking.

### 1.3 Intended Users

University and school students managing assignments,
examinations, projects, and study activities.

## 2. Overall Description

The application uses Python, Flask, SQLite, HTML, CSS, and
JavaScript.

Users interact with the system through a modern web browser.
Task information is stored persistently in SQLite.

The current version provides a shared workspace without
individual user authentication.

## 3. Functional Requirements

| ID | Requirement | Acceptance Criteria |
|---|---|---|
| FR-01 | Create tasks | Valid tasks are saved and displayed. |
| FR-02 | View tasks | Existing tasks are retrieved and displayed. |
| FR-03 | Edit tasks | Changes to task fields are saved. |
| FR-04 | Delete tasks | A selected task is removed after confirmation. |
| FR-05 | Manage status | Tasks can be completed and reopened. |
| FR-06 | Status filtering | Tasks match the selected status. |
| FR-07 | Search | Titles, courses, and descriptions can be searched. |
| FR-08 | Priority filtering | Tasks match the selected priority. |
| FR-09 | Date filtering | Tasks match the inclusive date range. |
| FR-10 | Search debounce | Search waits 300 milliseconds after typing stops. |
| FR-11 | Task sorting | Tasks can be sorted by due date or priority. |
| FR-12 | Dark mode | Theme preferences can be saved locally. |
| FR-13 | Calendar view | Dated tasks appear in the corresponding calendar dates. |
| FR-14 | Task duplication | A copy receives a new ID and todo status. |
| FR-15 | Bulk deletion | Completed tasks are deleted after confirmation. |
| FR-16 | CSV export | The current filtered task set can be exported. |
| FR-17 | Overdue tasks | Unfinished tasks with past due dates can be displayed. |
| FR-18 | Statistics | Overall total, in-progress, and completed counts appear. |
| FR-19 | Combined filters | Status, priority, search, and date filters work together. |
| FR-20 | Health endpoint | The server provides an application health response. |

## 4. Non-Functional Requirements

### 4.1 Usability

- Clear and responsive user interface.
- Accessible form controls and labels.
- Desktop and mobile support.
- Meaningful validation and error messages.

### 4.2 Performance

- Debounced search to reduce unnecessary network requests.
- Database-level filtering.
- Client-side sorting of retrieved tasks.

### 4.3 Reliability

- Persistent task storage between restarts.
- Rejection of invalid task input.
- Database transaction handling with commit and rollback.
- Correct integration between related features.

### 4.4 Security

- Parameterized database queries.
- API input validation.
- Safe rendering of user-supplied text.
- CSV formula-injection protection for recognized prefixes.
- No deployment credentials committed to the repository.

### 4.5 Maintainability

- Dedicated feature branches.
- Pull request review.
- Clear individual commit history.
- Maintained technical documentation.
- Automated regression testing.

### 4.6 Availability

- The final application shall be accessible online.
- Automated testing shall be configured through GitHub Actions.
- Deployment shall run after successful tests on main.

Live hosting and automated deployment require final verification.

## 5. External Interfaces

### 5.1 User Interface

- Sidebar navigation.
- Task list and task form.
- Search and filter controls.
- Sorting controls.
- Calendar view.
- Theme toggle.
- Statistics cards.
- CSV export button.
- Bulk deletion control.

### 5.2 Software Interfaces

- Flask REST API.
- JSON requests and responses.
- SQLite database.
- Browser local storage.

## 6. Data Requirements

Each task includes a unique ID, title, course, optional due
date, priority, status, description, creation timestamp,
and modification timestamp.

| Field | Validation |
|---|---|
| Title | Required; maximum 120 characters |
| Course | Maximum 80 characters |
| Due date | ISO date or empty |
| Priority | low, medium, high |
| Status | todo, in_progress, done |
| Description | Maximum 2000 characters |

## 7. Constraints and Assumptions

- Python and Flask are required on the server.
- The client uses a modern browser.
- SQLite is used as the database.
- Overdue calculations use the browser's local date.
- Theme and calendar preferences depend on browser storage.

## 8. Limitations

- No individual user accounts or authentication.
- No separation of tasks between different users.
- No push notifications or reminders.
- No external calendar synchronization.
- The SQLite architecture is intended for the current scale.

The deployed application is intended for educational
demonstration and should not contain sensitive personal data.

## 9. Final Acceptance Criteria

- All ten additional team features are integrated.
- Core task management operations work correctly.
- Feature interactions function correctly.
- Required automated tests pass.
- System design and technical documentation are complete.
- CI/CD is configured and verified.
- The application is accessible through a live URL.
- The README contains the live URL.
- All members can explain their contributions.

## 10. Related Documentation

- [System Design Diagrams](diagrams/)
- [Technical Documentation](TECHNICAL_DOCUMENTATION.md)
- [Project Milestones](MILESTONES.md)
- [Scrum Meeting Notes](SCRUM.md)
