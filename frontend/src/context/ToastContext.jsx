import { createContext, useCallback, useContext, useMemo, useRef, useState } from "react";
import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";

const ToastContext = createContext(null);

const TONES = {
  success: {
    icon: CheckCircle2,
    bar: "bg-emerald-500",
    iconClass: "text-emerald-300 bg-emerald-500/15",
  },
  error: {
    icon: AlertCircle,
    bar: "bg-rose-500",
    iconClass: "text-rose-300 bg-rose-500/15",
  },
  info: {
    icon: Info,
    bar: "bg-brand-500",
    iconClass: "text-brand-600 bg-brand-50",
  },
};

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const counter = useRef(0);

  const dismiss = useCallback((id) => {
    setToasts((current) => current.filter((toast) => toast.id !== id));
  }, []);

  const toast = useCallback(
    ({ type = "success", title, message }) => {
      const id = ++counter.current;
      setToasts((current) => [...current, { id, type, title, message }]);
      setTimeout(() => dismiss(id), 4500);
      return id;
    },
    [dismiss]
  );

  const value = useMemo(() => ({ toast, dismiss }), [toast, dismiss]);

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="pointer-events-none fixed right-4 top-4 z-[100] flex w-full max-w-sm flex-col gap-2.5">
        {toasts.map(({ id, type, title, message }) => {
          const tone = TONES[type] || TONES.info;
          const Icon = tone.icon;
          return (
            <div
              key={id}
              className="pointer-events-auto flex animate-slide-up items-start gap-3 overflow-hidden rounded-xl border border-slate-200 bg-slate-100 p-3.5 shadow-lift"
            >
              <span className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${tone.iconClass}`}>
                <Icon size={16} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold text-slate-900">{title}</p>
                {message && <p className="mt-0.5 text-[13px] leading-snug text-slate-500">{message}</p>}
              </div>
              <button
                onClick={() => dismiss(id)}
                className="rounded-md p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
                aria-label="Dismiss notification"
              >
                <X size={14} />
              </button>
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) throw new Error("useToast must be used within ToastProvider");
  return context;
}
