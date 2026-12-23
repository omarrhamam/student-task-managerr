# Class Diagram

## Overview

Studywell uses a functional Flask architecture. This conceptual
class diagram represents the task entity and logical components.

```mermaid
classDiagram
    class Task {
        +int id
        +string title
        +string course
        +string due_date
        +string priority
        +string status
        +string description
        +string created_at
        +string updated_at
    }

    class TaskAPI {
        +list_tasks()
        +create_task()
        +update_task(task_id)
        +delete_task(task_id)
        +duplicate_task(task_id)
        +delete_completed_tasks()
    }

    class Database {
        +initialize_database()
        +get_db()
    }

    class TaskValidator {
        +validate_task(payload, partial)
    }

    class TaskInterface {
        +loadTasks()
        +renderTasks()
        +openDialog()
        +toggleTask()
        +deleteTask()
        +exportTasksToCSV()
    }

    class CalendarView {
        +renderCalendar()
        +changeMonth(step)
    }

    class OverdueFilter {
        +isOverdue(task)
        +filterOverdue(tasks)
    }

    TaskInterface ..> TaskAPI : HTTP requests
    TaskAPI ..> TaskValidator : validates
    TaskAPI ..> Database : accesses
    Database ..> Task : stores
    TaskInterface ..> Task : displays
    CalendarView ..> Task : displays deadlines
    CalendarView ..> OverdueFilter : filters
    TaskInterface ..> OverdueFilter : filters exports
```

## Implementation Mapping

- Task: SQLite tasks table and task dictionaries.
- TaskAPI: main.py, task_duplication.py and bulk_delete.py.
- Database: database functions in main.py.
- TaskValidator: validate_task() in main.py.
- TaskInterface: static/app.js.
- CalendarView: static/calendar-view.js.
- OverdueFilter: static/overdue-tasks.js.

These are conceptual components, not literal Python classes.
