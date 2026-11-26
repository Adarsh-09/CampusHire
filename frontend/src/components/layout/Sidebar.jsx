import { NavLink } from "react-router-dom";
import {
  BarChart3,
  BriefcaseBusiness,
  Building2,
  ClipboardList,
  GraduationCap,
  LayoutDashboard,
  ShieldCheck,
  Trophy,
  UserRound,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import Avatar from "../ui/Avatar";

const NAV = {
  admin: [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/students", label: "Students", icon: Users },
    { to: "/companies", label: "Companies", icon: Building2 },
    { to: "/jobs", label: "Job Opportunities", icon: BriefcaseBusiness },
    { to: "/eligibility", label: "Eligibility Engine", icon: ShieldCheck },
    { to: "/applications", label: "Applications", icon: ClipboardList },
    { to: "/placements", label: "Placement Results", icon: Trophy },
    { to: "/reports", label: "Reports & Analytics", icon: BarChart3 },
  ],
  student: [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/jobs", label: "Job Opportunities", icon: BriefcaseBusiness },
    { to: "/eligibility", label: "Eligibility Check", icon: ShieldCheck },
    { to: "/applications", label: "My Applications", icon: ClipboardList },
    { to: "/placements", label: "Placement Results", icon: Trophy },
    { to: "/profile", label: "My Profile", icon: UserRound },
  ],
  company: [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/jobs", label: "Job Opportunities", icon: BriefcaseBusiness },
    { to: "/applications", label: "Applicants", icon: ClipboardList },
    { to: "/eligibility", label: "Eligibility Review", icon: ShieldCheck },
    { to: "/placements", label: "Placement Results", icon: Trophy },
    { to: "/company-profile", label: "Company Profile", icon: Building2 },
  ],
};

const ROLE_LABEL = {
  admin: "Placement Officer",
  student: "Student",
  company: "Recruiter",
};

export default function Sidebar({ open, onClose }) {
  const { user } = useAuth();
  const items = NAV[user?.role] || NAV.student;

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-[264px] flex-col border-r border-white/5 bg-[#07080d] text-slate-300 transition-transform duration-300 lg:z-20 lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between px-5">
          <NavLink to="/dashboard" className="flex items-center gap-2.5" onClick={onClose}>
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-500">
              <GraduationCap size={18} strokeWidth={2.2} className="text-[#07080d]" />
            </span>
            <span>
              <span className="block font-display text-[15px] font-semibold leading-tight tracking-tight text-white">
                CampusHire
              </span>
              <span className="block text-[11px] text-slate-500">
                Placement workspace
              </span>
            </span>
          </NavLink>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-white/5 hover:text-white lg:hidden"
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <div className="mx-4 mt-2 rounded-lg border border-white/5 bg-[#11141c] px-3.5 py-2.5">
          <div className="flex items-center justify-between">
            <span className="text-[11px] text-slate-400">
              Placement season
            </span>
            <span className="flex items-center gap-1 rounded-md border border-emerald-500/20 bg-emerald-500/10 px-1.5 py-0.5 text-[10.5px] font-medium text-emerald-300">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              Live
            </span>
          </div>
          <p className="mt-1 font-mono text-xs font-medium text-white">2026 – 27</p>
        </div>

        <nav className="mt-6 flex-1 space-y-1 overflow-y-auto px-3 pb-4">
          <p className="px-3 pb-2 text-[11px] font-medium text-slate-500">
            Workspace
          </p>
          {items.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                `group flex h-9 items-center gap-3 rounded-lg px-3 text-[13px] font-medium transition-colors ${
                  isActive
                    ? "border border-white/10 bg-[#1a1e28] text-white shadow-[inset_0_1px_0_rgba(255,255,255,0.08)]"
                    : "text-slate-400 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <Icon
                    size={16}
                    className={`shrink-0 transition-colors ${
                      isActive ? "text-brand-400" : "text-slate-400 group-hover:text-white"
                    }`}
                  />
                  <span className="truncate">{label}</span>
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-white/5 p-3.5">
          {user?.role !== "company" && (
            <NavLink
              to="/profile"
              onClick={onClose}
              className={({ isActive }) =>
                `group mb-2 flex h-9 items-center gap-2.5 rounded-lg px-3 text-[13px] font-medium transition-colors ${
                  isActive
                    ? "border border-white/10 bg-[#1a1e28] text-white shadow-[inset_0_1px_0_rgba(255,255,255,0.08)]"
                    : "text-slate-400 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <UserRound
                    size={16}
                    className={`shrink-0 transition-colors ${
                      isActive ? "text-brand-400" : "text-slate-400 group-hover:text-white"
                    }`}
                  />
                  <span>My Profile</span>
                </>
              )}
            </NavLink>
          )}
          <div className="flex items-center gap-3 rounded-lg border border-white/5 bg-[#11141c] p-2.5">
            <Avatar name={user?.full_name} size="sm" />
            <div className="min-w-0">
              <p className="truncate text-[12.5px] font-medium text-white">{user?.full_name}</p>
              <p className="truncate text-[11px] text-slate-500">{ROLE_LABEL[user?.role]}</p>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
