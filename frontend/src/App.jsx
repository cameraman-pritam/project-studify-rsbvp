import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import { AppLayout } from "@/components/layout/AppLayout"
import { AppProvider } from "@/context/AppContext"
import { lazy, Suspense } from "react"
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"

const LandingPage = lazy(() => import("@/pages/LandingPage"))
const LoginPage = lazy(() => import("@/pages/auth/LoginPage"))
const CreateAccountPage = lazy(() => import("@/pages/auth/CreateAccountPage"))
const ProfilePage = lazy(() => import("@/pages/auth/ProfilePage"))
const DashboardPage = lazy(() => import("@/pages/DashboardPage"))
const LeaderboardsPage = lazy(() => import("@/pages/dashboard/LeaderboardsPage"))
const StatsPage = lazy(() => import("@/pages/dashboard/StatsPage"))
const CheckpointsPage = lazy(() => import("@/pages/dashboard/CheckpointsPage"))
const DppPage = lazy(() => import("@/pages/materials/DppPage"))
const SyllabusPage = lazy(() => import("@/pages/SyllabusPage"))
const TestPage = lazy(() => import("@/pages/materials/TestPage"))
const TimelinePage = lazy(() => import("@/pages/TimelinePage"))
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
              <Route path="/landing" element={<LandingPage />} />

              <Route path="/auth" element={<Navigate to="/auth/login" replace />} />
              <Route path="/auth/login" element={<LoginPage />} />
              <Route path="/auth/create-acc" element={<CreateAccountPage />} />
              <Route path="/auth/profile" element={<ProfilePage />} />

              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/dashboard/leaderboards" element={<LeaderboardsPage />} />
              <Route path="/dashboard/stats" element={<StatsPage />} />
              <Route path="/dashboard/checkpoints" element={<CheckpointsPage />} />

              <Route path="/materials" element={<Navigate to="/materials/dpp" replace />} />
              <Route path="/materials/dpp" element={<DppPage />} />
              <Route path="/materials/syllabus" element={<SyllabusPage />} />
              <Route path="/materials/test" element={<TestPage />} />

              <Route path="/timeline" element={<TimelinePage />} />
              <Route path="/practice" element={<Navigate to="/materials/dpp" replace />} />
              <Route path="/analytics" element={<Navigate to="/dashboard/stats" replace />} />
              <Route path="/syllabus" element={<Navigate to="/materials/syllabus" replace />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AppProvider>
  )
}
