import { BarChart3, BriefcaseBusiness, CheckCircle2, FileText, Home, Linkedin, LogOut, Moon, Settings, Sparkles, Sun, Wand2 } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import { ErrorBoundary } from "../components/ErrorBoundary";
import { useKeyboardShortcuts } from "../hooks/useKeyboardShortcuts";
import { useAuthStore } from "../stores/authStore";
import { useThemeStore } from "../stores/themeStore";

const nav = [
  { to: "/app", label: "Dashboard", icon: Home },
  { to: "/app/wizard", label: "Preferences", icon: Wand2 },
  { to: "/app/resume", label: "Resume", icon: FileText },
  { to: "/app/jobs", label: "Jobs", icon: BriefcaseBusiness },
  { to: "/app/outreach", label: "Outreach", icon: Sparkles },
  { to: "/app/linkedin-dms", label: "LinkedIn DMs", icon: Linkedin },
  { to: "/app/approvals", label: "Approvals", icon: CheckCircle2 },
  { to: "/app/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/app/settings", label: "Settings", icon: Settings }
];

export function AppLayout() {
  useKeyboardShortcuts();
  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);
  const theme = useThemeStore((state) => state.theme);
  const toggleTheme = useThemeStore((state) => state.toggleTheme);

  return (
    <div className="app-bg min-h-screen text-slate-900 dark:text-slate-100">
      <div className="flex min-h-screen">
        <aside className="hidden w-72 border-r border-slate-200/70 bg-white/65 p-5 backdrop-blur-xl dark:border-white/10 dark:bg-slate-950/60 lg:block">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-ink text-white dark:bg-white dark:text-slate-950">
              <Sparkles size={20} />
            </div>
            <div>
              <p className="font-semibold">Career Copilot</p>
              <p className="text-xs text-slate-500">{user?.role ?? "workspace"}</p>
            </div>
          </div>
          <nav className="mt-8 space-y-1">
            {nav.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/app"}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-slate-950 text-white dark:bg-white dark:text-slate-950"
                      : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-white/10"
                  }`
                }
              >
                <item.icon size={18} />
                {item.label}
              </NavLink>
            ))}
          </nav>
        </aside>
        <main className="min-w-0 flex-1">
          <header className="sticky top-0 z-20 border-b border-slate-200/70 bg-white/70 px-4 py-3 backdrop-blur-xl dark:border-white/10 dark:bg-slate-950/70 sm:px-6">
            <div className="flex items-center gap-3">
              <input id="global-search" className="field max-w-xl" placeholder="Search jobs, companies, contacts" />
              <button className="btn-ghost ml-auto" onClick={toggleTheme} aria-label="Toggle theme">
                {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
              </button>
              <button className="btn-ghost" onClick={logout} aria-label="Log out">
                <LogOut size={18} />
              </button>
            </div>
          </header>
          <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
            <ErrorBoundary>
              <Outlet />
            </ErrorBoundary>
          </div>
        </main>
      </div>
    </div>
  );
}
