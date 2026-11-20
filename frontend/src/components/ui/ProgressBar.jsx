export default function ProgressBar({
  value = 0,
  tone = "bg-brand-500",
  track = "bg-white/10",
  height = "h-1.5",
  label,
  className = "",
}) {
  const clamped = Math.max(0, Math.min(100, Number(value) || 0));
  return (
    <div className={className}>
      {label && (
        <div className="mb-1.5 flex items-center justify-between text-[12px]">
          <span className="font-medium text-slate-400">{label}</span>
          <span className="font-mono text-[12px] font-medium text-slate-300">{Math.round(clamped)}%</span>
        </div>
      )}
      <div className={`w-full overflow-hidden rounded ${track} ${height}`}>
        <div
          className={`h-full rounded transition-[width] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] ${tone}`}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}
