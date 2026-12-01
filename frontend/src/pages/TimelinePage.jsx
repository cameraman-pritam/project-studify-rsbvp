import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Slider } from "@/components/ui/slider"
import { Select } from "@/components/ui/select"
import { RecalibrateModal } from "@/components/common/RecalibrateModal"
import {
  Calendar,
  Clock,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  Filter,
  Zap,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  BookOpen
} from "lucide-react"

export default function TimelinePage() {
  const { timeline, regenerateTimeline, markTaskToggle, profile, updateProfile, simulateMissedDay } = useApp()
  const [selectedDuration, setSelectedDuration] = useState(profile.durationMonths || 12)
  const [dailyHours, setDailyHours] = useState(profile.dailyHoursTarget || 6)
  const [restDays, setRestDays] = useState(profile.offDaysPerWeek || 1)
  const [activeTab, setActiveTab] = useState("all")
  const [selectedSubject, setSelectedSubject] = useState("all")
  const [isRecalibrateOpen, setIsRecalibrateOpen] = useState(false)
  const [currentPage, setCurrentPage] = useState(1)
  const daysPerPage = 14

  const handleApplyConfig = () => {
    updateProfile({
      durationMonths: selectedDuration,
      dailyHoursTarget: dailyHours,
      offDaysPerWeek: restDays,
    })
    regenerateTimeline({
      durationMonths: selectedDuration,
      dailyHours: dailyHours,
      offDaysPerWeek: restDays,
    })
  }

  const allDays = timeline.timelineDays || []
  const filteredDays = allDays.filter((day) => {
    if (selectedSubject === "all") return true
    if (day.isRestDay) return true
    return day.tasks?.some((t) => t.subjectId?.toLowerCase().includes(selectedSubject.toLowerCase()))
  })

  const totalPages = Math.ceil(filteredDays.length / daysPerPage) || 1
  const displayedDays = filteredDays.slice((currentPage - 1) * daysPerPage, currentPage * daysPerPage)

  const completedDaysCount = allDays.filter((d) => d.status === "completed").length
  const totalHoursCompleted = allDays
    .flatMap((d) => d.tasks || [])
    .filter((t) => t.completed)
    .reduce((sum, t) => sum + (t.allocatedHours || 0), 0)

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-3xl font-extrabold text-white tracking-tight">
              Adaptive Study Timeline
            </h1>
            <Badge variant="glow">v{timeline.calibrationVersion || 1}.0</Badge>
          </div>
          <p className="text-sm text-slate-400 mt-1">
            Dynamic DAG-scheduled calendar for {profile.targetExam.toUpperCase()} • Daily hours: {profile.dailyHoursTarget}h
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsRecalibrateOpen(true)}
            className="gap-2 border-slate-700 bg-slate-900"
          >
            <RefreshCw className="w-4 h-4 text-emerald-400" />
            Recalibrate Unfinished Days
          </Button>

          <Button
            variant="secondary"
            size="sm"
            onClick={() => simulateMissedDay(3)}
            className="gap-1.5 text-xs text-amber-300 bg-amber-950/30 border border-amber-500/30 hover:bg-amber-950/50"
          >
            <AlertCircle className="w-3.5 h-3.5" />
            Simulate Skipped Day
          </Button>
        </div>
      </div>

      <Card className="border-slate-800 bg-slate-900/60 p-5">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 items-end">
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Timeline Scope:</label>
            <Select
              value={selectedDuration}
              onChange={(e) => setSelectedDuration(Number(e.target.value))}
            >
              <option value={1}>1 Month (Sprint / Crash Course)</option>
              <option value={3}>3 Months (Quarterly Mastery)</option>
              <option value={6}>6 Months (Semester Comprehensive)</option>
              <option value={12}>12 Months (Year-Round Complete)</option>
            </Select>
          </div>

          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-300">Daily Study Hours:</span>
              <span className="text-emerald-400 font-mono font-bold">{dailyHours}h / day</span>
            </div>
            <Slider
              min={2}
              max={12}
              step={1}
              value={dailyHours}
              onChange={(e) => setDailyHours(Number(e.target.value))}
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-300">Rest / Recovery Days:</label>
            <Select
              value={restDays}
              onChange={(e) => setRestDays(Number(e.target.value))}
            >
              <option value={0}>0 Days / Week (Intense)</option>
              <option value={1}>1 Day / Week (Recommended)</option>
              <option value={2}>2 Days / Week (Balanced)</option>
            </Select>
          </div>

          <div>
            <Button
              onClick={handleApplyConfig}
              className="w-full gap-2"
              variant="glow"
            >
              <Zap className="w-4 h-4 fill-slate-950" />
              Recompute Timeline
            </Button>
          </div>
        </div>
      </Card>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-slate-400" />
          <span className="text-xs font-semibold text-slate-300">Filter Subject:</span>
          <div className="flex gap-1">
            {["all", "physics", "chemistry", "math", "bio"].map((sub) => (
              <button
                key={sub}
                onClick={() => setSelectedSubject(sub)}
                className={`px-2.5 py-1 rounded-md text-xs font-medium capitalize transition-colors ${
                  selectedSubject === sub
                    ? "bg-emerald-600 text-white font-semibold"
                    : "text-slate-400 hover:text-white bg-slate-900 border border-slate-800"
                }`}
              >
                {sub}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span>
            Showing Page {currentPage} of {totalPages} ({filteredDays.length} Days Total)
          </span>
          <div className="flex gap-1 ml-2">
            <button
              disabled={currentPage <= 1}
              onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
              className="p-1.5 rounded-lg border border-slate-800 text-slate-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button
              disabled={currentPage >= totalPages}
              onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
              className="p-1.5 rounded-lg border border-slate-800 text-slate-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {displayedDays.map((day) => (
          <Card
            key={day.dayNumber}
            className={`border transition-all ${
              day.isRestDay
                ? "bg-slate-950/40 border-slate-800/50 opacity-80"
                : day.status === "active"
                ? "border-emerald-500/50 bg-slate-900/90 shadow-lg shadow-emerald-500/10"
                : day.recalibrated
                ? "border-amber-500/40 bg-slate-900/70"
                : "border-slate-800 bg-slate-900/50"
            }`}
          >
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-sm font-bold text-white">
                    Day {day.dayNumber}
                  </span>
                  <span className="text-[11px] text-slate-500 font-mono">
                    {day.date}
                  </span>
                </div>
                {day.isRestDay ? (
                  <Badge variant="secondary" className="text-[10px]">Rest & Review</Badge>
                ) : day.status === "active" ? (
                  <Badge variant="glow" className="text-[10px]">Today's Target</Badge>
                ) : day.recalibrated ? (
                  <Badge variant="warning" className="text-[10px]">Recalibrated</Badge>
                ) : (
                  <span className="text-xs text-slate-500 font-mono">{day.hoursAllocated}h Block</span>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {day.isRestDay ? (
                <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 text-center text-slate-400">
                  <p className="italic">{day.notes}</p>
                </div>
              ) : (
                day.tasks?.map((task) => (
                  <div
                    key={task.id}
                    className={`p-2.5 rounded-lg border transition-all ${
                      task.completed
                        ? "bg-emerald-950/20 border-emerald-500/30 text-slate-300"
                        : "bg-slate-950/60 border-slate-800/80 text-slate-200"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-start gap-2">
                        <button
                          onClick={() => markTaskToggle(day.dayNumber, task.id)}
                          className={`mt-0.5 h-4 w-4 rounded border flex items-center justify-center transition-colors cursor-pointer ${
                            task.completed
                              ? "bg-emerald-500 border-emerald-500 text-slate-950"
                              : "border-slate-600 hover:border-emerald-400 bg-slate-900"
                          }`}
                        >
                          {task.completed && <CheckCircle2 className="w-3.5 h-3.5 stroke-[3]" />}
                        </button>
                        <div>
                          <p
                            className={`font-semibold ${
                              task.completed ? "line-through text-slate-500" : "text-slate-100"
                            }`}
                          >
                            {task.chapterName}
                          </p>
                          <p className="text-[11px] text-slate-400">
                            {task.concept}
                          </p>
                        </div>
                      </div>
                      <span className="font-mono text-[11px] text-slate-400 shrink-0">
                        {task.allocatedHours}h
                      </span>
                    </div>

                    <div className="flex items-center gap-1.5 mt-2">
                      <Badge variant="outline" className="text-[9px] py-0 px-1.5">
                        {task.subjectName}
                      </Badge>
                      {task.recalibrated && (
                        <Badge variant="warning" className="text-[9px] py-0 px-1.5">
                          Remapped
                        </Badge>
                      )}
                      {task.isDiagnosticBooster && (
                        <Badge variant="glow" className="text-[9px] py-0 px-1.5">
                          Gap Booster
                        </Badge>
                      )}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      <RecalibrateModal
        open={isRecalibrateOpen}
        onOpenChange={setIsRecalibrateOpen}
      />
    </div>
  )
}
