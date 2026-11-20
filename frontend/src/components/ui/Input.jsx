import { ChevronDown } from "lucide-react";

const BASE =
  "w-full rounded-lg border bg-[#11141c] px-3.5 text-sm text-slate-200 transition-[border-color,box-shadow] duration-150 placeholder:text-slate-500 disabled:cursor-not-allowed disabled:opacity-50";
const NORMAL = "border-white/10 hover:border-white/20 focus:border-brand-500 focus:ring-1 focus:ring-brand-500/30";
const INVALID = "border-rose-500/60 focus:border-rose-500 focus:ring-1 focus:ring-rose-500/30";

export function Field({ label, htmlFor, error, hint, required, children, className = "" }) {
  return (
    <div className={className}>
      {label && (
        <label htmlFor={htmlFor} className="field-label">
          {label}
          {required && <span className="ml-0.5 text-rose-400">*</span>}
        </label>
      )}
      {children}
      {error ? (
        <p id={`${htmlFor}-help-text`} className="mt-1.5 text-xs font-medium text-rose-400">
          {error}
        </p>
      ) : hint ? (
        <p id={`${htmlFor}-help-text`} className="mt-1.5 text-xs text-slate-500">
          {hint}
        </p>
      ) : null}
    </div>
  );
}

export function Input({ label, error, hint, icon: Icon, id, required, className = "", ...props }) {
  return (
    <Field label={label} htmlFor={id} error={error} hint={hint} required={required} className={className}>
      <div className="relative">
        {Icon && (
          <Icon
            size={15}
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
          />
        )}
        <input
          id={id}
          aria-invalid={error ? true : undefined}
          aria-describedby={error || hint ? `${id}-help-text` : undefined}
          className={`${BASE} ${error ? INVALID : NORMAL} h-9.5 ${Icon ? "pl-9" : ""} ${className}`}
          {...props}
        />
      </div>
    </Field>
  );
}

export function Select({
  label,
  error,
  hint,
  options = [],
  id,
  required,
  className = "",
  placeholder,
  children,
  ...props
}) {
  return (
    <Field label={label} htmlFor={id} error={error} hint={hint} required={required} className={className}>
      <div className="relative">
        <select
          id={id}
          aria-invalid={error ? true : undefined}
          aria-describedby={error || hint ? `${id}-help-text` : undefined}
          className={`${BASE} ${error ? INVALID : NORMAL} h-9.5 appearance-none pr-9`}
          {...props}
        >
          {placeholder && <option value="" className="bg-[#11141c] text-slate-400">{placeholder}</option>}
          {children ||
            options.map((option) => {
              const value = typeof option === "string" ? option : option.value;
              const label = typeof option === "string" ? option : option.label;
              return (
                <option key={value} value={value} className="bg-[#11141c] text-slate-200">
                  {label}
                </option>
              );
            })}
        </select>
        <ChevronDown
          size={14}
          className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-slate-500"
        />
      </div>
    </Field>
  );
}

export function Textarea({ label, error, hint, id, required, className = "", rows = 3, ...props }) {
  return (
    <Field label={label} htmlFor={id} error={error} hint={hint} required={required} className={className}>
      <textarea
        id={id}
        rows={rows}
        aria-invalid={error ? true : undefined}
        aria-describedby={error || hint ? `${id}-help-text` : undefined}
        className={`w-full rounded-lg border bg-[#11141c] px-3.5 py-2.5 text-sm text-slate-200 transition-[border-color,box-shadow] duration-150 placeholder:text-slate-500 resize-none ${error ? INVALID : NORMAL}`}
        {...props}
      />
    </Field>
  );
}

export function Checkbox({ label, description, id, className = "", ...props }) {
  return (
    <label
      htmlFor={id}
      className={`flex cursor-pointer items-start gap-3 rounded-lg border border-white/10 bg-[#11141c] p-3 transition hover:border-white/20 ${className}`}
    >
      <input
        id={id}
        type="checkbox"
        className="mt-0.5 h-4 w-4 rounded border-white/20 bg-[#1a1e28] text-brand-500 focus:ring-1 focus:ring-brand-500/30"
        {...props}
      />
      <span>
        <span className="block text-[13px] font-medium text-slate-300">{label}</span>
        {description && <span className="mt-0.5 block text-xs text-slate-500">{description}</span>}
      </span>
    </label>
  );
}
