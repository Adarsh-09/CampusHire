import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate, Link } from "react-router-dom";
import { CalendarDays, ChevronDown, LogOut, Menu, UserRound } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import Avatar from "../ui/Avatar";

const TITLES = {
  "/dashboard": "Dashboard",
  "/students": "Student Management",
  "/companies": "Company Management",
  "/company-profile": "Company Profile",
  "/jobs": "Job Opportunities",
  "/eligibility": "Eligibility Engine",
  "/applications": "Applications",
  "/placements": "Placement Results",
  "/reports": "Reports & Analytics",
  "/resume": "Resume",
  "/profile": "My Profile",
};

const ROLE_BADGE = {
  admin: { label: "Admin", className: "bg-brand-500/10 text-brand-300 border border-brand-500/20" },
  student: { label: "Student", className: "bg-emerald-500/10 text-emerald-300 border border-emerald-500/20" },
  company: { label: "Recruiter", className: "bg-white/5 text-slate-300 border border-white/10" },
};

export default function Topbar({ onMenu }) {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const menuRef = useRef(null);
  const title = TITLES[location.pathname] || "CampusHire";
  const role = ROLE_BADGE[user?.role] || ROLE_BADGE.student;

  useEffect(() => {
    const handleClick = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) setOpen(false);
    };
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  const handleLogout = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  const today = new Date().toLocaleDateString("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
  });

  return (
    <header className="sticky top-0 z-20 border-b border-white/5 bg-[#0b0d14]/90 backdrop-blur-sm">
      <div className="flex h-16 items-center gap-3 px-4 sm:px-6 lg:px-8">
        <button
          onClick={onMenu}
          className="rounded-lg p-2 text-slate-400 transition hover:bg-white/5 hover:text-white lg:hidden"
          aria-label="Open navigation"
        >
          <Menu size={20} />
        </button>

        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 text-[11px] font-medium text-slate-500">
            <span>Placement cell</span>
            <span className="text-slate-600">/</span>
            <span className="truncate text-slate-400">{title}</span>
          </div>
          <h1 className="truncate font-display text-[16px] font-semibold tracking-tight text-white">
            {title}
          </h1>
        </div>

        <div className="hidden items-center gap-2 rounded-lg border border-white/5 bg-[#11141c] px-3 py-1.5 font-mono text-[11.5px] font-medium text-slate-300 md:flex">
          <CalendarDays size={13} className="text-slate-500" />
          {today}
        </div>

        <span
          className={`hidden rounded-md px-2 py-0.5 text-[11px] font-medium sm:inline-flex ${role.className}`}
        >
          {role.label}
        </span>

        <div className="relative" ref={menuRef}>
          <button
            id="user-menu-button"
            onClick={() => setOpen((value) => !value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") setOpen(false);
            }}
            className="flex items-center gap-2 rounded-lg border border-transparent p-1 pr-1.5 transition hover:border-white/10 hover:bg-white/5"
            aria-expanded={open}
            aria-haspopup="menu"
            aria-controls="user-menu"
          >
            <Avatar name={user?.full_name} size="sm" />
            <span className="hidden max-w-[130px] truncate text-[13px] font-medium text-slate-300 sm:block">
              {user?.full_name}
            </span>
            <ChevronDown size={14} className="text-slate-500" />
          </button>

          {open && (
            <div
              id="user-menu"
              role="menu"
              aria-labelledby="user-menu-button"
              className="absolute right-0 mt-2 w-60 animate-scale-in overflow-hidden rounded-xl border border-white/10 bg-[#11141c] shadow-lift"
              onKeyDown={(e) => {
                if (e.key === "Escape") setOpen(false);
              }}
            >
              <div className="border-b border-white/5 px-4 py-3">
                <p className="truncate text-[13px] font-medium text-white">{user?.full_name}</p>
                <p className="truncate font-mono text-[11px] text-slate-500">{user?.email}</p>
              </div>
              <div className="p-1.5">
                <Link
                  to={user?.role === "company" ? "/company-profile" : "/profile"}
                  onClick={() => setOpen(false)}
                  className="flex items-center gap-2.5 rounded-lg px-3 py-2 text-[13px] font-medium text-slate-300 transition hover:bg-white/5 hover:text-white"
                >
                  <UserRound size={15} className="text-slate-400" />
                  {user?.role === "company" ? "Company profile" : "My profile"}
                </Link>
                <button
                  onClick={handleLogout}
                  className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-[13px] font-medium text-rose-300 transition hover:bg-rose-500/10"
                >
                  <LogOut size={15} />
                  Sign out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
