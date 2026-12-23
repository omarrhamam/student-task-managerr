# Sequence Diagrams

## Creating a Task

```mermaid
sequenceDiagram
    actor Student
    participant UI as Browser Interface
    participant API as Flask API
    participant Validator
    participant DB as SQLite

    Student->>UI: Enter task details
    Student->>UI: Save task
    UI->>API: POST /api/tasks
    API->>Validator: Validate payload

    alt Valid input
        Validator-->>API: Validated task
        API->>DB: INSERT task
        DB-->>API: Created task
        API-->>UI: HTTP 201
        UI->>API: GET /api/tasks
        API->>DB: SELECT tasks
        DB-->>API: Task records
        API-->>UI: Task list
        UI-->>Student: Display updated tasks
    else Invalid input
        Validator-->>API: Validation error
        API-->>UI: HTTP 400
        UI-->>Student: Display error
    end
```

## Filtering Tasks

```mermaid
sequenceDiagram
    actor Student
    participant UI as JavaScript
    participant API as Flask API
    participant DB as SQLite

    Student->>UI: Select filters or enter search
    UI->>API: GET /api/tasks with query parameters
    API->>API: Validate filters
    API->>DB: Execute parameterized SELECT
    DB-->>API: Matching records
    API-->>UI: JSON task list
    UI->>UI: Apply selected sorting
    UI-->>Student: Display matching tasks
```

## Duplicating a Task

```mermaid
sequenceDiagram
    actor Student
    participant UI as Browser
    participant API as Flask API
    participant DB as SQLite

    Student->>UI: Click duplicate
    UI->>API: POST /api/tasks/id/duplicate
    API->>DB: Copy task with new ID and todo status

    alt Task exists
        DB-->>API: Duplicated task
        API-->>UI: HTTP 201
        UI->>API: GET /api/tasks
        API-->>UI: Updated task list
        UI-->>Student: Display duplicated task
    else Task not found
        API-->>UI: HTTP 404
        UI-->>Student: Display error
    end
```
