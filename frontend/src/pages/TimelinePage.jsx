import React, { useState, useEffect } from "react"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Slider } from "@/components/ui/slider"
import { Select } from "@/components/ui/select"
import { RecalibrateModal } from "@/components/common/RecalibrateModal"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  CheckCircle2,
  RefreshCw,
  Filter,
  Zap,
  ChevronLeft,
  ChevronRight,
  AlertTriangle,
  History,
  ShieldCheck,
} from "lucide-react"

export default function TimelinePage() {
  const {
    profile,
    syllabi,
    schedule,
    scheduleHistory,
    isLoading,
    isBusy,
    generateSchedule,
    recalculateSchedule,
    toggleSessionCompletion,
  } = useApp()

  const [selectedSyllabus, setSelectedSyllabus] = useState(profile?.target_syllabus_id || "jee")
  const [planningDays, setPlanningDays] = useState(profile?.availability?.planning_days || 30)
  const [dailyHours, setDailyHours] = useState(profile?.availability?.default_daily_hours || 6)
  const [offDays, setOffDays] = useState(profile?.availability?.off_days_per_week ?? 1)
  const [maxSessionHours, setMaxSessionHours] = useState(profile?.availability?.max_session_hours || 2.0)
  const [selectedSubject, setSelectedSubject] = useState("all")
  const [isRecalibrateOpen, setIsRecalibrateOpen] = useState(false)
  const [currentPage, setCurrentPage] = useState(1)
  const daysPerPage = 12

  useEffect(() => {
    if (profile?.target_syllabus_id) setSelectedSyllabus(profile.target_syllabus_id)
    if (profile?.availability?.planning_days) setPlanningDays(profile.availability.planning_days)
    if (profile?.availability?.default_daily_hours) setDailyHours(profile.availability.default_daily_hours)
    if (profile?.availability?.off_days_per_week !== undefined) setOffDays(profile.availability.off_days_per_week)
    if (profile?.availability?.max_session_hours) setMaxSessionHours(profile.availability.max_session_hours)
  }, [profile])

  if (isLoading) {
    return <LoadingSpinner text="Loading mathematical schedule from Crow C++..." />
  }

  const handleGenerate = async () => {
    setCurrentPage(1)
    await generateSchedule({
      syllabus_id: selectedSyllabus,
      availability: {
        ...(profile?.availability || {}),
        planning_days: Number(planningDays),
        default_daily_hours: Number(dailyHours),
        off_days_per_week: Number(offDays),
        max_session_hours: Number(maxSessionHours),
      },
    })
  }

  const allDays = schedule?.days || []
  const subjectNames = Array.from(
    new Set(
      allDays.flatMap((d) => (d.sessions || []).map((s) => s.subject_name)).filter(Boolean)
    )
  )

  const filteredDays = allDays.filter((day) => {
    if (selectedSubject === "all") return true
    if (day.is_rest_day) return true
    return day.sessions?.some((s) => s.subject_name === selectedSubject)
  })

  const totalPages = Math.max(1, Math.ceil(filteredDays.length / daysPerPage))
  const safePage = Math.min(currentPage, totalPages)
  const displayedDays = filteredDays.slice((safePage - 1) * daysPerPage, safePage * daysPerPage)

  const feas = schedule?.feasibility
  const obj = schedule?.objective

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Schedule Generator & Management
            </h1>
            {schedule && <Badge variant="glow">v{schedule.version}</Badge>}
          </div>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Two-stage C++ greedy marginal-benefit + local optimization engine for{" "}
            <span className="text-emerald-400 font-mono">{schedule?.syllabus_id || selectedSyllabus}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={isBusy}
            onClick={() => setIsRecalibrateOpen(true)}
            className="gap-2 border-slate-700 bg-slate-900 min-h-[40px]"
          >
            <RefreshCw className={`w-4 h-4 text-emerald-400 ${isBusy ? "animate-spin" : ""}`} />
            Recalculate Future
          </Button>
          <Button
            variant="secondary"
            size="sm"
            disabled={isBusy}
            onClick={() =>
              recalculateSchedule({ current_day_index: 1, triggering_event: "DAILY_RECONCILIATION" })
            }
            className="min-h-[40px]"
          >
            Reconcile From Day 2
          </Button>
        </div>
      </div>

      {/* Schedule Generator Configuration */}
      <Card className="border-slate-800 bg-slate-900/60 p-4 sm:p-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Target Syllabus</label>
            <Select
              value={selectedSyllabus}
              onChange={(e) => setSelectedSyllabus(e.target.value)}
            >
              {syllabi.length > 0 ? (
                syllabi.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} ({s.concept_count} concepts)
                  </option>
                ))
              ) : (
                <option value="jee">JEE (Main & Advanced)</option>
              )}
            </Select>
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Horizon:</span>
              <span className="text-emerald-400 font-mono">{planningDays} days</span>
            </div>
            <Slider
              min={7}
              max={90}
              step={1}
              value={planningDays}
              onChange={(e) => setPlanningDays(Number(e.target.value))}
            />
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Daily Budget:</span>
              <span className="text-emerald-400 font-mono">{dailyHours}h / day</span>
            </div>
            <Slider
              min={1}
              max={12}
              step={0.5}
              value={dailyHours}
              onChange={(e) => setDailyHours(Number(e.target.value))}
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Rest Days / Week</label>
            <Select value={offDays} onChange={(e) => setOffDays(Number(e.target.value))}>
              <option value={0}>0 Rest Days</option>
              <option value={1}>1 Rest Day</option>
              <option value={2}>2 Rest Days</option>
            </Select>
          </div>

          <Button
            onClick={handleGenerate}
            disabled={isBusy}
            className="w-full gap-2 min-h-[40px]"
            variant="glow"
          >
            <Zap className="w-4 h-4 fill-slate-950" />
            {isBusy ? "Optimizing..." : "Generate Schedule"}
          </Button>
        </div>
      </Card>

      {/* Feasibility, Shortfall & Objective Summary */}
      {feas && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card
            className={`p-4 border ${
              feas.is_feasible
                ? "border-emerald-500/30 bg-emerald-950/15"
                : "border-amber-500/40 bg-amber-950/20"
            }`}
          >
            <div className="flex items-center gap-2 text-xs font-semibold mb-1">
              {feas.is_feasible ? (
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-4 h-4 text-amber-400" />
              )}
              <span className={feas.is_feasible ? "text-emerald-300" : "text-amber-300"}>
                Feasibility: {Math.round(feas.feasibility_ratio * 100)}%
              </span>
            </div>
            <p className="text-xs text-slate-300">{feas.summary}</p>
          </Card>

          <Card className="p-4 border border-slate-800 bg-slate-900/60 text-xs space-y-1 font-mono">
            <div className="flex justify-between">
              <span className="text-slate-400">Required (Learn + Rev):</span>
              <span className="text-slate-100">
                {feas.required_learning_hours.toFixed(1)}h + {feas.required_revision_hours.toFixed(1)}h
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Available / Allocated:</span>
              <span className="text-emerald-400">
                {feas.total_available_hours.toFixed(1)}h / {feas.allocated_hours.toFixed(1)}h
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Workload Shortfall:</span>
              <span className={feas.shortfall_hours > 0 ? "text-amber-400" : "text-emerald-400"}>
                {feas.shortfall_hours.toFixed(1)}h
              </span>
            </div>
          </Card>

          <Card className="p-4 border border-slate-800 bg-slate-900/60 text-xs space-y-1 font-mono">
            <div className="flex justify-between">
              <span className="text-slate-400">Objective J:</span>
              <span className="text-emerald-400">{obj?.total_score?.toFixed(3)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Hard Constraints:</span>
              <span className={schedule?.validation?.valid ? "text-emerald-400" : "text-rose-400"}>
                {schedule?.validation?.valid ? "ALL SATISFIED" : "VIOLATIONS"}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Local Opt Moves:</span>
              <span className="text-slate-200">{obj?.local_opt_improvements ?? 0}</span>
            </div>
          </Card>
        </div>
      )}

      {/* Filter & Pagination */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-2 border-b border-slate-800">
        <div className="flex flex-wrap items-center gap-2">
          <Filter className="w-4 h-4 text-slate-400 shrink-0" />
          <button
            onClick={() => {
              setSelectedSubject("all")
              setCurrentPage(1)
            }}
            className={`px-2.5 py-1.5 rounded-md text-xs font-medium cursor-pointer ${
              selectedSubject === "all"
                ? "bg-emerald-600 text-white"
                : "text-slate-400 bg-slate-900 border border-slate-800"
            }`}
          >
            All Subjects
          </button>
          {subjectNames.map((sub) => (
            <button
              key={sub}
              onClick={() => {
                setSelectedSubject(sub)
                setCurrentPage(1)
              }}
              className={`px-2.5 py-1.5 rounded-md text-xs font-medium cursor-pointer ${
                selectedSubject === sub
                  ? "bg-emerald-600 text-white"
                  : "text-slate-400 bg-slate-900 border border-slate-800"
              }`}
            >
              {sub}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-400 shrink-0">
          <span>
            Page {safePage} / {totalPages} ({filteredDays.length} days)
          </span>
          <button
            disabled={safePage <= 1}
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            aria-label="Previous page"
            className="p-2 rounded-lg border border-slate-800 text-slate-300 disabled:opacity-30 cursor-pointer"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            disabled={safePage >= totalPages}
            onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
            aria-label="Next page"
            className="p-2 rounded-lg border border-slate-800 text-slate-300 disabled:opacity-30 cursor-pointer"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Day Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {displayedDays.map((day) => (
          <Card
            key={day.day_number}
            className={`border ${
              day.is_rest_day
                ? "bg-slate-950/40 border-slate-800/50 opacity-80"
                : "border-slate-800 bg-slate-900/60"
            }`}
          >
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="font-mono text-sm font-bold text-white">Day {day.day_number}</span>
                  <span className="text-[11px] text-slate-500 font-mono truncate">{day.date}</span>
                </div>
                {day.is_rest_day ? (
                  <Badge variant="secondary" className="text-[10px]">Rest Day</Badge>
                ) : (
                  <span className="text-xs text-emerald-400 font-mono shrink-0">
                    {day.hours_allocated.toFixed(1)}h / {day.capacity_hours.toFixed(1)}h
                  </span>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
              {day.is_rest_day ? (
                <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 text-center text-slate-400">
                  Scheduled rest & recovery day.
                </div>
              ) : (day.sessions || []).length === 0 ? (
                <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 text-center text-slate-400">
                  No tasks assigned to this day.
                </div>
              ) : (
                day.sessions.map((sess) => (
                  <div
                    key={sess.session_id}
                    className={`p-3 rounded-lg border ${
                      sess.completed
                        ? "bg-emerald-950/20 border-emerald-500/30"
                        : "bg-slate-950/60 border-slate-800"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-start gap-2 min-w-0">
                        <button
                          onClick={() => toggleSessionCompletion(sess.session_id, !sess.completed)}
                          aria-label={`Complete ${sess.concept_name}`}
                          className={`mt-0.5 h-5 w-5 rounded border flex items-center justify-center shrink-0 cursor-pointer ${
                            sess.completed
                              ? "bg-emerald-500 border-emerald-500 text-slate-950"
                              : "border-slate-600 bg-slate-900"
                          }`}
                        >
                          {sess.completed && <CheckCircle2 className="w-3.5 h-3.5 stroke-[3]" />}
                        </button>
                        <div className="min-w-0">
                          <p
                            className={`font-semibold break-words ${
                              sess.completed ? "line-through text-slate-500" : "text-slate-100"
                            }`}
                          >
                            {sess.concept_name}
                          </p>
                          <p className="text-[11px] text-slate-400 truncate">
                            {sess.subject_name} • {sess.chapter_name}
                          </p>
                        </div>
                      </div>
                      <span className="font-mono text-[11px] text-slate-300 shrink-0">
                        {sess.allocated_hours}h
                      </span>
                    </div>
                    <div className="flex flex-wrap items-center gap-1.5 mt-2">
                      <Badge variant="outline" className="text-[9px] py-0 px-1.5">
                        {sess.type}
                      </Badge>
                      {sess.recalibrated && (
                        <Badge variant="warning" className="text-[9px] py-0 px-1.5">
                          Recalculated
                        </Badge>
                      )}
                      {sess.rationale && (
                        <span className="text-[10px] text-slate-500 truncate max-w-full">
                          {sess.rationale}
                        </span>
                      )}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Schedule Version History */}
      {scheduleHistory.length > 0 && (
        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <div className="flex items-center gap-2 text-emerald-400">
            <History className="w-4 h-4" />
            <CardTitle className="text-base text-white">Schedule Version History</CardTitle>
          </div>
          <div className="space-y-2 text-xs">
            {scheduleHistory.slice(0, 6).map((v) => (
              <div
                key={v.schedule_id}
                className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2"
              >
                <div className="space-y-0.5 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant="outline" className="font-mono text-[10px]">
                      v{v.version}
                    </Badge>
                    <span className="font-semibold text-slate-200">{v.triggering_event}</span>
                    <span className="text-slate-500 font-mono text-[11px]">{v.created_at}</span>
                  </div>
                  <p className="text-slate-400">{v.diff?.explanation}</p>
                </div>
                <span className="font-mono text-emerald-400 shrink-0">
                  {v.allocated_hours?.toFixed(1)}h allocated
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}

      <RecalibrateModal open={isRecalibrateOpen} onOpenChange={setIsRecalibrateOpen} />
    </div>
  )
}
