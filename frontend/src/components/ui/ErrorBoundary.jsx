import { Component } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

/** Catches unexpected render/lifecycle errors so the app never renders a blank screen. */
export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error("CampusHire UI error:", error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <div className="flex min-h-screen items-center justify-center bg-[#0b0d14] px-5 text-slate-300">
          <div className="w-full max-w-md rounded-2xl border border-white/10 bg-[#11141c] p-8 text-center shadow-lift">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl border border-rose-500/30 bg-rose-500/10 text-rose-400">
              <AlertTriangle size={22} />
            </div>
            <h1 className="mt-4 font-display text-lg font-semibold text-white">
              Something went wrong
            </h1>
            <p className="mt-1.5 text-[13px] leading-relaxed text-slate-400">
              {this.state.error?.message || "An unexpected error occurred while rendering this view."}
            </p>
            <div className="mt-5 flex items-center justify-center gap-2.5">
              <button
                type="button"
                onClick={() => this.setState({ error: null })}
                className="inline-flex h-9 items-center gap-1.5 rounded-lg border border-white/10 bg-[#1a1e28] px-4 text-[13px] font-medium text-slate-300 transition hover:bg-[#222735] hover:text-white"
              >
                <RefreshCw size={14} /> Try again
              </button>
              <button
                type="button"
                onClick={() => window.location.assign("/dashboard")}
                className="inline-flex h-9 items-center gap-1.5 rounded-lg bg-brand-500 px-4 text-[13px] font-medium text-[#07080d] transition hover:bg-brand-400"
              >
                Reload page
              </button>
            </div>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
