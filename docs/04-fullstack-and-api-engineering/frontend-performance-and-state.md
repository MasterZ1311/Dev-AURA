# Frontend Performance & State Architecture

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic HTML/CSS and React (or any component framework)  
> **Target Outcome**: Understand what makes web apps feel snappy (Core Web Vitals) and cleanly separate server data from local UI state.

---

## Why This Matters (Plain-English Introduction)

Users judge a website within the first two seconds. If images jump around while loading, buttons freeze for half a second when clicked, or your React app fetches the same `/api/user` endpoint five times on one page, the app feels broken.

Most frontend performance and state bugs come from one mistake: **putting server data (fetched from an API) into the same global store as UI state (like "is the sidebar open?")**. Separating those two concerns—and keeping your JavaScript bundle small—solves 80% of frontend headaches.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Core Web Vitals (CWV)** | Google's three key measurements of real-user speed and smoothness: **LCP** (loading), **INP** (responsiveness), and **CLS** (visual stability). |
| **Server State** | Data that lives in your backend database (users, posts, orders). Your frontend only holds a temporary cached copy of it. |
| **Client UI State** | Temporary state that only exists in the browser (dark mode toggle, modal open/closed, search input text). |
| **Code Splitting / Lazy Loading** | Splitting a big JavaScript bundle into smaller chunks so the browser only downloads heavy components (like a chart) when needed. |
| **Stale-While-Revalidate** | Showing cached data instantly to the user while quietly fetching fresh data in the background. |

---

## Technical Architecture: State Lifecycle and DOM Commit Pipeline

High-performance frontends separate asynchronous server cache from ephemeral client UI state, avoiding unnecessary re-renders in the browser engine:

```mermaid
graph TD
    UserAction[User Interaction: Click / Keypress] --> Dispatcher{State Category}
    
    Dispatcher -->|Ephemeral Client State: Modals, Theme| ZustandStore[Client Store: Zustand / Nano Stores]
    Dispatcher -->|Asynchronous Server State: REST / GraphQL| ServerCache[Server Cache: TanStack Query / SWR]
    
    ServerCache <-->|Deduplicated Stale-While-Revalidate| NetworkEndpoint[Remote API / Edge Cache]
    
    ZustandStore & ServerCache --> StateChange[Atomic State Mutation Notification]
    
    subgraph Browser Render Loop & Reconciliation
        StateChange --> RenderPhase["Render Phase: Fiber Tree Diffing & Work Scheduling (Concurrent)"]
        RenderPhase --> CommitPhase["Commit Phase: Mutate Host DOM Elements"]
        CommitPhase --> LayoutPaint["Browser Engine: Recalculate Styles, Layout & Composite (Paint)"]
    end
    
    LayoutPaint --> FrameOutput["60 FPS Frame Output: Target INP < 200ms"]
```

---

## Core Web Vitals (CWV) Targets

1. **LCP (Largest Contentful Paint)**: < 2.5s (Time taken to render main visible content).
2. **INP (Interaction to Next Paint)**: < 200ms (User interaction responsiveness).
3. **CLS (Cumulative Layout Shift)**: < 0.1 (Visual stability during rendering).

---

## Performance Optimization Techniques

### 1. Asset & Image Optimization
- Use WebP and AVIF modern formats.
- Declare explicit `width` and `height` properties to eliminate layout shift (CLS).
- Apply `loading="lazy"` to below-the-fold media.

### 2. Code Splitting & Dynamic Imports
```typescript
import dynamic from 'next/dynamic';

const HeavyAnalyticsChart = dynamic(() => import('@/components/AnalyticsChart'), {
  loading: () => <ChartSkeleton />,
  ssr: false
});
```

### 3. Server State vs Client State Separation
- **Server Cache State**: Use **TanStack Query** (React Query) or SWR for caching, deduplicating, and revalidating server data.
- **Client State**: Use **Zustand** or signals for lightweight, boilerplate-free global UI state.

```typescript
import { create } from 'zustand';

interface ThemeStore {
  mode: 'dark' | 'light';
  toggleMode: () => void;
}

export const useThemeStore = create<ThemeStore>((set) => ({
  mode: 'dark',
  toggleMode: () => set((state) => ({ mode: state.mode === 'dark' ? 'light' : 'dark' })),
}));
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Fetching API data inside `useEffect` + `useState` everywhere** | Causes duplicate network calls, race conditions, and missing loading/error states. | Use **TanStack Query** or **SWR** for automatic caching, deduplication, and retries. |
| **Images causing page jumps (high CLS)** | Browser doesn't know how tall an image is until it finishes downloading. | Always set explicit `width` and `height` (or CSS `aspect-ratio`) on `<img>` elements. |
| **Loading a 500 KB chart/editor library on the homepage** | Importing heavy libraries at the top of a shared file. | Use `dynamic(() => import(...))` or `React.lazy()` so heavy code only downloads when rendered. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What do LCP, INP, and CLS measure?**
   <details>
   <summary>Reveal Answer</summary>
   LCP = Loading speed of the largest visible content (&lt;2.5s). INP = Responsiveness to clicks/keypresses (&lt;200ms). CLS = Visual stability / layout jumping (&lt;0.1).
   </details>

2. **Why shouldn't you store fetched API data in a client store like Zustand alongside your dark-mode toggle?**
   <details>
   <summary>Reveal Answer</summary>
   API data needs caching, background revalidation, deduplication, and stale-time tracking—which TanStack Query / SWR handle automatically. Client stores are for synchronous UI state.
   </details>

3. **How do you fix Cumulative Layout Shift (CLS) on images?**
   <details>
   <summary>Reveal Answer</summary>
   Provide explicit <code>width</code> and <code>height</code> attributes (or CSS <code>aspect-ratio</code>) so the browser reserves the exact space before the image downloads.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Open Chrome DevTools (`F12`) on any web app you are building, go to the **Lighthouse** tab, and run a **Performance** audit.
2. Check your LCP, INP/TBT, and CLS scores, and inspect the "Opportunities" list to see which asset or script is slowest.

---

## References & Next Steps

- [web.dev: Core Web Vitals](https://web.dev/explore/learn-core-web-vitals)
- [TanStack Query Documentation](https://tanstack.com/query/latest)
- **Next Guide**: [Authentication Architecture, OAuth2 & Session Management](./auth-and-session-management.md)

---

## Contributor Challenges
- [ ] React Server Components (RSC) performance mental model.
- [ ] Bundle analysis guide using `@next/bundle-analyzer` and `vite-bundle-visualizer`.
