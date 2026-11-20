import { avatarTone, initials } from "../../lib/format";

const SIZES = {
  xs: "h-7 w-7 text-[10px]",
  sm: "h-9 w-9 text-[11px]",
  md: "h-10 w-10 text-xs",
  lg: "h-14 w-14 text-base",
  xl: "h-20 w-20 text-xl",
};

export default function Avatar({ name = "", size = "md", className = "", square = false }) {
  return (
    <span
      className={`inline-flex shrink-0 items-center justify-center bg-gradient-to-br font-bold text-white shadow-sm ${
        square ? "rounded-xl" : "rounded-full"
      } ${avatarTone(name)} ${SIZES[size]} ${className}`}
      aria-hidden="true"
    >
      {initials(name) || "?"}
    </span>
  );
}
