import React from "react"
import { useApp } from "@/context/AppContext"
import { DashboardSubNav } from "@/components/dashboard/DashboardSubNav"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { BarChart3, ClipboardList } from "lucide-react"

export default function StatsPage() {
  const { conceptStates, studyTests, schedule } = useApp()

  const completedTests = (studyTests || []).filter((t) => t.status === "completed")

  const bySubject = new Map()
  for (const c of conceptStates || []) {
    const key = c.subject_name || "General"
    if (!bySubject.has(key)) {
      bySubject.set(key, { name: key, sumM: 0, count: 0, done: 0 })
    }
    const g = bySubject.get(key)
    g.sumM += c.mastery ?? 0.5
    g.count += 1
    if ((c.mastery ?? 0) >= 0.75) g.done += 1
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <DashboardSubNav />

      <div>
        <div className="flex flex-wrap items-center gap-2">
          <BarChart3 className="w-6 h-6 text-emerald-400" />
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Learning Stats & Diagnostic Reports
          </h1>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Importance, Priority, Combined Score, Mastery, Confidence, and Test Performance.
        </p>
      </div>

      {/* Subject Aggregates */}
      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
        <CardTitle className="text-base">Subject Mastery Breakdown</CardTitle>
        {bySubject.size === 0 ? (
          <p className="text-xs text-slate-400">Generate a schedule first to populate subject stats.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Array.from(bySubject.values()).map((sub) => {
              const pct = Math.round((sub.sumM / Math.max(1, sub.count)) * 100)
              return (
                <div key={sub.name} className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2 text-xs">
                  <div className="flex justify-between gap-2">
                    <span className="font-semibold text-white truncate">{sub.name}</span>
                    <span className="font-mono text-emerald-400 shrink-0">
                      {pct}% ({sub.done}/{sub.count} strong)
                    </span>
                  </div>
                  <Progress value={pct} />
                </div>
              )
            })}
          </div>
        )}
      </Card>

      {/* Concept Table / Cards */}
      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
        <CardHeader className="p-0">
          <CardTitle className="text-base">Concept Importance, Priority & Mastery Normalization</CardTitle>
          <CardDescription>
            Showing {conceptStates.length} concepts for {schedule?.syllabus_id || "active syllabus"}
          </CardDescription>
        </CardHeader>
        <CardContent className="p-0 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {conceptStates.slice(0, 45).map((c) => {
            const mPct = Math.round((c.mastery ?? 0.5) * 100)
            const normPct = Math.round((c.normalized_priority_importance ?? 0.5) * 100)
            return (
              <div
                key={c.concept_id}
                className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2 text-xs"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="font-semibold text-slate-100 line-clamp-2">{c.concept_name}</p>
                    <p className="text-[11px] text-slate-500 truncate">{c.subject_name}</p>
                  </div>
                  <Badge variant={mPct >= 75 ? "default" : mPct >= 50 ? "secondary" : "destructive"}>
                    M {mPct}%
                  </Badge>
                </div>
                <Progress value={mPct} />
                <div className="grid grid-cols-2 gap-1 font-mono text-[11px] text-slate-400">
                  <span>I={(c.academic_importance ?? 0.5).toFixed(2)}</span>
                  <span>P={(c.learning_priority ?? 0).toFixed(2)}</span>
                  <span>Norm={normPct}%</span>
                  <span>U=±{Math.round((c.uncertainty ?? 0.28) * 100)}%</span>
                  <span>k={(c.learning_rate_k ?? 0.18).toFixed(2)}{!c.learning_rate_known && "*"}</span>
                  <span>R={Math.round((c.current_retention ?? 1) * 100)}%</span>
                </div>
              </div>
            )
          })}
        </CardContent>
      </Card>

      {/* Completed Tests & Lagging Areas */}
      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-3">
        <CardTitle className="text-base flex items-center gap-2">
          <ClipboardList className="w-4 h-4 text-emerald-400" />
          Completed Test Reports
        </CardTitle>
        {completedTests.length === 0 ? (
          <p className="text-xs text-slate-400">No completed tests yet.</p>
        ) : (
          <div className="space-y-3 text-xs">
            {completedTests.map((t) => (
              <div
                key={t.id}
                className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-1.5"
              >
                <div className="flex flex-wrap justify-between gap-2">
                  <span className="font-semibold text-white">Day {t.day_number} Diagnostic Test</span>
                  <Badge variant={(t.overall_score ?? 0) >= 0.6 ? "default" : "warning"}>
                    Score: {Math.round((t.overall_score ?? 0) * 100)}%
                  </Badge>
                </div>
                {t.lagging_concepts?.length > 0 && (
                  <p className="text-amber-300">
                    Lagging concepts: {t.lagging_concepts.join(", ")}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
