# PROMPT 12 — Module Spec: Frontend Components

## When to use this prompt

When implementing or modifying anything in `frontend/`. The frontend is the public face of KEO; quality matters disproportionately.

## Pre-flight

1. Read `00_CLAUDE.md`.
2. Read `01_DESIGN_SYSTEM.md` IN FULL.
3. Look at the existing components in `frontend/components/` to match conventions.
4. Check the design tokens in `frontend/styles/tokens.css`.

## Architecture

```
frontend/
├── app/                       # Next.js App Router
│   ├── layout.tsx
│   ├── page.tsx                       # /
│   ├── domains/
│   │   ├── page.tsx                   # /domains
│   │   └── [domain_id]/page.tsx       # /domains/swe
│   ├── methodology/page.tsx
│   ├── data/page.tsx
│   ├── compare/page.tsx
│   ├── about/page.tsx
│   ├── cite/page.tsx
│   ├── api-docs/page.tsx
│   ├── opengraph-image.tsx            # OG card generator
│   └── api/                           # Internal route handlers (rare)
├── components/
│   ├── chrome/                        # Header, footer, nav
│   ├── charts/                        # Chart primitives
│   ├── domain/                        # Domain-specific components
│   ├── methodology/                   # Methodology page components
│   └── primitives/                    # Buttons, links, typography
├── lib/
│   ├── api/                           # Typed API client
│   ├── data/                          # Data fetching helpers
│   ├── i18n/                          # Translation strings
│   ├── analytics/                     # Plausible/Umami integration
│   └── utils/
├── public/
│   ├── fonts/                         # IBM Plex (self-hosted)
│   └── data/                          # Static lookup tables
├── styles/
│   ├── tokens.css                     # Design tokens
│   ├── globals.css                    # Global styles
│   └── tailwind.config.ts
└── tests/
    ├── unit/                          # Vitest
    ├── e2e/                           # Playwright
    ├── a11y/                          # axe-core
    └── visual/                        # Chromatic or similar
```

## Component conventions

### Naming

PascalCase for components: `DomainHeatmap`, `EffortTimeSeries`. File names match component names. One component per file.

### Server vs client components

Default to server components. Add `"use client"` only when:
- The component uses React state or refs.
- The component uses browser APIs.
- The component handles user events.

Server components fetch data via the typed API client. Client components receive data as props or fetch via SWR.

### Props

Props are typed via interfaces named `<Component>Props`. Optional props are explicit (`prop?: T` not `prop: T | undefined`). Defaults are destructured.

```tsx
interface DomainHeatmapProps {
  domains: DomainSummary[];
  threshold?: number;  // default 4
  onDomainClick?: (domainId: DomainId) => void;
}

export function DomainHeatmap({
  domains,
  threshold = 4,
  onDomainClick,
}: DomainHeatmapProps) {
  // ...
}
```

### Styling

- Tailwind utility classes for layout, spacing, basic typography.
- CSS modules for component-specific styles that don't fit utilities.
- Design tokens (CSS variables) for colors, fonts, spacing scale.
- No styled-components, no Emotion, no CSS-in-JS runtime.

### Forbidden patterns

- `any` type: ban. Use `unknown` and narrow.
- Inline styles for anything beyond dynamic colors that depend on data.
- `useEffect` for data fetching. Use server components or SWR.
- `dangerouslySetInnerHTML`. If you need HTML, render it server-side and sanitize.
- Global state libraries. Server components + URL state are sufficient.
- Animation libraries. CSS transitions and the rare `<motion>` from Framer (only if absolutely needed).

## Charts

Charts are the most important UI element in KEO. Get them right.

### Library choice

- **Observable Plot** for most charts. It's declarative, accessible, and produces clean SVG.
- **D3 directly** only for the heatmap and other custom visualizations that Plot can't express.

### Server-side rendering

Plot can render server-side. Wherever possible, render charts on the server and ship them as inline SVG with no JS hydration.

```tsx
// Server component
import * as Plot from "@observablehq/plot";

export function StaticEffortChart({ data }: { data: EffortPoint[] }) {
  const svg = Plot.plot({
    marks: [
      Plot.line(data, { x: "month", y: "effort_indexed" }),
      Plot.areaY(data, { x: "month", y1: "ci_lower", y2: "ci_upper", fillOpacity: 0.2 }),
    ],
    // ...
  }).outerHTML;
  
  return <div dangerouslySetInnerHTML={{ __html: svg }} />;
}
```

