import { Loader2 } from "lucide-react";

const VARIANTS = {
  primary:
    "bg-brand-500 text-[#07080d] hover:bg-brand-400 active:bg-brand-600 disabled:bg-brand-500/40 disabled:text-[#07080d]/60 shadow-sm",
  secondary:
    "border border-white/10 bg-[#1a1e28] text-slate-200 hover:bg-[#222735] hover:text-white hover:border-white/20 disabled:opacity-50",
  ghost:
    "text-slate-400 hover:bg-white/5 hover:text-slate-200 disabled:text-slate-600",
  danger:
    "bg-rose-600 text-white hover:bg-rose-500 active:bg-rose-700 disabled:bg-rose-900/50 shadow-sm",
  success:
    "bg-emerald-600 text-white hover:bg-emerald-500 active:bg-emerald-700 disabled:bg-emerald-900/50 shadow-sm",
  dark:
    "border border-white/10 bg-[#11141c] text-slate-300 hover:bg-[#1a1e28] hover:text-white",
  outline:
    "border border-white/15 bg-transparent text-slate-300 hover:bg-white/5 hover:text-white",
};

const SIZES = {
  sm: "h-8 px-3 text-[12.5px] gap-1.5 rounded-lg",
  md: "h-9 px-4 text-[13.5px] gap-2 rounded-lg",
  lg: "h-11 px-5 text-[14.5px] gap-2.5 rounded-lg",
};

export default function Button({
  children,
  variant = "primary",
  size = "md",
  loading = false,
  icon: Icon,
  iconRight: IconRight,
  className = "",
  disabled,
  ...props
}) {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center font-medium transition-[color,background-color,border-color,transform] duration-150 ease-[cubic-bezier(0.22,1,0.36,1)] active:scale-[0.98] focus-visible:ring-1 focus-visible:ring-brand-500/50 disabled:cursor-not-allowed disabled:active:scale-100 ${VARIANTS[variant] || VARIANTS.primary} ${SIZES[size] || SIZES.md} ${className}`}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? <Loader2 size={14} className="animate-spin" /> : Icon ? <Icon size={14} /> : null}
      {children}
      {IconRight && !loading ? <IconRight size={14} /> : null}
    </button>
  );
}
