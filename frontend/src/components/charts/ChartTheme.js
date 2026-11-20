export const CHART_COLORS = {
  blue: "#60a5fa",
  slate: "#8f8f9c",
  amber: "#e89c2c",
  emerald: "#34d399",
  rose: "#fb7185",
};

// In-progress statuses stay neutral so only the outcome carries colour.
export const STATUS_COLORS = {
  Applied: "#8f8f9c",
  "Under Review": "#8f8f9c",
  Shortlisted: "#b0b0bc",
  Interview: "#b0b0bc",
  Selected: "#34d399",
  Rejected: "#fb7185",
};

export const BAND_COLORS = {
  "0–4 LPA": "#4b4b57",
  "4–8 LPA": "#6a6a78",
  "8–12 LPA": "#8f8f9c",
  "12+ LPA": "#e89c2c",
};

export const tooltipStyle = {
  contentStyle: {
    borderRadius: 10,
    border: "1px solid rgba(255,255,255,0.1)",
    background: "rgba(12,12,15,0.95)",
    boxShadow: "0 12px 32px -12px rgba(0,0,0,0.7)",
    fontSize: 12,
    padding: "8px 12px",
  },
  labelStyle: { fontWeight: 600, color: "#f2f2f7", marginBottom: 2 },
  itemStyle: { color: "#b0b0bc" },
  cursorStyle: { fill: "rgba(255,255,255,0.04)" },
};
