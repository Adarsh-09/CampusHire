export default function StatCard({
  label,
  value,
  helper,
  icon: Icon,
  footer,
  className = "",
}) {
  return (
    <div
      className={`rounded-xl border border-white/10 bg-[#11141c] p-5 ${className}`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-[12px] font-medium text-slate-400">{label}</p>
          <p className="mt-2 font-mono text-[26px] font-semibold leading-none tracking-tight text-white">
            {value}
          </p>
        </div>
        {Icon && (
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-white/5 bg-white/5 text-slate-400">
            <Icon size={16} aria-hidden="true" />
          </span>
        )}
      </div>
      {helper && <p className="mt-3 text-[12px] text-slate-500">{helper}</p>}
      {footer}
    </div>
  );
}
