const taskList = document.querySelector("#task-list");
const taskDialog = document.querySelector("#task-dialog");
const taskForm = document.querySelector("#task-form");
const loadingState = document.querySelector("#loading-state");
const formError = document.querySelector("#form-error");
const toast = document.querySelector("#toast");

let tasks = [];
let currentFilter = "all";
let searchTerm = "";
let currentPriority = "all";
let dueFrom = "";
let dueTo = "";

// NEW FEATURE: Priority sorting
let sortMode = "due_asc";

let toastTimeout;
let latestLoad = 0;

// Search debounce
let searchTimeout;
const SEARCH_DELAY = 300;

const filterNames = {
  all: "All tasks",
  todo: "To do",
  in_progress: "In progress",
  done: "Completed",
};

function localDate(value) {
  return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("is-visible");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => toast.classList.remove("is-visible"), 2400);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || "Something went wrong. Please try again.");
  }

  return response.status === 204 ? null : response.json();
}

async function loadTasks() {
  // Cancel any pending debounced search
  clearTimeout(searchTimeout);

  const loadId = ++latestLoad;
  loadingState.hidden = false;
  taskList.replaceChildren();

  const params = new URLSearchParams();

  if (currentFilter !== "all") {
    params.set("status", currentFilter);
  }

  if (currentPriority !== "all") {
    params.set("priority", currentPriority);
  }

  if (searchTerm) {
    params.set("search", searchTerm);
  }

  // Due-date range filtering
  if (dueFrom) {
    params.set("due_from", dueFrom);
  }

  if (dueTo) {
    params.set("due_to", dueTo);
  }

  // Fetch all tasks separately when filters are active
  // so the summary statistics remain accurate.
  const hasActiveFilters =
    currentFilter !== "all" ||
    currentPriority !== "all" ||
    Boolean(searchTerm) ||
    Boolean(dueFrom) ||
    Boolean(dueTo);

  try {
    const [filteredTasks, allTasks] = await Promise.all([
      requestJson(`/api/tasks?${params}`),
      hasActiveFilters
        ? requestJson("/api/tasks")
        : Promise.resolve(null),
    ]);

    if (loadId !== latestLoad) return;

    tasks = filteredTasks;

    updateSummary(allTasks || filteredTasks);
    renderTasks(filteredTasks);

  } catch (error) {
    if (loadId === latestLoad) {
      renderMessage("We couldn’t load your tasks", error.message);
    }
  } finally {
    if (loadId === latestLoad) {
      loadingState.hidden = true;
    }
  }
}

function updateSummary(allTasks) {
  const total = allTasks.length;

  const inProgress = allTasks.filter(
    (task) => task.status === "in_progress"
  ).length;

  const done = allTasks.filter(
    (task) => task.status === "done"
  ).length;

  document.querySelector("#total-stat").textContent = total;
  document.querySelector("#progress-stat").textContent = inProgress;
  document.querySelector("#done-stat").textContent = done;
  document.querySelector("#all-count").textContent = total;
}

function renderMessage(title, message, icon = "✦") {
  const container = document.createElement("div");
  container.className = "empty-state";

  const illustration = document.createElement("div");
  illustration.className = "empty-illustration";
  illustration.textContent = icon;

  const heading = document.createElement("h3");
  heading.textContent = title;

  const description = document.createElement("p");
  description.textContent = message;

  container.append(illustration, heading, description);
  taskList.replaceChildren(container);
}

function renderTasks(taskItems) {
  document.querySelector("#list-title").firstChild.textContent =
    `${filterNames[currentFilter]} `;

  document.querySelector("#visible-count").textContent = taskItems.length;

  if (taskItems.length === 0) {
    const isFiltered =
      currentFilter !== "all" ||
      currentPriority !== "all" ||
      Boolean(searchTerm) ||
      Boolean(dueFrom) ||
      Boolean(dueTo);

    renderMessage(
      isFiltered ? "No tasks found" : "A fresh start",
      isFiltered
        ? "Try changing your filters or search to find your tasks."
        : "Add your first task and make today count."
    );

    return;
  }

  // NEW FEATURE: Priority sorting
  const priorityRank = {
    high: 3,
    medium: 2,
    low: 1,
  };

  function compareDueDates(a, b, ascending = true) {
    if (!a.due_date) return b.due_date ? 1 : 0;
    if (!b.due_date) return -1;

    return ascending
      ? a.due_date.localeCompare(b.due_date)
      : b.due_date.localeCompare(a.due_date);
  }

  const sortedTasks = [...taskItems].sort((a, b) => {
    switch (sortMode) {
      case "priority_desc":
        return (
          priorityRank[b.priority] - priorityRank[a.priority] ||
          compareDueDates(a, b)
        );

      case "priority_asc":
        return (
          priorityRank[a.priority] - priorityRank[b.priority] ||
          compareDueDates(a, b)
        );

      case "due_desc":
        return compareDueDates(a, b, false);

      case "due_asc":
      default:
        return compareDueDates(a, b);
    }
  });

  const fragment = document.createDocumentFragment();

  for (const task of sortedTasks) {
    fragment.append(createTaskRow(task));
  }

  taskList.replaceChildren(fragment);
}

