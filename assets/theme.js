const root = document.documentElement;
const themeKey = "portfolio-theme";

try {
  if (localStorage.getItem(themeKey) === "light") {
    root.dataset.theme = "light";
  }
} catch {
  // The default theme still works when storage is disabled.
}

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".theme-toggle");
  toggle.setAttribute("aria-pressed", String(root.dataset.theme === "dark"));
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const dark = root.dataset.theme !== "dark";
    root.dataset.theme = dark ? "dark" : "light";
    toggle.setAttribute("aria-pressed", String(dark));
    try {
      localStorage.setItem(themeKey, root.dataset.theme);
    } catch {
      // The switch remains usable for the current page.
    }
  });
});
