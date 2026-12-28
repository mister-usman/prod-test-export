import { useTheme } from "./theme";

export default function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const next = theme === "dark" ? "Light" : "Dark";
  const icon = theme === "dark" ? "☀" : "☾";
  return (
    <button
      type="button"
      className="btn ghost theme-toggle"
      onClick={toggleTheme}
      aria-label={`Switch to ${next.toLowerCase()} mode`}
      title={`Switch to ${next.toLowerCase()} mode`}
    >
      <span className="theme-toggle-icon" aria-hidden>
        {icon}
      </span>
      {next}
    </button>
  );
}
