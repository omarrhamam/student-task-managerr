(function () {
  "use strict";

  const button = document.createElement("button");

  button.type = "button";
  button.id = "delete-completed-tasks";
  button.className = "date-clear-button";
  button.textContent = "Delete completed";
  button.title = "Delete all completed tasks";

  const filterBar = document.querySelector(".date-filter-bar");

  filterBar.insertBefore(
    button,
    document.querySelector("#date-filter-error")
  );

  button.addEventListener("click", async () => {
    const confirmed = window.confirm(
      "Delete ALL completed tasks, including tasks hidden by filters? " +
      "This cannot be undone."
    );

    if (!confirmed) return;

    button.disabled = true;
    button.textContent = "Deleting…";

    try {
      const result = await requestJson(
        "/api/tasks/completed",
        { method: "DELETE" }
      );

      await loadTasks();

      if (result.deleted_count === 0) {
        showToast("No completed tasks to delete.");
      } else {
        showToast(
          `${result.deleted_count} completed task(s) deleted.`
        );
      }

    } catch (error) {
      showToast(error.message);

    } finally {
      button.disabled = false;
      button.textContent = "Delete completed";
    }
  });
})();