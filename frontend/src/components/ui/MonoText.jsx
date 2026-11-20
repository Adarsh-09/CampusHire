export function MonoText({ children, className = "", ...props }) {
  return (
    <span className={`font-mono tabular-nums ${className}`} {...props}>
      {children}
    </span>
  );
}

export default MonoText;
