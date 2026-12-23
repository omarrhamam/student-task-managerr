# Use Case Diagram

## Actor

The student interacts with Studywell to manage academic responsibilities.

```mermaid
flowchart LR
    Student[Student]

    subgraph Studywell["Studywell System"]
        A([Create task])
        B([View tasks])
        C([Edit task])
        D([Delete task])
        E([Complete or reopen task])
        F([Search tasks])
        G([Filter tasks])
        H([Sort tasks])
        I([Switch theme])
        J([View calendar])
        K([Duplicate task])
        L([Delete completed tasks])
        M([Export CSV])
        N([View overdue tasks])
        O([View statistics])
    end

    Student --- A
    Student --- B
    Student --- C
    Student --- D
    Student --- E
    Student --- F
    Student --- G
    Student --- H
    Student --- I
    Student --- J
    Student --- K
    Student --- L
    Student --- M
    Student --- N
    Student --- O
```

## Description

The student can manage tasks throughout their lifecycle, organize
tasks using search and filters, visualize deadlines through a
calendar, and export task information.

This diagram uses Mermaid flowchart notation to represent UML
use cases and the system boundary.