(Note: `dangerouslySetInnerHTML` is acceptable here because Plot's output is sanitized SVG; this is the explicit exception.)

### Interactive charts

Reserve interactivity for cases where it adds genuine value:
- Tooltips on hover.
- The methodology page's calibration slider.
- The cross-domain comparison's selection.

Keep interactions minimal. Don't add zoom, pan, or selection unless explicitly requested.

### Chart accessibility

Every chart has an accessible alternative:
- `aria-label` describing the chart's content.
- A hidden `<table>` containing the underlying data, exposed to screen readers via `aria-describedby`.
- Keyboard navigation for interactive charts (arrow keys move tooltip).

## API client

Auto-generated from the OpenAPI spec via `openapi-typescript`. Lives at `lib/api/client.ts`. Never write API types by hand.

Helper functions wrap the client for common queries:

```tsx
// lib/api/domains.ts
export async function getDomain(domainId: DomainId): Promise<DomainDetail> {
  const res = await client.GET("/api/v1/domains/{domain_id}", {
    params: { path: { domain_id: domainId } }
  });
  if (res.error) throw new ApiError(res.error);
  return res.data;
}
```

Server components call these directly; client components use SWR with these as fetchers.

## Performance budgets

Enforced in CI via Lighthouse CI:
- Performance score: ≥ 95
- Accessibility score: ≥ 95 (target 100)
- Best Practices score: ≥ 95
- SEO score: ≥ 95

Performance budget:
- Total JavaScript bundle: ≤ 100KB gzipped on landing page.
- Total CSS: ≤ 30KB gzipped.
- LCP: ≤ 1500ms on broadband, ≤ 3000ms on Slow 3G.
- Time to Interactive: ≤ 2000ms on broadband.

If a PR breaks the budget, it fails CI.

## Image handling

- Use Next.js `<Image>` for any raster image.
- Subset SVGs aggressively. Inline small ones; reference large ones.
- No raster images > 200KB.
- No icon fonts. SVGs only.

## Fonts

- IBM Plex family self-hosted in `public/fonts/`.
- Subset to Latin only.
- Use `font-display: swap`.
- Preload the most critical fonts in the layout's `<head>`.

## Internationalization scaffolding

All user-facing strings live in `lib/i18n/en.ts`:

```ts
export const strings = {
  landing: {
    eyebrow: "Research Program, v2026.04",
    title: "The Knowledge Elasticity Observatory",
    lede: "Across {count} knowledge domains, we estimate effort elasticity ε...",
    // ...
  },
  // ...
} as const;
```

Component code references `strings.landing.title` rather than inline strings. Future translation just adds `lib/i18n/<locale>.ts` files.

Number and date formatting via `Intl`:

```ts
export function fmtNumber(n: number, locale = "en-US"): string {
  return new Intl.NumberFormat(locale, { 
    maximumFractionDigits: 2 
  }).format(n);
}
```

## SEO

- `<title>` and `<meta name="description">` on every route.
- OG images via `opengraph-image.tsx` route handlers.
- Twitter Card meta tags.
- `canonical` URLs.
- Schema.org Dataset markup on relevant pages.
- Sitemap auto-generated.
- robots.txt allows search engines, disallows AI training scrapers we want to deny.

## Testing

### Unit tests (Vitest)

- Pure logic functions in `lib/`.
- Component snapshot tests for stable components.
- Threshold: 70% coverage on lib, 50% on components.

### E2E tests (Playwright)

Critical user journeys:
- Landing page renders, heatmap visible, click-through to domain works.
- Domain detail page renders all sections.
- Methodology page slider updates ε̂ display.
- API docs explorer works.

Run on Chromium, Firefox, WebKit. Mobile viewports too.

### Accessibility tests (axe-core via Playwright)

Every public route is scanned. AA violations fail CI.

### Visual regression tests

Use Chromatic or Percy. Snapshot the landing page, each domain page, and the methodology page. Visual changes require explicit review.

## Hand-off

Before merging a frontend PR:
1. All tests pass.
2. Lighthouse CI scores meet thresholds.
3. axe-core finds no AA violations.
4. Visual regression diffs reviewed and approved.
5. Manual review on mobile (real device, not just emulator).
6. Editorial review if any user-facing copy changed.

Then merge.
