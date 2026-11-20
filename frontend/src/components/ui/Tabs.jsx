export default function Tabs({ tabs, value, onChange, className = "" }) {
  return (
    <div
      role="tablist"
      aria-label="Filter tabs"
      className={`inline-flex flex-wrap items-center gap-1 rounded-xl border border-slate-200/30 bg-slate-200/10 p-1 shadow-sm ${className}`}
    >
      {tabs.map((tab) => {
        const key = typeof tab === "string" ? tab : tab.value;
        const label = typeof tab === "string" ? tab : tab.label;
        const count = typeof tab === "object" ? tab.count : undefined;
        const active = value === key;
        return (
          <button
            key={key}
            role="tab"
            aria-selected={active}
            id={`tab-${key}`}
            onClick={() => onChange(key)}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-[12.5px] font-semibold transition ${
              active
                ? "bg-brand-500/15 text-brand-300 ring-1 ring-inset ring-brand-500/30"
                : "text-slate-600 hover:bg-slate-300/15 hover:text-white"
            }`}
          >
            {label}
            {count !== undefined && (
              <span
                className={`rounded-full px-1.5 py-0.5 text-[10px] ${
                  active ? "bg-brand-500/30 text-brand-300" : "bg-slate-300/10 text-slate-600"
                }`}
              >
                {count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}