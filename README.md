# Student Task Manager

A working full-stack app: Python/Flask backend, browser frontend, and a local SQLite database.

## Run the app

Install Python 3.10 or later. Double-click `run.bat`. It sets up Flask the first time and opens the app in your browser. Keep the terminal window open while you use the app; press `Ctrl+C` there to stop it.

## Phase 1 GitHub work

These are team activities on GitHub, not extra files in this folder:

1. Invite every teammate to the repository.
2. Create an **Issue** for each real piece of work. An Issue is like a task card: it says what needs doing, how to know it is finished, and who will do it.
3. Create a GitHub **Project** with a Board view. Add the Issues and move them through `Backlog`, `Ready`, `In progress`, `In review`, and `Done`. The board is the team's shared progress tracker.
4. For an assigned Issue, its owner creates a **branch**—a separate workspace for changes—rather than changing `main` directly:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c feature/3-course-filter
   ```

5. The owner makes a meaningful change, then records it in a **commit** (a named save point):

   ```powershell
   git add .
   git commit -m "feat: add course filter (#3)"
   git push -u origin feature/3-course-filter
   ```

6. Open a **pull request** on GitHub. It asks the team to review the branch and merge its change into `main`. Link the Issue with `Closes #3`; get a teammate's review before merging.
7. Each team member must make and explain their own genuine contribution. Keep commit messages specific and accurate.

Replace `3` and `course-filter` with your actual Issue number and feature. The app already has basic task creation, editing, completion, deletion, search, and status filtering, so choose additional changes your team actually wants.
