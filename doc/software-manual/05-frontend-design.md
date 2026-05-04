# 5. Frontend Design and Implementation

## 5.1 Technology Stack

| Technology | Version | Purpose |
|---|---|---|
| Next.js | 16.x | React framework with the App Router and file-based routing |
| React | 19.x | UI component library |
| Tailwind CSS | 4.x | Utility-first CSS framework |
| TypeScript | 5.x | Type-safe JavaScript |
| pnpm | 10.x | Package manager (workspace-aware) |
| Radix UI | 1.x | Accessible headless UI primitives (navigation menu) |
| Iconify (`@iconify/react`) | 6.x | Icon library integration |
| `lucide-react` | 0.5x | Lightweight icon set |
| Motion (Framer Motion) | 12.x | Animation library |
| `@supabase/supabase-js` | 2.x | Supabase client used by the share API routes |
| VitePress | 2.x (alpha) | Documentation site generator (separate workspace) |

## 5.2 Application Structure

The frontend uses Next.js **App Router** (file-based routing under `app/`):

```text
frontend/
├── app/
│   ├── layout.tsx                          # Root layout: <html>, <body>, Nav, Footer
│   ├── page.tsx                            # Home page (route: /)
│   ├── globals.css                         # Global styles & Tailwind directives
│   ├── result/[rid]/
│   │   ├── page.tsx                        # Result page wrapper (route: /result/:rid)
│   │   └── ResultClient.tsx                # Client component for fetch, share, render
│   ├── share/[share_code]/
│   │   └── page.tsx                        # Read-only shared result page
│   └── api/share/
│       ├── route.ts                        # POST: persist a new share
│       ├── [share_code]/route.ts           # GET: load a shared result
│       ├── verify/route.ts                 # POST: verify a share password
│       └── privacy/route.ts                # POST: update share privacy
├── components/ui/
│   ├── nav.tsx                             # Top navigation bar
│   ├── footer.tsx                          # Site footer
│   ├── graded-text.tsx                     # Colour-coded text with grade superscript
│   ├── textarea.tsx                        # Styled textarea input
│   ├── marquee.tsx                         # Horizontal scrolling testimonial component
│   ├── orbiting-circles.tsx                # Animated orbiting circle decorations
│   ├── retro-grid.tsx                      # Background grid decoration
│   └── navigation-menu.tsx                 # Radix-based navigation menu primitives
├── lib/
│   ├── grading-system.ts                   # Score → grade → colour mapping logic
│   └── utils.ts                            # Tailwind class merging utility (cn)
└── public/                                 # Static assets and built docs (under /docs/)
```

## 5.3 Page Architecture

### 5.3.1 Home Page (`app/page.tsx`)

The home page is a client component (`"use client"`) that provides:

1. **Hero Section** — A centred text input area with a retro-grid background where users paste text or a URL for analysis.
2. **Feature Sections** — Three alternating sections explaining the system's capabilities (AI-powered verification, credibility reports, academic readiness).
3. **Testimonials** — Animated marquee displaying user review cards.

**User flow**:

![User flow from text input to results page](images/user-flow.png)

### 5.3.2 Result Page (`app/result/[rid]/`)

The result page uses Next.js **dynamic routing** with the `[rid]` parameter. It consists of:

- **`page.tsx`** — Server component that extracts the `rid` parameter and renders the `ResultClient`.
- **`ResultClient.tsx`** — Client component that handles the full lifecycle: cache-check, optional share-record lookup, backend call, conversion, rendering, and share/privacy interactions.

**Data flow**:

![Result page lifecycle (cache → share lookup → backend call → render)](images/result-lifecycle.png)

### 5.3.3 Shared Result Page (`app/share/[share_code]/page.tsx`)

A standalone read-only page that fetches the shared record via `GET /api/share/[share_code]`. If the response sets `requiresPassword: true` and the visitor is not the owner, the page renders a password prompt. The submitted password is verified by `POST /api/share/verify`; on success, the cached result data is rendered using the same grading system as the live result page.

