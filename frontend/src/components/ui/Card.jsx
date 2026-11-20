export default function Card({ children, className = "", padded = true, ...props }) {
  return (
    <section
      className={`rounded-xl border border-white/10 bg-[#11141c] ${padded ? "p-5" : ""} ${className}`}
      {...props}
    >
      {children}
    </section>
  );
}

export function CardHeader({ title, description, action, className = "" }) {
  return (
    <div className={`flex flex-wrap items-start justify-between gap-3 ${className}`}>
      <div>
        <h2 className="font-display text-[15px] font-semibold tracking-tight text-white">{title}</h2>
        {description && <p className="mt-0.5 text-[13px] text-slate-400">{description}</p>}
      </div>
      {action}
    </div>
  );
}
