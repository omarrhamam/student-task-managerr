# System Architecture

Studywell follows a three-layer architecture.

```mermaid
flowchart TD
    Student[Student]

    subgraph Presentation["Presentation Layer"]
        Browser[Web Browser]
        HTML[HTML and Jinja Template]
        CSS[CSS Stylesheets]
        JS[JavaScript]
        Storage[(Browser Local Storage)]
    end

    subgraph Application["Application Layer"]
        Flask[Flask Application]
        API[REST API Routes]
        Validation[Input Validation]
        Duplicate[Task Duplication]
        BulkDelete[Bulk Deletion]
    end

    subgraph Data["Data Layer"]
        SQLite[(SQLite Database)]
    end

    Student --> Browser
    Browser --> HTML
    Browser --> CSS
    Browser --> JS
    JS <--> Storage
    JS <-->|HTTP and JSON| Flask
    Flask --> API
    API --> Validation
    API --> Duplicate
    API --> BulkDelete
    API <--> SQLite
    Duplicate <--> SQLite
    BulkDelete <--> SQLite
```

## Presentation Layer

Provides task forms, task lists, filters, calendar visualization,
theme switching, summary statistics, and CSV export.

## Application Layer

Processes HTTP requests, validates input, executes operations,
and returns JSON responses.

## Data Layer

Stores task records persistently using SQLite.

## Deployment Architecture

```mermaid
flowchart LR
    Developer --> GitHub
    GitHub --> Actions[GitHub Actions]
    Actions --> Tests[Automated Tests]
    Tests --> Deploy[Deployment Job]
    Deploy --> Azure

    Student[Student Browser] --> Azure

    subgraph Azure["Azure App Service"]
        Gunicorn --> Flask
        Flask --> SQLite[(Persistent SQLite Storage)]
    end
```

The deployment workflow targets Azure App Service and runs
after testing succeeds on main. Live deployment and storage
persistence must be verified during final hosting setup.
