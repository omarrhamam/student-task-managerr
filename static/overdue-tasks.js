
(function () {
  "use strict";

  function localToday(now = new Date()) {
    const year = String(now.getFullYear()).padStart(4, "0");

    const month = String(
      now.getMonth() + 1
    ).padStart(2, "0");

    const day = String(
      now.getDate()
    ).padStart(2, "0");

    return `${year}-${month}-${day}`;
  }

  function isOverdue(task, today = localToday()) {
    return Boolean(
      task.due_date &&
      task.due_date < today &&
      task.status !== "done"
    );
  }

  function filterOverdue(taskItems, today = localToday()) {
    return taskItems.filter(
      (task) => isOverdue(task, today)
    );
  }

  // Export functions for automated tests.
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      localToday,
      isOverdue,
      filterOverdue,
    };
    return;
  }

  let overdueActive = false;

  const navigation = document.querySelector(".navigation");

  const overdueButton = document.createElement("button");

  overdueButton.type = "button";
  overdueButton.id = "overdue-filter";
  overdueButton.className = "nav-item";

  const icon = document.createElement("span");

  icon.className = "nav-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = "!";

  overdueButton.append(
    icon,
    document.createTextNode("Overdue tasks")
  );

  navigation.append(overdueButton);

  // Keep the original task renderer.
  const originalRenderTasks = renderTasks;

  // Extend rendering without replacing the existing app.js file.
  renderTasks = function (taskItems) {
    if (!overdueActive) {
      originalRenderTasks(taskItems);
      return;
    }

    const overdueTasks = filterOverdue(taskItems);

    originalRenderTasks(overdueTasks);

    document.querySelector(
      "#list-title"
    ).firstChild.textContent = "Overdue tasks ";

    document.querySelector(
      "#visible-count"
    ).textContent = overdueTasks.length;

    if (overdueTasks.length === 0) {
      renderMessage(
        "No overdue tasks",
        "No unfinished tasks with past deadlines match your current filters.",
        "✓"
      );
    }
  };

  // Use the local calendar date consistently for overdue labels.
  const originalCreateTaskRow = createTaskRow;

  createTaskRow = function (task) {
    const row = originalCreateTaskRow(task);

    row.querySelector(".task-due").classList.toggle(
      "is-overdue",
      isOverdue(task)
    );

    return row;
  };

  // Return to the normal view when another sidebar button is selected.
  navigation.addEventListener(
    "click",
    (event) => {
      const selectedButton =
        event.target.closest(".nav-item");

      if (
        selectedButton &&
        selectedButton !== overdueButton
      ) {
        overdueActive = false;
      }
    },
    true
  );

  overdueButton.addEventListener("click", () => {
    document.querySelector(
      ".nav-item.is-active"
    )?.classList.remove("is-active");

    overdueButton.classList.add("is-active");

    // Fetch all statuses, then filter overdue tasks locally.
    currentFilter = "all";
    overdueActive = true;

    loadTasks();
  });

  // Allow CSV export to respect the overdue view.
  window.studywellOverdue = {
    isActive: () => overdueActive,
    filterOverdue,
  };
})();