### 5.3.4 API Response Conversion

The `convertApiResponseToResultData()` helper in `ResultClient.tsx` transforms the backend response into a frontend-friendly format:

- Filters entries where `is_claim === true` for the per-claim assertion list.
- Converts `truth_score` (0.0–1.0) to `confidenceScore` (0–100) by multiplying by 100 and rounding.
- Calculates the overall page score as the average of all claim scores.
- Creates inline text segments by matching claim text positions in the original input, so non-claim spans render in plain colour and claims render with their grade colour.
- Builds detailed assertion records with sources, explanations, and snippet evidence used in the drill-down view.

## 5.4 Grading System (`lib/grading-system.ts`)

The grading system maps numeric scores to letter grades with colour coding. It is the single source of truth for grade colours across the application.

| Score Range | Letter Grade | Colour | Text Class | Background Class |
|---|---|---|---|---|
| 90–100 | A | Green | `text-green-600` | `bg-green-600` |
| 80–89 | B | Blue | `text-blue-500` | `bg-blue-500` |
| 70–79 | C | Yellow | `text-yellow-500` | `bg-yellow-500` |
| 60–69 | D | Orange | `text-orange-400` | `bg-orange-400` |
| 0–59 | F | Red | `text-red-600` | `bg-red-600` |

**Key functions**:

- `getGradeThreshold(score)` — returns the full threshold object for a score.
- `getScoreGrade(score)` — returns the letter grade.
- `getScoreColor(score)` — returns the colour name.
- `getScoreTextColor(score)` / `getScoreBgColor(score)` — return Tailwind CSS class names.
- `calculateScoreDistribution(scores)` — computes the count and percentage of scores falling into each grade range.

## 5.5 Key UI Components

### 5.5.1 GradedText (`components/ui/graded-text.tsx`)

A reusable component that renders text with a colour determined by a numeric grade and an optional superscript grade annotation. Uses the unified grading system for colour resolution.

**Props**:

- `grade: number` — score value (0–100), default 100.
- `color: 'auto' | string` — colour mode; `'auto'` defers to the grading system.
- `showUnderline: boolean` — whether to underline the text, default `true`.

### 5.5.2 Navigation (`components/ui/nav.tsx`)

A sticky top navigation bar built on Radix UI `NavigationMenu` primitives. Features backdrop blur and a branded "Cite Me" logo link.

### 5.5.3 Footer (`components/ui/footer.tsx`)

A responsive four-column footer with branding, product links, resource links, and social media icons.

## 5.6 State Management

The frontend uses **no global state management library**. State is managed through:

1. **React `useState`** — Local component state for text input, loading flags, share UI, and result data.
2. **`sessionStorage`** — Tab-scoped persistence for:
   - Input text (`text-{RID}`)
   - Cached analysis results (`result-{RID}`)
   - Share-access tokens (`share-access-{RID}`) for re-entering a private share within the same tab
3. **`localStorage`** — Long-lived persistence for:
   - The owner UID (`owner_uid`), generated once via `crypto.randomUUID()` and reused across sessions to authenticate the creator of a shared result.

This approach is sufficient because each analysis is an independent, self-contained operation with no cross-page shared state requirements.

## 5.7 API Communication

### 5.7.1 Backend (FastAPI)

The frontend calls the FastAPI backend via a single `fetch()`:

```typescript
const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

const response = await fetch(`${apiBaseUrl}/retrieve-references`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
});
```

The backend URL is configurable via the `NEXT_PUBLIC_API_BASE_URL` environment variable, defaulting to `http://localhost:8000` for local development.

### 5.7.2 Share API (Next.js Route Handlers)

The share-related routes live inside `app/api/share/` and are served by Next.js itself, not the FastAPI backend. They use the Supabase JS client with the service role key (`SUPABASE_SECRET_KEY`) to read and write the `results_sharing` table. Passwords are hashed with Node's built-in `crypto.createHash('sha256')` before being stored or compared.
