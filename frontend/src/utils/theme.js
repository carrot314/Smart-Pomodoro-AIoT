export function applyTheme(theme) {
  if (theme === "dark" || (theme === "auto" && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
    document.documentElement.classList.add("dark-theme");
  } else {
    document.documentElement.classList.remove("dark-theme");
  }
}

export function initTheme() {
  const theme = localStorage.getItem("appTheme") || "light";
  applyTheme(theme);

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (localStorage.getItem("appTheme") === "auto") {
      applyTheme("auto");
    }
  });
}
