export function applyTheme(theme) {
  const isDark = theme === "dark";
  
  if (isDark) {
    document.documentElement.classList.add("dark-theme");
    document.body.classList.add("dark-theme");
  } else {
    document.documentElement.classList.remove("dark-theme");
    document.body.classList.remove("dark-theme");
  }
}

export function initTheme() {
  let theme = localStorage.getItem("appTheme");

  if (!theme || theme === "auto") {
    theme = "light";
    localStorage.setItem("appTheme", "light");
  }
  
  applyTheme(theme);
}
