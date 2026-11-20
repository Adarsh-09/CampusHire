import { ChevronLeft, ChevronRight } from "lucide-react";
import Button from "./Button";

export function TableWrap({ children, className = "" }) {
  return (
    <div className={`overflow-x-auto ${className}`}>
      <table className="w-full border-collapse text-left">{children}</table>
    </div>
  );
}

export function Th({ children, className = "" }) {
  return <th className={`table-head ${className}`}>{children}</th>;
}

export function Td({ children, className = "" }) {
  return <td className={`table-cell ${className}`}>{children}</td>;
}

export function Pagination({ meta, page, onPageChange }) {
  if (!meta || meta.pages <= 1) return null;
  const start = (meta.page - 1) * meta.per_page + 1;
  const end = Math.min(meta.page * meta.per_page, meta.total);
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 px-5 py-3.5">
      <p className="text-xs text-slate-500">
        Showing <span className="font-semibold text-slate-700">{start}–{end}</span> of{" "}
        <span className="font-semibold text-slate-700">{meta.total}</span>
      </p>
      <div className="flex items-center gap-1.5">
        <Button
          size="sm"
          variant="secondary"
          onClick={() => onPageChange(page - 1)}
          disabled={page <= 1}
          icon={ChevronLeft}
        >
          Previous
        </Button>
        <span className="px-2 text-xs font-medium text-slate-500">
          Page {meta.page} of {meta.pages}
        </span>
        <Button
          size="sm"
          variant="secondary"
          onClick={() => onPageChange(page + 1)}
          disabled={page >= meta.pages}
          iconRight={ChevronRight}
        >
          Next
        </Button>
      </div>
    </div>
  );
}
