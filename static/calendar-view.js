// Calendar view: shows tasks on their due dates. Loaded after app.js and extends its functions.
(function () {
  "use strict";

  const STORAGE_KEY = "studywell-view";
  const calendar = document.querySelector("#calendar");
  const grid = document.querySelector("#calendar-grid");
  const viewButtons = document.querySelectorAll("[data-view]");
  const priorityOrder = { high: 0, medium: 1, low: 2 };

  const now = new Date();
  let shownYear = now.getFullYear();
  let shownMonth = now.getMonth(); // 0 is January
  let currentView = readSavedView();

  function readSavedView() {
    try {
      return localStorage.getItem(STORAGE_KEY) === "calendar" ? "calendar" : "list";
    } catch {
      return "list"; // Storage can be blocked, for example in private browsing.
    }
  }

  // Writes a date the way the API does: YYYY-MM-DD.
  function toIsoDate(date) {
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    return `${date.getFullYear()}-${month}-${day}`;
  }

  // All days in the grid: full weeks, Sunday to Saturday, that cover the month.
  function daysToShow(year, month) {
    const firstWeekday = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const cellCount = Math.ceil((firstWeekday + daysInMonth) / 7) * 7;
    return Array.from(
      { length: cellCount },
      (_, index) => new Date(year, month, 1 - firstWeekday + index)
    );
  }

  function groupByDueDate(taskItems) {
    const groups = new Map();
    for (const task of taskItems) {
      if (!task.due_date) continue;
      if (!groups.has(task.due_date)) groups.set(task.due_date, []);
      groups.get(task.due_date).push(task);
    }
    return groups;
  }

  function createTaskButton(task) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `calendar-task priority-${task.priority}${task.status === "done" ? " is-done" : ""}`;
    button.textContent = task.title;
    button.title = task.course ? `${task.title} (${task.course})` : task.title;
    button.setAttribute("aria-label", `Edit ${task.title}`);
    button.addEventListener("click", () => openDialog(task));
    return button;
  }

  function createDay(date, dayTasks) {
    const isoDate = toIsoDate(date);
    const fullDate = date.toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric" });

    const cell = document.createElement("div");
    cell.className = "calendar-day";
    cell.classList.toggle("is-other-month", date.getMonth() !== shownMonth);
    cell.classList.toggle("is-today", isoDate === toIsoDate(new Date()));
    cell.classList.toggle("is-empty", dayTasks.length === 0);
    cell.dataset.date = isoDate;

    const header = document.createElement("div");
    header.className = "calendar-day-header";
    const number = document.createElement("time");
    number.dateTime = isoDate;
    number.textContent = date.getDate();
    number.dataset.weekday = date.toLocaleDateString(undefined, { weekday: "long" });

    const add = document.createElement("button");
    add.type = "button";
    add.className = "calendar-add";
    add.textContent = "+";
    add.setAttribute("aria-label", `Add a task on ${fullDate}`);
    add.addEventListener("click", () => {
      openDialog();
      document.querySelector("#task-due-date").value = isoDate;
    });

    header.append(number, add);
    cell.append(header);
    dayTasks
      .sort((a, b) => (a.status === "done") - (b.status === "done") || priorityOrder[a.priority] - priorityOrder[b.priority])
      .forEach((task) => cell.append(createTaskButton(task)));
    return cell;
  }

  function renderCalendar() {
  const days = daysToShow(shownYear, shownMonth);

  const calendarTasks = window.studywellOverdue?.isActive()
    ? window.studywellOverdue.filterOverdue(tasks)
    : tasks;

  const groups = groupByDueDate(calendarTasks);

  document.querySelector("#calendar-title").textContent =
    new Date(shownYear, shownMonth, 1)
      .toLocaleDateString(undefined, {
        month: "long",
        year: "numeric",
      });

  const weekdays = days.slice(0, 7).map((date) => {
    const label = document.createElement("div");

    label.className = "calendar-weekday";

    label.textContent = date.toLocaleDateString(
      undefined,
      { weekday: "short" }
    );

    return label;
  });

  grid.replaceChildren(
    ...weekdays,
    ...days.map((date) =>
      createDay(date, groups.get(toIsoDate(date)) || [])
    )
  );

  const inMonth = days.some(
    (date) =>
      date.getMonth() === shownMonth &&
      groups.has(toIsoDate(date))
  );

  const undated = calendarTasks.filter(
    (task) => !task.due_date
  ).length;

  document.querySelector("#calendar-note").textContent = [
    !inMonth && "No tasks are due this month.",
    undated > 0 &&
      `${undated} without a due date: see the list view.`,
  ].filter(Boolean).join(" ");
}

  function showView(view) {
    calendar.hidden = view !== "calendar";
    document.querySelector(".task-section").classList.toggle("is-calendar", view === "calendar");
    viewButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.view === currentView));
    });
  }

  function changeMonth(step) {
    const next = new Date(shownYear, shownMonth + step, 1);
    shownYear = next.getFullYear();
    shownMonth = next.getMonth();
    renderCalendar();
  }

  // Redraw the calendar whenever app.js redraws the list.
  const originalRenderTasks = renderTasks;
  renderTasks = function (taskItems) {
    originalRenderTasks(taskItems);
    renderCalendar();
    showView(currentView);
  };

  // Messages such as "We couldn't load your tasks" appear in the list, so show it.
  const originalRenderMessage = renderMessage;
  renderMessage = function (...details) {
    originalRenderMessage(...details);
    showView("list");
  };

  viewButtons.forEach((button) => {
    button.addEventListener("click", () => {
      currentView = button.dataset.view;
      showView(currentView);
      try {
        localStorage.setItem(STORAGE_KEY, currentView);
      } catch {
        // The view still changes; it just is not remembered.
      }
    });
  });

  document.querySelector("#calendar-previous").addEventListener("click", () => changeMonth(-1));
  document.querySelector("#calendar-next").addEventListener("click", () => changeMonth(1));
  document.querySelector("#calendar-today").addEventListener("click", () => {
    const today = new Date();
    shownYear = today.getFullYear();
    shownMonth = today.getMonth();
    renderCalendar();
  });

  renderCalendar();
  showView(currentView);
})();
