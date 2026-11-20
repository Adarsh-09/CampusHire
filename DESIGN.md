---
name: CampusHire
description: Dark-mode college placement workspace with an authentic 3D rolling golden particle wave hero, interactive accordion role catalog, and four-step verification timeline.
colors:
  ink-deepest: "#050507"
  ink-bg: "#08080c"
  ink-surface: "#121214"
  ink-surface-hover: "#18181c"
  ink-raised: "#1a1e28"
  ink-border: "rgba(255, 255, 255, 0.08)"
  ink-text-muted: "#7a8296"
  ink-text-secondary: "#a3a9b8"
  ink-text-primary: "#eef0f5"
  ink-text-pure: "#ffffff"
  ember: "#e89c2c"
  ember-soft: "#f59e0b"
  ember-deep: "#c2690a"
  semantic-green: "#4cc38a"
  semantic-red: "#e5484d"
typography:
  display:
    fontFamily: "Space Grotesk, Inter, sans-serif"
    fontWeight: 700
    lineHeight: 1.02
  body:
    fontFamily: "Inter, sans-serif"
    fontWeight: 400
    lineHeight: 1.5
  mono:
    fontFamily: "JetBrains Mono, monospace"
rounded:
  landing-cta: "9999px"
  control: "8px"
  badge: "9999px"
  card: "16px"
  panel: "20px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  xxl: "32px"
elevation:
  card: "0 1px 2px rgb(0 0 0 / 0.4)"
  lift: "0 16px 32px -12px rgb(0 0 0 / 0.7)"
motion:
  easing: "cubic-bezier(0.22, 1, 0.36, 1)"
  fast: "150ms cubic-bezier(0.22, 1, 0.36, 1)"
  normal: "250ms cubic-bezier(0.22, 1, 0.36, 1)"
---

# Design System: CampusHire

## Creative North Star: "The Firing Line"

CampusHire pairs the quiet authority of an academic placement registry with high-craft cinematic presentation.

### Reference Architecture (from Visual Assets)
1. **Hero (Image 1):** Pure black horizon (`#050507`) with a live 3D rolling amber/golden particle wave field (`@react-three/fiber`), bold high-contrast headline (`Placements are firing.`), and a crisp white pill primary action (`Get started`).
2. **Opportunities Catalog (Image 2):** Expandable accordion role cards on deep neutral panels (`#121214`), categorized pill filters (`All 13`, `Engineering 6`, etc.), location filters, and explicit package figures (`₹18.5 LPA`).
3. **Four-Step Verification Timeline (Image 3):** Connected vertical step pipeline paired with a high-fidelity framed placement officer contact card with genuine photography and direct communication channels.

## Colors & Surfaces
- **Deepest Black** (`#050507`): Landing page backdrop and Three.js canvas background.
- **Card Panel** (`#121214`): Interactive role accordions, login cards, and process blocks.
- **Card Hover** (`#18181c`): Hover state on expandable cards.
- **Border / Hairline** (`rgba(255, 255, 255, 0.08)`): Clean divider between surfaces.
- **Accent Ember** (`#e89c2c`): Highlight text ("firing."), key package numerals, and active status indicators.
- **Action White** (`#ffffff`): Primary landing button fill with pure black text for maximum contrast.

## Typography
- **Display:** Space Grotesk (700 bold for hero headlines, 600 for card headers).
- **Body:** Inter (400 regular, 500 medium).
- **Mono:** JetBrains Mono for packages (`₹18.5 LPA`), dates, and metrics.
- **Sentence Case:** Clean modern sentence-case labels across navigation and forms.

## Components & Form Language
- **Landing CTA Buttons:** Crisp white pill shape (`rounded-full bg-white text-[#050507] hover:bg-slate-200 px-7 py-3 text-[15px] font-semibold`).
- **Interactive Accordions:** Clean collapsed row with title, company, location, package, and chevron toggle; expanded state reveals criteria requirements and "Apply for this role →" action.
- **Timeline & Contact Block:** Linear connected step timeline alongside an authentic framed portrait card for Dr. Priya Raman (Head of Training & Placements).
- **Instant Demo Authentication:** One-click demo credential autofill and login for Placement Officer, Student, and Recruiter roles with automatic offline preview fallback.