function createTaskRow(task) {
  const row = document.createElement("article");
  row.className = "task-row";

  const check = document.createElement("button");
  check.type = "button";
  check.className = `task-check${task.status === "done" ? " is-done" : ""}`;
  check.textContent = task.status === "done" ? "✓" : "";

  check.setAttribute(
    "aria-label",
    task.status === "done" ? "Mark as to do" : "Mark as completed"
  );

  check.addEventListener("click", () => toggleTask(task));

  const details = document.createElement("div");

  const title = document.createElement("span");
  title.className = `task-name${task.status === "done" ? " is-done" : ""}`;
  title.textContent = task.title;

  details.append(title);

  const meta = document.createElement("div");
  meta.className = "task-meta";

  if (task.course) {
    const dot = document.createElement("span");

    const courseIndex =
      [...new Set(tasks.map((item) => item.course).filter(Boolean))]
        .indexOf(task.course) % 4;

    dot.className = `course-dot course-${courseIndex}`;

    meta.append(dot, document.createTextNode(task.course));
  }

  if (task.description) {
    const note = document.createElement("span");
    note.textContent = task.description;
    meta.append(note);
  }

  details.append(meta);

  const due = document.createElement("span");
  due.className = "task-due";

  if (task.due_date) {
    due.textContent = localDate(task.due_date);

    if (
      task.status !== "done" &&
      task.due_date < new Date().toISOString().slice(0, 10)
    ) {
      due.classList.add("is-overdue");
    }
  } else {
    due.textContent = "No due date";
  }

  const priority = document.createElement("span");
  priority.className = `priority-pill priority-${task.priority}`;
  priority.textContent =
    `${task.priority[0].toUpperCase()}${task.priority.slice(1)}`;

  const status = document.createElement("span");
  status.className = `status-pill status-${task.status}`;

  status.textContent =
    task.status === "in_progress"
      ? "In progress"
      : task.status === "done"
        ? "Completed"
        : "To do";

  const actions = document.createElement("div");
  actions.className = "task-actions";

  const edit = document.createElement("button");
  edit.type = "button";
  edit.className = "row-actions";
  edit.textContent = "···";
  edit.setAttribute("aria-label", `Edit ${task.title}`);
  edit.addEventListener("click", () => openDialog(task));

  const remove = document.createElement("button");
  remove.type = "button";
  remove.className = "delete-action";
  remove.textContent = "×";
  remove.setAttribute("aria-label", `Delete ${task.title}`);
  remove.addEventListener("click", () => deleteTask(task));

  actions.append(edit, remove);

  row.append(check, details, due, priority, status, actions);

  return row;
}

function openDialog(task = null) {
  taskForm.reset();
  formError.textContent = "";

  document.querySelector("#task-id").value = task?.id ?? "";

  document.querySelector("#dialog-title").textContent =
    task ? "Edit task" : "Add a task";

  if (task) {
    for (const field of [
      "title",
      "course",
      "due_date",
      "priority",
      "status",
      "description",
    ]) {
      const input = document.querySelector(
        `#task-${field.replace("_", "-")}`
      );

      input.value = task[field] ?? "";
    }
  }

  taskDialog.showModal();
  document.querySelector("#task-title").focus();
}

