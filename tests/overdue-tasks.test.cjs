
const assert = require("node:assert/strict");
const { test } = require("node:test");

const {
  localToday,
  isOverdue,
  filterOverdue,
} = require("../static/overdue-tasks.js");

const TODAY = "2026-12-22";

test("Unfinished tasks with past deadlines are overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: "2026-12-20",
        status: "todo",
      },
      TODAY
    ),
    true
  );
});

test("In-progress tasks can be overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: "2026-12-20",
        status: "in_progress",
      },
      TODAY
    ),
    true
  );
});

test("Completed tasks are not overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: "2026-12-20",
        status: "done",
      },
      TODAY
    ),
    false
  );
});

test("Tasks due today are not overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: TODAY,
        status: "todo",
      },
      TODAY
    ),
    false
  );
});

test("Future tasks are not overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: "2026-12-25",
        status: "todo",
      },
      TODAY
    ),
    false
  );
});

test("Tasks without deadlines are not overdue", () => {
  assert.equal(
    isOverdue(
      {
        due_date: null,
        status: "todo",
      },
      TODAY
    ),
    false
  );
});

test("Overdue filter returns only matching tasks", () => {
  const tasks = [
    {
      title: "Math",
      due_date: "2026-12-20",
      status: "todo",
    },
    {
      title: "Python",
      due_date: "2026-12-25",
      status: "todo",
    },
    {
      title: "Physics",
      due_date: "2026-12-19",
      status: "done",
    },
  ];

  const result = filterOverdue(tasks, TODAY);

  assert.equal(result.length, 1);
  assert.equal(result[0].title, "Math");
});

test("Local date uses YYYY-MM-DD format", () => {
  assert.equal(
    localToday(new Date(2026, 11, 22, 10)),
    "2026-12-22"
  );
});
