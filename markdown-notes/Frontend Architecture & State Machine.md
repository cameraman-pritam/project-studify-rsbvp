# Frontend Architecture & State Machine
**Project Studify** (RSBVP 2026–27)

## 1. Core Technology Stack
* **Framework:** React 19 (`react`, `react-dom`)
* **Build System:** Vite 8 + Bun runtime
* **CSS & Design System:** Tailwind CSS v4 with custom slate & emerald green tint design system
* **Component Primitives:** shadcn/ui pattern built on accessible semantic markup, class-variance-authority (`cva`), `clsx`, and `tailwind-merge`
* **Routing:** `react-router-dom` v7 with dynamic code-splitting and `React.lazy`
* **Testing:** Vitest + React Testing Library + JSDOM

---

## 2. Page & Routing Architecture
All main view routes are lazy-loaded with individual chunk generation:

| Route | Page Component | Key Functionality |
| :--- | :--- | :--- |
| `/` | `LandingPage.jsx` | Project overview, RSBVP exhibition highlights, interactive route cards, architecture walkthrough. |
| `/dashboard` | `DashboardPage.jsx` | Student mission control: daily micro-task queue, streak, fatigue gauge, quick diagnostic launch, recalibration button. |
| `/timeline` | `TimelinePage.jsx` | Year-round/month-round adaptive schedule calendar, custom daily hour controls, task completion toggling, filter by subject. |
| `/practice` | `PracticePage.jsx` | Algorithmic DPP engine: generates randomized question parameters, instant IRT evaluation, step-by-step calculus/physics solutions, BKT updating. |
| `/analytics` | `AnalyticsPage.jsx` | Interactive DAG prerequisite dependency graph, root gap backtracker, Bayesian Knowledge Tracing telemetry ($P(L_0), P(T), P(G), P(S)$). |
| `/syllabus` | `SyllabusPage.jsx` | Complete syllabus catalog for JEE, NEET, NDA, CBSE 10, 11, 12 with concept breakdown and weightages. |
| `/auth` | `AuthPage.jsx` | Local-first identity switcher, target exam selector, study hours budget, and one-click demo presets. |
| `/settings` | `SettingsPage.jsx` | C++ Crow daemon connection manager (localhost:8080), telemetry export (JSON), and reset. |
| `*` | `NotFoundPage.jsx` | 404 handler with fallback redirect. |

---

## 3. Global State Machine (`AppContext.jsx`)
The frontend state is centralized in a single reactive context, persisted locally in `localStorage`:

```
┌────────────────────────────────────────────────────────┐
│                   AppContext State                     │
├──────────────────────────┬─────────────────────────────┤
│ profile                  │ { name, targetExam, hours } │
│ timeline                 │ { days, tasks, version }    │
│ bktSkills                │ { pL, pT, pG, pS }          │
│ backendStatus            │ { connected, latencyMs }    │
│ recalibrationNotice      │ { title, message }          │
└──────────────────────────┴─────────────────────────────┘
                            │
       ┌────────────────────┼────────────────────┐
       ▼                    ▼                    ▼
markTaskToggle()     simulateMissedDay()  recordPracticeResult()
(updates task state) (runs Genetic Remap) (updates BKT posterior)
```

---

## 4. Local-First C++ Crow Daemon Bridge (`crowApi.js`)
* **Primary Path:** Pings `http://localhost:8080/api/v1/health`. If Crow is active, requests are routed to the compiled C++ daemon.
* **Autonomous Fallback:** If running standalone (booth without C++ server or mobile device), an internal deterministic algorithm engine executes:
  - DAG topological sorting
  - Slotted task distribution
  - Parameterized math question synthesis
  - Exact Bayesian update formula:
    $$P(L_{t+1}|Correct) = \frac{P(L_t)(1 - P(S))}{P(L_t)(1 - P(S)) + (1 - P(L_t))P(G)}$$
    $$P(L_{t+1}) = P(L_{t+1}|Obs) + (1 - P(L_{t+1}|Obs)) \times P(T)$$
