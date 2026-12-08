import React, { useState } from "react"
import { Link } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { RecalibrateModal } from "@/components/common/RecalibrateModal"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  CheckCircle2,
  Clock,
  Layers,
  ArrowRight,
  RefreshCw,
  AlertTriangle,
  BrainCircuit,
  Compass,
  BookOpen,
  Sparkles,
  Zap,
  ServerCrash,
} from "lucide-react"

export default function DashboardPage() {
  const {
    profile,
    schedule,
    progressSummary,
    knowledgeState,
    backendStatus,
    annStatus,
    isLoading,
    toggleSessionCompletion,
    refreshAll,
  } = useApp()
  const [isRecalibrateOpen, setIsRecalibrateOpen] = useState(false)

  if (isLoading) {
    return <LoadingSpinner text="Loading student schedule & mastery state from Crow C++..." />
  }

  if (!backendStatus.connected) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16">
        <Card className="border-rose-500/40 bg-slate-900/90 p-6 text-center space-y-4">
          <ServerCrash className="w-10 h-10 text-rose-400 mx-auto" />
          <h1 className="text-xl font-bold text-white">Crow C++ Backend Unavailable</h1>
          <p className="text-sm text-slate-400">
            Dashboard data comes directly from the C++ scheduling engine and SQLite store at{" "}
            <code className="text-rose-300">http://127.0.0.1:8080</code>.
          </p>
          <Button onClick={() => refreshAll()} variant="glow" className="gap-2">
            <RefreshCw className="w-4 h-4" />
            Reconnect to Backend
          </Button>
        </Card>
      </div>
    )
  }

  const days = schedule?.days || []
  const activeDay = days.find((d) => !d.is_rest_day && d.sessions?.length > 0) || days[0]
  const todaySessions = activeDay?.sessions || []
  const completedCount = todaySessions.filter((s) => s.completed).length
  const todayProgress =
    todaySessions.length > 0 ? Math.round((completedCount / todaySessions.length) * 100) : 0

  const upcomingSessions = days
    .flatMap((d) => (d.sessions || []).map((s) => ({ ...s, day_number: d.day_number })))
    .filter((s) => !s.completed)
    .slice(0, 6)

  const priorityConcepts = [...(knowledgeState || [])]
    .sort((a, b) => (b.learning_priority + b.revision_priority) - (a.learning_priority + a.revision_priority))
    .slice(0, 5)

  const overallMasteryPct = Math.round((progressSummary?.overall_mastery || 0) * 100)
  const feasibilityPct = Math.round((schedule?.feasibility?.feasibility_ratio ?? 1) * 100)

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6 sm:space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-5 sm:p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900/90 to-emerald-950/40 border border-slate-800 shadow-xl">
        <div className="space-y-1.5 min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl sm:text-3xl font-extrabold text-white tracking-tight break-words">
              Welcome, {profile?.name}
            </h1>
            <Badge variant="glow" className="font-mono text-[11px]">
              {(profile?.target_syllabus_id || "jee").toUpperCase()}
            </Badge>
          </div>
          <p className="text-xs sm:text-sm text-slate-400">
            Schedule v{schedule?.version || 1} • {schedule?.days?.length || 0} Planning Days •{" "}
            {profile?.availability?.default_daily_hours || 6}h/day Target
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsRecalibrateOpen(true)}
            className="gap-2 border-slate-700 bg-slate-900 min-h-[40px]"
          >
            <RefreshCw className="w-4 h-4 text-emerald-400" />
            Recalculate Schedule
          </Button>

          <Link to="/practice">
            <Button size="sm" variant="glow" className="gap-2 min-h-[40px]">
              <Layers className="w-4 h-4 fill-slate-950" />
              Answer Evaluator
            </Button>
          </Link>
        </div>
      </div>

      {schedule?.feasibility && !schedule.feasibility.is_feasible && (
        <div className="p-4 rounded-xl bg-amber-950/30 border border-amber-500/40 flex items-start gap-3 text-xs sm:text-sm text-amber-200">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div>
            <strong className="text-amber-300">Workload Shortfall Detected: </strong>
            {schedule.feasibility.summary}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Overall Mastery</span>
              <BrainCircuit className="w-4 h-4 text-emerald-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-white">
              {overallMasteryPct}%
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-1.5">
            <Progress value={overallMasteryPct} />
            <p className="text-xs text-slate-400">
              Avg Uncertainty: ±{Math.round((progressSummary?.overall_uncertainty || 0) * 100)}%
            </p>
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">
                Day {activeDay?.day_number || 1} Sessions
              </span>
              <Clock className="w-4 h-4 text-emerald-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-white">
              {activeDay?.hours_allocated?.toFixed(1) || 0}h / {activeDay?.capacity_hours?.toFixed(1) || 0}h
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between text-xs text-slate-400 mb-1.5">
              <span>{completedCount}/{todaySessions.length} completed</span>
              <span className="font-semibold text-emerald-400">{todayProgress}%</span>
            </div>
            <Progress value={todayProgress} />
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Workload Feasibility</span>
              <Zap className="w-4 h-4 text-teal-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-teal-300">
              {feasibilityPct}%
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-slate-400">
            Req: {schedule?.feasibility?.total_required_hours?.toFixed(1) || 0}h • Avail:{" "}
            {schedule?.feasibility?.total_available_hours?.toFixed(1) || 0}h
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">LibTorch ANN Status</span>
              <Sparkles className="w-4 h-4 text-emerald-400" />
            </div>
            <CardTitle className="text-lg font-bold font-mono text-white truncate">
              {annStatus?.ready ? "Ready" : "Not Loaded"}
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs text-slate-400 truncate">
            {annStatus?.ready ? annStatus.model_version : "Run studify-train"}
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Compass className="w-5 h-5 text-emerald-400" />
                    Current Day Sessions (Day {activeDay?.day_number || 1})
                  </CardTitle>
                  <CardDescription>{activeDay?.date}</CardDescription>
                </div>
                <Badge variant={todayProgress === 100 ? "default" : "secondary"}>
                  {completedCount}/{todaySessions.length} Completed
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {todaySessions.length === 0 ? (
                <div className="p-6 text-center text-slate-400 text-sm">
                  No study sessions scheduled for this day.
                </div>
              ) : (
                todaySessions.map((sess) => (
                  <div
                    key={sess.session_id}
                    className={`flex items-start justify-between gap-3 p-3.5 rounded-xl border transition-all ${
                      sess.completed
                        ? "bg-emerald-950/20 border-emerald-500/30 text-slate-300"
                        : "bg-slate-950/70 border-slate-800 text-slate-200"
                    }`}
                  >
                    <div className="flex items-start gap-3 min-w-0">
                      <button
                        onClick={() => toggleSessionCompletion(sess.session_id, !sess.completed)}
                        aria-label={`Toggle ${sess.concept_name}`}
                        className={`mt-0.5 h-6 w-6 rounded-md border flex items-center justify-center shrink-0 cursor-pointer ${
                          sess.completed
                            ? "bg-emerald-500 border-emerald-500 text-slate-950"
                            : "border-slate-600 hover:border-emerald-400 bg-slate-900"
                        }`}
                      >
                        {sess.completed && <CheckCircle2 className="w-4 h-4 stroke-[3]" />}
                      </button>
                      <div className="space-y-1 min-w-0">
                        <div className="flex flex-wrap items-center gap-1.5">
                          <span
                            className={`text-sm font-semibold break-words ${
                              sess.completed ? "line-through text-slate-400" : "text-white"
                            }`}
                          >
                            {sess.concept_name}
                          </span>
                          <Badge variant="outline" className="text-[10px] py-0">
                            {sess.type}
                          </Badge>
                        </div>
                        <p className="text-xs text-slate-400 truncate">
                          {sess.subject_name} • {sess.chapter_name}
                        </p>
                      </div>
                    </div>
                    <span className="text-xs font-mono font-semibold text-slate-300 shrink-0">
                      {sess.allocated_hours}h
                    </span>
                  </div>
                ))
              )}
            </CardContent>
            <CardFooter className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-4">
              <span className="text-xs text-slate-400">
                Persisted in SQLite via Crow C++ API
              </span>
              <Link to="/timeline">
                <Button variant="ghost" size="sm" className="gap-1 text-emerald-400">
                  Manage Full Schedule <ArrowRight className="w-3.5 h-3.5" />
                </Button>
              </Link>
            </CardFooter>
          </Card>

          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base">Subject Progress Breakdown</CardTitle>
              <CardDescription>
                Aggregated from concept-level Beta mastery estimates
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {(progressSummary?.subjects || []).map((sub) => {
                const pct = Math.round((sub.average_mastery || 0) * 100)
                return (
                  <div key={sub.subject_id} className="space-y-1">
                    <div className="flex items-center justify-between text-xs gap-2">
                      <span className="font-medium text-slate-200 truncate">{sub.subject_name}</span>
                      <span className="font-mono text-emerald-400 shrink-0">
                        {pct}% ({sub.mastered_count}/{sub.concept_count} mastered •{" "}
                        {sub.remaining_required_hours.toFixed(1)}h left)
                      </span>
                    </div>
                    <Progress value={pct} />
                  </div>
                )
              })}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base">Highest-Priority Concepts</CardTitle>
              <CardDescription>Ranked by P_learn + P_revision</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {priorityConcepts.map((c) => (
                <div
                  key={c.concept_id}
                  className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 text-xs space-y-1"
                >
                  <div className="flex justify-between gap-2">
                    <span className="font-semibold text-slate-100 line-clamp-2">{c.concept_name}</span>
                    <span className="font-mono text-amber-400 shrink-0">
                      {Math.round(c.mastery * 100)}%
                    </span>
                  </div>
                  <div className="flex justify-between text-[11px] text-slate-400 font-mono">
                    <span>I={c.academic_importance.toFixed(2)}</span>
                    <span>U=±{Math.round(c.uncertainty * 100)}%</span>
                    <span>Req={c.required_learning_hours.toFixed(1)}h</span>
                  </div>
                </div>
              ))}
            </CardContent>
            <CardFooter>
              <Link to="/analytics" className="w-full">
                <Button variant="outline" size="sm" className="w-full">
                  Inspect All Concept States
                </Button>
              </Link>
            </CardFooter>
          </Card>

          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-emerald-400" />
                Upcoming Tasks
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {upcomingSessions.length === 0 ? (
                <p className="text-slate-400">All scheduled tasks completed.</p>
              ) : (
                upcomingSessions.map((u) => (
                  <div
                    key={u.session_id}
                    className="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800 flex items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <p className="text-slate-200 font-medium truncate">{u.concept_name}</p>
                      <p className="text-[11px] text-slate-400 font-mono">
                        Day {u.day_number} • {u.type}
                      </p>
                    </div>
                    <span className="font-mono text-emerald-400 shrink-0">
                      {u.allocated_hours}h
                    </span>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      <RecalibrateModal open={isRecalibrateOpen} onOpenChange={setIsRecalibrateOpen} />
    </div>
  )
}
