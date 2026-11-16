import React, { lazy, Suspense } from "react"
import { BrowserRouter, Routes, Route } from "react-router-dom"
import { AppProvider } from "@/context/AppContext"
import { AppLayout } from "@/components/layout/AppLayout"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"

const LandingPage = lazy(() => import("@/pages/LandingPage"))
const DashboardPage = lazy(() => import("@/pages/DashboardPage"))
const TimelinePage = lazy(() => import("@/pages/TimelinePage"))
const PracticePage = lazy(() => import("@/pages/PracticePage"))
const AnalyticsPage = lazy(() => import("@/pages/AnalyticsPage"))
const SyllabusPage = lazy(() => import("@/pages/SyllabusPage"))
const AuthPage = lazy(() => import("@/pages/AuthPage"))
const SettingsPage = lazy(() => import("@/pages/SettingsPage"))
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage"))

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Suspense fallback={<LoadingSpinner text="Loading Studify workspace..." />}>
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<LandingPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/timeline" element={<TimelinePage />} />
              <Route path="/practice" element={<PracticePage />} />
              <Route path="/analytics" element={<AnalyticsPage />} />
              <Route path="/syllabus" element={<SyllabusPage />} />
              <Route path="/auth" element={<AuthPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AppProvider>
  )
}