async function toggleTask(task) {
  const status = task.status === "done" ? "todo" : "done";

  try {
    await requestJson(`/api/tasks/${task.id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });

    await loadTasks();

    showToast(
      status === "done"
        ? "Task completed — nice work!"
        : "Task moved back to your to-do list."
    );

  } catch (error) {
    showToast(error.message);
  }
}

async function deleteTask(task) {
  if (!window.confirm(`Delete "${task.title}"? This cannot be undone.`)) {
    return;
  }

  try {
    await requestJson(`/api/tasks/${task.id}`, {
      method: "DELETE",
    });

    await loadTasks();
    showToast("Task deleted.");

  } catch (error) {
    showToast(error.message);
  }
}

// Open and close task dialog
document.querySelector("#add-task-button").addEventListener(
  "click",
  () => openDialog()
);

document.querySelector("#close-dialog").addEventListener(
  "click",
  () => taskDialog.close()
);

document.querySelector("#cancel-dialog").addEventListener(
  "click",
  () => taskDialog.close()
);

// Status filtering
document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(".nav-item.is-active")?.classList.remove("is-active");

    button.classList.add("is-active");

    currentFilter = button.dataset.filter;

    loadTasks();
  });
});

// Search debounce
document.querySelector("#search-input").addEventListener("input", (event) => {
  searchTerm = event.target.value.trim();

  // Cancel the previous timer whenever the user types
  clearTimeout(searchTimeout);

  // Wait until the user stops typing for 300 milliseconds
  searchTimeout = setTimeout(() => {
    loadTasks();
  }, SEARCH_DELAY);
});

// Priority filtering
document.querySelector("#priority-filter").addEventListener("change", (event) => {
  currentPriority = event.target.value;
  loadTasks();
});

// Due-date range filtering
const dueFromInput = document.querySelector("#due-from-filter");
const dueToInput = document.querySelector("#due-to-filter");
const dateFilterError = document.querySelector("#date-filter-error");

document.querySelector("#apply-date-filter").addEventListener("click", () => {
  const from = dueFromInput.value;
  const to = dueToInput.value;

  dateFilterError.textContent = "";

  if (!dueFromInput.validity.valid || !dueToInput.validity.valid) {
    dateFilterError.textContent = "Please enter valid dates.";
    return;
  }

  if (from && to && from > to) {
    dateFilterError.textContent =
      "Start date must not be after end date.";
    return;
  }

  dueFrom = from;
  dueTo = to;

  loadTasks();
});

document.querySelector("#clear-date-filter").addEventListener("click", () => {
  dueFromInput.value = "";
  dueToInput.value = "";

  dueFrom = "";
  dueTo = "";

  dateFilterError.textContent = "";

  loadTasks();
});

dueFromInput.addEventListener("input", () => {
  dateFilterError.textContent = "";
});

dueToInput.addEventListener("input", () => {
  dateFilterError.textContent = "";
});

// NEW FEATURE: Priority and due-date sorting
const oldSortButton = document.querySelector("#sort-button");

const sortSelect = document.createElement("select");

sortSelect.id = "sort-button";
sortSelect.className = oldSortButton.className;
sortSelect.setAttribute("aria-label", "Sort tasks");

const sortOptions = [
  {
    value: "due_asc",
    label: "Due date: Earliest first",
  },
  {
    value: "due_desc",
    label: "Due date: Latest first",
  },
  {
    value: "priority_desc",
    label: "Priority: High to low",
  },
  {
    value: "priority_asc",
    label: "Priority: Low to high",
  },
];

for (const option of sortOptions) {
  const element = document.createElement("option");

  element.value = option.value;
  element.textContent = option.label;

  sortSelect.append(element);
}

sortSelect.value = sortMode;

oldSortButton.replaceWith(sortSelect);

sortSelect.addEventListener("change", (event) => {
  sortMode = event.target.value;

  renderTasks(tasks);
});

// Create and edit tasks
taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const id = document.querySelector("#task-id").value;

  const payload = Object.fromEntries(new FormData(taskForm).entries());

  delete payload[""];

  try {
    await requestJson(id ? `/api/tasks/${id}` : "/api/tasks", {
      method: id ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });

    taskDialog.close();

    await loadTasks();

    showToast(
      id
        ? "Your task has been updated."
        : "Task added to your list."
    );

  } catch (error) {
    formError.textContent = error.message;
  }
});

// Export tasks to CSV
function exportTasksToCSV() {
  const exportTasks = window.studywellOverdue?.isActive()
    ? window.studywellOverdue.filterOverdue(tasks)
    : tasks;

  if (exportTasks.length === 0) {
    showToast("There are no tasks to export.");
    return;
  }

  const headers = [
    "Task Name",
    "Course",
    "Description",
    "Due Date",
    "Priority",
    "Status",
  ];

  const escapeCSV = (value) => {
    let text = String(value ?? "");

    // Prevent spreadsheet formula injection
    if (/^[\s]*[=+\-@]/.test(text)) {
      text = "'" + text;
    }

    return `"${text.replace(/"/g, '""')}"`;
  };

  const rows = exportTasks.map((task) => [
    task.title,
    task.course,
    task.description,
    task.due_date,
    task.priority,
    task.status === "in_progress"
      ? "In progress"
      : task.status === "done"
        ? "Completed"
        : "To do",
  ]);

  const csvContent = [headers, ...rows]
    .map((row) => row.map(escapeCSV).join(","))
    .join("\r\n");

  const blob = new Blob(
    ["\uFEFF" + csvContent],
    { type: "text/csv;charset=utf-8;" }
  );

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = `studywell-tasks-${new Date()
    .toISOString()
    .slice(0, 10)}.csv`;

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  setTimeout(() => URL.revokeObjectURL(url), 1000);

  showToast("Tasks exported successfully!");
}

// Export button
document
  .querySelector("#export-csv-button")
  .addEventListener("click", exportTasksToCSV);

// Today's date
document.querySelector("#today-label").textContent =
  new Date().toLocaleDateString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
  });

// Initial application load
loadTasks();