import { NavLink, useNavigate } from "react-router-dom";
import { LayoutDashboard, Dumbbell, Utensils, MessageSquare, User, LogOut } from "lucide-react";
import { clearStoredToken, decodeToken } from "../services/api";
import Header from "./Header";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/workouts", label: "Workout", icon: Dumbbell },
  { to: "/nutrition", label: "Nutrition", icon: Utensils },
  { to: "/chat", label: "AI Chat", icon: MessageSquare },
];

export default function Shell({ children, theme, onToggleTheme }) {
  const navigate = useNavigate();
  const displayName = decodeToken()?.name || "Profile";

  const handleLogout = () => {
    clearStoredToken();
    navigate("/", { replace: true });
  };

  return (
    <div className="relative z-20 min-h-screen px-4 pb-28 pt-5 sm:px-6 lg:px-8 lg:pb-10 lg:pt-8">
      <div className="mx-auto flex max-w-7xl gap-6">
        {/* Desktop Left Sidebar */}
        <aside className="hidden lg:flex lg:w-60 lg:shrink-0 lg:flex-col lg:justify-between">
          <div className="glass-card sticky top-8 flex flex-col gap-2 rounded-[28px] p-4">
            <div className="mb-3 px-3 pt-1">
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-400">
                KineAstraFit
              </p>
              <p className="text-xs text-muted">Athletic OS</p>
            </div>
            <nav className="flex flex-col gap-1.5">
              {navItems.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    className={({ isActive }) =>
                      [
                        "flex items-center gap-3 rounded-2xl px-3.5 py-3 text-sm font-medium transition-all",
                        isActive
                          ? "bg-emerald-500 text-slate-950 shadow-lg shadow-emerald-500/20"
                          : "text-slate-600 hover:bg-white/10 dark:text-slate-300",
                      ].join(" ")
                    }
                  >
                    <Icon className="h-4 w-4" />
                    {item.label}
                  </NavLink>
                );
              })}
            </nav>
            <div className="mt-4 border-t border-white/10 pt-3 flex flex-col gap-1">
              <button
                type="button"
                onClick={() => navigate("/profile")}
                className="flex items-center gap-3 rounded-2xl px-3.5 py-2.5 text-sm text-muted hover:bg-white/10"
              >
                <User className="h-4 w-4" />
                {displayName}
              </button>
              <button
                type="button"
                onClick={handleLogout}
                className="flex items-center gap-3 rounded-2xl px-3.5 py-2.5 text-sm text-rose-400 hover:bg-rose-500/10"
              >
                <LogOut className="h-4 w-4" />
                Logout
              </button>
            </div>
          </div>
        </aside>

        {/* Main Content */}
        <div className="app-shell flex min-w-0 flex-1 flex-col gap-6">
          <Header
            displayName={displayName}
            theme={theme}
            onToggleTheme={onToggleTheme}
            onProfile={() => navigate("/profile")}
            onLogout={handleLogout}
          />
          <main className="min-w-0">{children}</main>
        </div>
      </div>

      {/* Mobile Bottom Nav */}
      <div className="fixed inset-x-0 bottom-4 z-40 lg:hidden">
        <div className="mx-auto flex w-[calc(100%-1rem)] max-w-xl items-center justify-between rounded-[24px] border border-slate-200/80 bg-white/95 px-2 py-2 shadow-xl backdrop-blur dark:border-slate-800/90 dark:bg-slate-950/95">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  [
                    "flex flex-1 flex-col items-center gap-1 rounded-2xl px-2 py-2.5 text-[11px] font-medium transition",
                    isActive
                      ? "bg-emerald-500 text-slate-950"
                      : "text-slate-600 dark:text-slate-300",
                  ].join(" ")
                }
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </NavLink>
            );
          })}
        </div>
      </div>
    </div>
  );
}
