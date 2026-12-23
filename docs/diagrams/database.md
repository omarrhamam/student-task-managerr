# Database Design

## Entity Relationship Diagram

```mermaid
erDiagram
    TASKS {
        INTEGER id PK
        TEXT title
        TEXT course
        TEXT due_date
        TEXT priority
        TEXT status
        TEXT description
        TEXT created_at
        TEXT updated_at
    }
```

The application contains one main entity. Courses are stored
as text attributes, and user accounts are not implemented.

## Data Dictionary

| Field | Type | Description |
|---|---|---|
| id | INTEGER | Auto-incremented primary key |
| title | TEXT | Required task title |
| course | TEXT | Optional course name |
| due_date | TEXT | ISO date or NULL |
| priority | TEXT | low, medium, or high |
| status | TEXT | todo, in_progress, or done |
| description | TEXT | Optional task notes |
| created_at | TEXT | UTC creation timestamp |
| updated_at | TEXT | UTC modification timestamp |

## Validation Rules

- Title: required, maximum 120 characters.
- Course: maximum 80 characters.
- Description: maximum 2000 characters.
- Due dates: YYYY-MM-DD or empty.
- Default priority: medium.
- Default status: todo.

Validation is implemented in main.py.

## Database Location

Locally:

`instance/student_tasks.sqlite3`

The DATABASE environment variable can override the default
location for persistent storage during deployment.

Database operations use parameterized SQL and managed
connections.
