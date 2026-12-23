# Activity and State Diagrams

## Task Creation Activity

```mermaid
flowchart TD
    A([Start]) --> B[Open Studywell]
    B --> C[Click Add a task]
    C --> D[Enter task details]
    D --> E[Submit form]
    E --> F{Input valid?}

    F -- No --> G[Display validation error]
    G --> D

    F -- Yes --> H[Save task in SQLite]
    H --> I[Reload task list]
    I --> J[Update summary statistics]
    J --> K([End])
```

## Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Todo
    Todo --> InProgress: Edit status
    Todo --> Done: Complete task
    InProgress --> Done: Complete task
    InProgress --> Todo: Edit status
    Done --> Todo: Reopen task
    Done --> InProgress: Edit status
    Todo --> [*]: Delete
    InProgress --> [*]: Delete
    Done --> [*]: Delete or bulk delete
```

Tasks may also be created with any valid status. The default
status is todo.

Overdue is a calculated condition, not a stored task status.
An unfinished task becomes overdue when its due date is
earlier than the current local date.
