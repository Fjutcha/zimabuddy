// Applied before the page paints, so there is no flash of the wrong theme.
try {
  const t = localStorage.getItem("bb-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.dataset.theme = t;
} catch (e) { /* storage blocked */ }
