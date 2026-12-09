import React, { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { RecalibrateModal } from "@/components/common/RecalibrateModal"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  Calendar,
  RefreshCw,
  CheckCircle2,
  Circle,
  Clock,
  AlertTriangle,
  Sparkles,
  LogIn,
  History,
} from "lucide-react"

export default function TimelinePage() {
  const {
    firebaseUser,
    profile,
    schedule,
    scheduleHistory,
    isLoading,
    isBusy,
    toggleSessionCompletion,
    completeDayAndTriggerTest,
    saveProfileAndSchedule,
  } = useApp()

  const navigate = useNavigate()
  const [isRecalibrateOpen, setIsRecalibrateOpen] = useState(false)
  const [showAllDays, setShowAllDays] = useState(false)

  if (isLoading) {
    return <LoadingSpinner text="Loading your study timeline..." />
  }

  if (!firebaseUser) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-14">
        <Card className="border-slate-800 bg-slate-900/80 p-6 text-center space-y-4">
          <LogIn className="w-10 h-10 text-emerald-400 mx-auto" />
          <h1 className="text-xl font-bold text-white">Sign In to View Your Timeline</h1>
          <p className="text-sm text-slate-400">
            Log in or create an account to generate and interact with your weighted daily study calendar.
          </p>
          <div className="flex justify-center gap-3">
            <Link to="/auth/login">
              <Button variant="glow">Login</Button>
            </Link>
            <Link to="/auth/create-acc">
              <Button variant="outline">Create Account</Button>
            </Link>
          </div>
        </Card>
      </div>
    )
  }

  if (!profile) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-14">
        <Card className="border-slate-800 bg-slate-900/80 p-6 text-center space-y-4">
          <h1 className="text-xl font-bold text-white">Profile Required</h1>
          <p className="text-sm text-slate-400">
            Complete your onboarding profile to generate your schedule.
          </p>
          <Link to="/auth/create-acc">
            <Button variant="glow">Complete Profile</Button>
          </Link>
        </Card>
      </div>
    )
  }

  const days = schedule?.days || []
  const visibleDays = showAllDays ? days : days.slice(0, 14)

  const handleCompleteDay = async (dayNumber) => {
    await completeDayAndTriggerTest(dayNumber)
    navigate("/materials/test")
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <Badge variant="purple">Schedule v{schedule?.version || 1}</Badge>
            <Badge variant="outline">
              {profile.daily_hours} hrs/day · {profile.days_remaining} days left
            </Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            Adaptive Study Timeline
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Mark sessions completed or click &ldquo;Complete Day &amp; Unlock Test&rdquo; on any day to run AI testing and recalculate Priority × Importance from the next day onwards.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsRecalibrateOpen(true)}
            disabled={isBusy || !schedule}
          >
            <RefreshCw className="w-3.5 h-3.5 mr-1.5" /> Recalibrate Hours
          </Button>
          <Button
            variant="glow"
            size="sm"
            disabled={isBusy}
            onClick={() => saveProfileAndSchedule(profile)}
          >
            <Calendar className="w-3.5 h-3.5 mr-1.5" /> Regenerate Full Plan
          </Button>
        </div>
      </div>

      {schedule?.feasibility && !schedule.feasibility.is_feasible && (
        <Card className="border-amber-500/30 bg-amber-950/25 p-4 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="text-xs sm:text-sm text-amber-200 space-y-1">
            <div className="font-semibold">
              Capacity Shortfall Detected ({schedule.feasibility.shortfall_hours?.toFixed(1)}h deficit)
            </div>
            <p className="text-amber-300/80">
              Your target syllabus requires {schedule.feasibility.total_required_hours?.toFixed(1)}h, while current budget allows {schedule.feasibility.total_available_hours?.toFixed(1)}h. High Importance × Priority concepts are prioritized first.
            </p>
          </div>
        </Card>
      )}

      {days.length === 0 ? (
        <Card className="border-slate-800 bg-slate-900/75 p-8 text-center space-y-3">
          <Calendar className="w-10 h-10 text-slate-600 mx-auto" />
          <h2 className="text-lg font-bold text-white">No Schedule Days Generated Yet</h2>
          <Button variant="glow" onClick={() => saveProfileAndSchedule(profile)} disabled={isBusy}>
            Generate Initial Schedule
          </Button>
        </Card>
      ) : (
        <div className="space-y-4">
          {visibleDays.map((day) => {
            const sessions = day.sessions || []
            const allDone = sessions.length > 0 && sessions.every((s) => s.completed)
            return (
              <Card
                key={day.day_number}
                className={`border-slate-800 ${
                  day.is_rest_day
                    ? "bg-slate-900/40"
                    : allDone
                    ? "bg-emerald-950/15 border-emerald-500/30"
                    : "bg-slate-900/75"
                }`}
              >
                <CardHeader className="pb-3">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant={allDone ? "success" : "purple"}>
                        Day {day.day_number}
                      </Badge>
                      <span className="text-sm font-semibold text-slate-200">
                        {day.date || `Study Day ${day.day_number}`}
                      </span>
                      {day.is_rest_day && <Badge variant="outline">Rest Day</Badge>}
                      {allDone && <Badge variant="success">Completed</Badge>}
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-mono text-slate-400">
                        {day.hours_allocated?.toFixed(1) || 0}h allocated
                      </span>
                      {!day.is_rest_day && sessions.length > 0 && (
                        <Button
                          size="sm"
                          variant={allDone ? "outline" : "glow"}
                          disabled={isBusy}
                          onClick={() => handleCompleteDay(day.day_number)}
                        >
                          <Sparkles className="w-3.5 h-3.5 mr-1.5" />
                          {isBusy ? "Preparing Test..." : "Complete Day & Unlock Test"}
                        </Button>
                      )}
                    </div>
                  </div>
                </CardHeader>

                {!day.is_rest_day && sessions.length > 0 && (
                  <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {sessions.map((s) => (
                      <div
                        key={s.session_id}
                        className={`p-3 rounded-xl border transition-colors flex items-start justify-between gap-3 ${
                          s.completed
                            ? "border-emerald-500/30 bg-emerald-950/20"
                            : "border-slate-800 bg-slate-950/70"
                        }`}
                      >
                        <button
                          type="button"
                          onClick={() => toggleSessionCompletion(s.session_id, !s.completed)}
                          className="flex items-start gap-2.5 text-left min-w-0 flex-1"
                        >
                          {s.completed ? (
                            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                          ) : (
                            <Circle className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
                          )}
                          <div className="min-w-0">
                            <div className="text-sm font-semibold text-white truncate">
                              {s.concept_name}
                            </div>
                            <div className="text-[11px] text-slate-400 truncate">
                              {s.subject_name} · {s.chapter_name}
                            </div>
                            <div className="flex flex-wrap gap-1.5 mt-1.5">
                              <Badge variant="outline" className="text-[10px]">
                                {s.task_type}
                              </Badge>
                              <Badge variant="default" className="text-[10px] font-mono">
                                <Clock className="w-2.5 h-2.5 mr-1" />
                                {s.allocated_hours?.toFixed(1)}h
                              </Badge>
                            </div>
                          </div>
                        </button>
                      </div>
                    ))}
                  </CardContent>
                )}
              </Card>
            )
          })}

          {days.length > 14 && (
            <div className="text-center pt-2">
              <Button
                variant="outline"
                onClick={() => setShowAllDays((v) => !v)}
              >
                {showAllDays
                  ? "Show First 14 Days"
                  : `Show All ${days.length} Scheduled Days`}
              </Button>
            </div>
          )}
        </div>
      )}

      {scheduleHistory.length > 0 && (
        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <History className="w-4 h-4 text-sky-400" /> Saved Schedule Revisions
            </CardTitle>
            <CardDescription>
              Every initial plan and post-test recalibration snapshot is saved automatically.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {scheduleHistory.map((h) => (
              <Badge key={h.id} variant={h.is_active ? "success" : "outline"}>
                v{h.version} · {h.triggering_event || "GENERATED"}
              </Badge>
            ))}
          </CardContent>
        </Card>
      )}

      <RecalibrateModal open={isRecalibrateOpen} onOpenChange={setIsRecalibrateOpen} />
    </div>
  )
}
