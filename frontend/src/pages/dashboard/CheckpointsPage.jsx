import React from "react"
import { useApp } from "@/context/AppContext"
import { DashboardSubNav } from "@/components/dashboard/DashboardSubNav"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { CheckCircle2, Circle, CheckSquare } from "lucide-react"

export default function CheckpointsPage() {
  const { conceptStates, schedule } = useApp()

  const done = conceptStates.filter(
    (c) => c.first_pass_completed || (c.mastery ?? 0) >= 0.6
  )
  const remaining = conceptStates.filter(
    (c) => !(c.first_pass_completed || (c.mastery ?? 0) >= 0.6)
  )

  const pct =
    conceptStates.length > 0
      ? Math.round((done.length / conceptStates.length) * 100)
      : 0

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <DashboardSubNav />

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <CheckSquare className="w-6 h-6 text-emerald-400" />
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Syllabus Checkpoints
            </h1>
          </div>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Tracks concepts from {schedule?.syllabus_id || "your syllabus"} that are completed/mastered versus remaining.
          </p>
        </div>
        <Badge variant="glow" className="font-mono text-xs w-fit">
          {done.length} / {conceptStates.length} Done ({pct}%)
        </Badge>
      </div>

      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-2">
        <div className="flex justify-between text-xs text-slate-300">
          <span>Overall Syllabus Checkpoint Progress</span>
          <span className="font-mono text-emerald-400">{pct}%</span>
        </div>
        <Progress value={pct} />
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="border-emerald-500/30 bg-slate-900/70 p-5 space-y-3">
          <h2 className="text-base font-bold text-emerald-300 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" />
            Completed / Passed Checkpoints ({done.length})
          </h2>
          {done.length === 0 ? (
            <p className="text-xs text-slate-400">
              No syllabus checkpoints passed yet. Complete study days and score &ge; 60% on tests to clear checkpoints.
            </p>
          ) : (
            <div className="space-y-2 max-h-[520px] overflow-y-auto pr-1">
              {done.map((c) => (
                <div
                  key={c.concept_id}
                  className="p-3 rounded-lg bg-emerald-950/20 border border-emerald-500/30 text-xs flex items-center justify-between gap-2"
                >
                  <div className="min-w-0">
                    <p className="font-semibold text-white truncate">{c.concept_name}</p>
                    <p className="text-[11px] text-slate-400 truncate">
                      {c.subject_name} • {c.chapter_name}
                    </p>
                  </div>
                  <Badge variant="default" className="font-mono shrink-0">
                    {Math.round((c.mastery ?? 0) * 100)}%
                  </Badge>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <h2 className="text-base font-bold text-slate-200 flex items-center gap-2">
            <Circle className="w-4 h-4 text-slate-400" />
            Remaining Checkpoints ({remaining.length})
          </h2>
          <div className="space-y-2 max-h-[520px] overflow-y-auto pr-1">
            {remaining.map((c) => (
              <div
                key={c.concept_id}
                className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 text-xs flex items-center justify-between gap-2"
              >
                <div className="min-w-0">
                  <p className="font-semibold text-slate-200 truncate">{c.concept_name}</p>
                  <p className="text-[11px] text-slate-500 truncate">
                    {c.subject_name} • {c.chapter_name}
                  </p>
                </div>
                <Badge variant="outline" className="font-mono shrink-0">
                  Norm {Math.round((c.normalized_priority_importance ?? 0.5) * 100)}%
                </Badge>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  )
}
