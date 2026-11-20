export default function PageHeader({ eyebrow, title, description, actions, className = "" }) {
  return (
    <div className={`flex flex-wrap items-end justify-between gap-4 ${className}`}>
      <div>
        {eyebrow && (
          <p className="mb-1.5 text-[12px] font-semibold text-brand-500">{eyebrow}</p>
        )}
        <h1 className="font-display text-[22px] font-semibold tracking-tight text-slate-900 sm:text-[26px]">
          {title}
        </h1>
        {description && <p className="mt-1 max-w-2xl text-sm text-slate-500">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
    </div>
  );
}
