# 5. Frontend Design and Implementation

## 5.1 Technology Stack

| Technology | Version | Purpose |
|---|---|---|
| Next.js | 16.0.7 | React framework with server-side rendering and file-based routing |
| React | 19.2.0 | UI component library |
| Tailwind CSS | 4.x | Utility-first CSS framework |
| TypeScript | 5.x | Type-safe JavaScript |
| pnpm | 10.20.0 | Package manager |
| Radix UI | — | Accessible headless UI primitives (navigation menu) |
| Iconify | 6.x | Icon library integration |
| Motion (Framer Motion) | 12.x | Animation library |

## 5.2 Application Structure

The frontend uses Next.js **App Router** (file-based routing under `app/`):

```
frontend/
├── app/
│   ├── layout.tsx            # Root layout: <html>, <body>, Nav, Footer
│   ├── page.tsx              # Home page (route: /)
│   ├── globals.css           # Global styles & Tailwind directives
│   └── result/[rid]/
│       ├── page.tsx          # Result page (route: /result/:rid)
│       └── ResultClient.tsx  # Client component for data fetching & display
├── components/ui/
│   ├── nav.tsx               # Top navigation bar
│   ├── footer.tsx            # Site footer
│   ├── graded-text.tsx       # Colour-coded text with grade superscript
│   ├── textarea.tsx          # Styled textarea input
│   ├── marquee.tsx           # Horizontal scrolling testimonial component
│   ├── orbiting-circles.tsx  # Animated orbiting circle decorations
│   ├── retro-grid.tsx        # Background grid decoration
│   └── navigation-menu.tsx   # Radix-based navigation menu primitives
├── lib/
│   ├── grading-system.ts     # Score → grade → colour mapping logic
│   └── utils.ts              # Tailwind class merging utility (cn)
└── public/images/            # Static assets
```

## 5.3 Page Architecture

### 5.3.1 Home Page (`app/page.tsx`)

The home page is a client component (`"use client"`) that provides:

1. **Hero Section** — A centred text input area with a retro-grid background where users paste text for analysis.
2. **Feature Sections** — Three alternating sections explaining the system's capabilities (AI-powered verification, credibility reports, academic readiness).
3. **Testimonials** — Animated marquee displaying user review cards.

**User Flow**:

```
User enters text → Clicks submit → Generate unique RID (timestamp + random)
→ Store text in sessionStorage as `text-{RID}` → Navigate to /result/{RID}
```

### 5.3.2 Result Page (`app/result/[rid]/`)

The result page uses Next.js **dynamic routing** with the `[rid]` parameter. It consists of:

- **`page.tsx`** — Server component that extracts the `rid` parameter and renders the `ResultClient`.
- **`ResultClient.tsx`** — Client component that handles the full lifecycle:

**Data Flow**:

```
1. Check sessionStorage for cached result (`result-{RID}`)
2. If cached → parse and display immediately
3. If not cached:
   a. Read original text from sessionStorage (`text-{RID}`)
   b. POST to backend API: /retrieve-references with {text}
   c. Convert API response to ResultData format
   d. Cache result in sessionStorage
   e. Render results
```

### 5.3.3 API Response Conversion

The `convertApiResponseToResultData()` function transforms the backend response into a frontend-friendly format:

- Filters entries where `is_claim === true`
- Converts `truth_score` (0.0–1.0) to `confidenceScore` (0–100)
- Calculates overall score as the average of all claim scores
- Creates inline text segments by matching claim text positions in the original input
- Builds detailed assertion records with sources, explanations, and evidence

## 5.4 Grading System (`lib/grading-system.ts`)

The grading system maps numeric scores to letter grades with colour coding:

| Score Range | Letter Grade | Colour | Text Class | Background Class |
|---|---|---|---|---|
| 90–100 | A | Green | `text-green-600` | `bg-green-600` |
| 80–89 | B | Blue | `text-blue-500` | `bg-blue-500` |
| 70–79 | C | Yellow | `text-yellow-500` | `bg-yellow-500` |
| 60–69 | D | Orange | `text-orange-400` | `bg-orange-400` |
| 0–59 | F | Red | `text-red-600` | `bg-red-600` |

**Key Functions**:

- `getGradeThreshold(score)` — Returns the full threshold object for a score.
- `getScoreGrade(score)` — Returns the letter grade.
- `getScoreColor(score)` — Returns the colour name.
- `getScoreTextColor(score)`/ `getScoreBgColor(score)` — Returns Tailwind CSS classes.
- `calculateScoreDistribution(scores)` — Computes the distribution of scores across grade ranges.

## 5.5 Key UI Components

### 5.5.1 GradedText (`components/ui/graded-text.tsx`)

A reusable component that renders text with a colour determined by a numeric grade, plus a superscript grade annotation (e.g., `[85]`). Uses the unified grading system for colour resolution.

**Props**:

- `grade: number` — Score value (0–100), default 100
- `color: 'auto' | string` — Colour mode; `'auto'` uses the grading system
- `showUnderline: boolean` — Whether to underline the text, default true

### 5.5.2 Navigation (`components/ui/nav.tsx`)

A sticky top navigation bar built on Radix UI `NavigationMenu` primitives. Features backdrop blur and a branded "Cite Me" logo link.

### 5.5.3 Footer (`components/ui/footer.tsx`)

A responsive four-column footer with branding, product links, resource links, and social media icons.

## 5.6 State Management

The frontend uses **no global state management library**. State is managed through:

1. **React `useState`** — Local component state for text input, loading flags, and result data.
2. **`sessionStorage`** — Browser-level persistence for:
   - Input text (`text-{RID}`)
   - Cached analysis results (`result-{RID}`)

This approach is sufficient because each analysis is an independent, self-contained operation with no cross-page shared state requirements.

## 5.7 API Communication

The frontend communicates with the backend via a single `fetch()` call:

```typescript
const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

const response = await fetch(`${apiBaseUrl}/retrieve-references`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
});
```

The backend URL is configurable via the `NEXT_PUBLIC_API_BASE_URL` environment variable, defaulting to `http://localhost:8000` for local development.
