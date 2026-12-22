// Loaded in <head> without "defer" so the saved theme applies before the page is drawn.
(() => {
  const STORAGE_KEY = "studywell-theme";
  const root = document.documentElement;

  function savedTheme() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch {
      return null; // Storage can be blocked, for example in private browsing.
    }
  }

  function applyTheme(theme) {
    root.dataset.theme = theme;
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "dark" ? "#151c19" : "#f5f6f2");
    const button = document.querySelector("#theme-toggle");
    if (!button) return;
    const isDark = theme === "dark";
    button.textContent = isDark ? "☀ Light" : "☾ Dark";
    button.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
  }

  const systemPrefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(savedTheme() || (systemPrefersDark ? "dark" : "light"));

  document.addEventListener("DOMContentLoaded", () => {
    applyTheme(root.dataset.theme);
    document.querySelector("#theme-toggle").addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch {
        // The theme still changes; it just is not remembered.
      }
    });
  });
})();
