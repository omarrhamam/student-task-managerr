(function () {
  "use strict";

  const originalCreateTaskRow = createTaskRow;

  async function duplicateTask(task, button) {
    button.disabled = true;

    try {
      await requestJson(
        `/api/tasks/${task.id}/duplicate`,
        { method: "POST" }
      );

      await loadTasks();

      showToast("Task duplicated — copy added to your to-do list.");

    } catch (error) {
      showToast(error.message);

    } finally {
      button.disabled = false;
    }
  }

  createTaskRow = function (task) {
    const row = originalCreateTaskRow(task);

    const actions = row.querySelector(".task-actions");

    const button = document.createElement("button");

    button.type = "button";
    button.className = "row-actions duplicate-action";
    button.textContent = "⧉";
    button.title = "Duplicate task";
    button.setAttribute("aria-label", `Duplicate ${task.title}`);

    button.addEventListener("click", () => {
      duplicateTask(task, button);
    });

    actions.insertBefore(
      button,
      actions.querySelector(".delete-action")
    );

    return row;
  };
})();