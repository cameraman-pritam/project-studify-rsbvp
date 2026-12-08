import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  BrainCircuit,
  Clock,
  RefreshCw,
  BookCheck,
} from "lucide-react"

export default function AnalyticsPage() {
  const { knowledgeState, progressSummary, isLoading, isBusy, logStudySession, logRevision } =
    useApp()

  const [selectedConcept, setSelectedConcept] = useState("")
  const [studyHours, setStudyHours] = useState(1.0)
  const [postMastery, setPostMastery] = useState(0.75)
  const [retrievalScore, setRetrievalScore] = useState(0.85)
  const [actionMsg, setActionMsg] = useState(null)

  if (isLoading) {
    return <LoadingSpinner text="Loading Bayesian mastery & retention telemetry..." />
  }

  const activeConceptId = selectedConcept || knowledgeState?.[0]?.concept_id || ""

  const handleLogStudy = async (e) => {
    e.preventDefault()
    if (!activeConceptId) return
    setActionMsg(null)
    const res = await logStudySession({
      concept_id: activeConceptId,
      duration_hours: Number(studyHours),
      completed: true,
      self_reported_progress: 1.0,
      post_mastery: Number(postMastery),
      session_type: "learning",
    })
    setActionMsg(
      `Recorded ${studyHours}h study session. Learning rate k=${res.knowledge_state.learning_rate_k.toFixed(3)} (${
        res.knowledge_state.learning_rate_known ? "observed" : "provisional"
      }).`
    )
  }

  const handleLogRevision = async (e) => {
    e.preventDefault()
    if (!activeConceptId) return
    setActionMsg(null)
    const res = await logRevision({
      concept_id: activeConceptId,
      duration_hours: 0.5,
      retrieval_score: Number(retrievalScore),
    })
    setActionMsg(
      `Recorded revision retrieval (${Math.round(retrievalScore * 100)}%). Stability updated: ${res.stability_before.toFixed(
        1
      )}d -> ${res.stability_after.toFixed(1)}d.`
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6 sm:space-y-8">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Learning Progress & Concept Telemetry
          </h1>
          <Badge variant="glow">Beta Mastery + Learning Curve + Retention</Badge>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Concept-level Beta mastery M_i, uncertainty U_i, student-specific learning rate k_i, and exponential retention R_i(t).
        </p>
      </div>

      {/* Interactive Study & Revision Event Logging */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center gap-2 text-emerald-400">
            <Clock className="w-4 h-4" />
            <CardTitle className="text-base text-white">Record Completed Study Session</CardTitle>
          </div>
          <form onSubmit={handleLogStudy} className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
            <div className="sm:col-span-3 space-y-1 min-w-0">
              <label className="text-xs text-slate-300">Concept</label>
              <Select value={activeConceptId} onChange={(e) => setSelectedConcept(e.target.value)}>
                {(knowledgeState || []).map((c) => (
                  <option key={c.concept_id} value={c.concept_id}>
                    {c.concept_name.length > 52
                      ? `${c.concept_name.slice(0, 52)}...`
                      : c.concept_name}
                  </option>
                ))}
              </Select>
            </div>
            <div className="space-y-1">
              <label className="text-xs text-slate-300">Hours Spent</label>
              <Input
                type="number"
                min={0.25}
                max={12}
                step={0.25}
                value={studyHours}
                onChange={(e) => setStudyHours(e.target.value)}
              />
            </div>
            <div className="space-y-1">
              <label className="text-xs text-slate-300">Observed Mastery (0-1)</label>
              <Input
                type="number"
                min={0.05}
                max={0.99}
                step={0.05}
                value={postMastery}
                onChange={(e) => setPostMastery(e.target.value)}
              />
            </div>
            <Button type="submit" disabled={isBusy || !activeConceptId} className="min-h-[40px]">
              Log Study
            </Button>
          </form>
        </Card>

        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center gap-2 text-teal-400">
            <RefreshCw className="w-4 h-4" />
            <CardTitle className="text-base text-white">Record Revision Retrieval</CardTitle>
          </div>
          <form onSubmit={handleLogRevision} className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
            <div className="sm:col-span-2 space-y-1">
              <label className="text-xs text-slate-300">Retrieval Score (0.0 - 1.0)</label>
              <Input
                type="number"
                min={0}
                max={1}
                step={0.05}
                value={retrievalScore}
                onChange={(e) => setRetrievalScore(e.target.value)}
              />
            </div>
            <Button type="submit" variant="outline" disabled={isBusy || !activeConceptId} className="min-h-[40px]">
              Log Revision
            </Button>
          </form>
          {actionMsg && (
            <div className="p-2.5 rounded-lg bg-emerald-950/40 border border-emerald-500/40 text-xs text-emerald-300">
              {actionMsg}
            </div>
          )}
        </Card>
      </div>

      {/* Subject Progress Charts */}
      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
        <CardTitle className="text-base flex items-center gap-2">
          <BrainCircuit className="w-5 h-5 text-emerald-400" />
          Subject-Level Mastery & Workload
        </CardTitle>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(progressSummary?.subjects || []).map((sub) => {
            const pct = Math.round((sub.average_mastery || 0) * 100)
            return (
              <div key={sub.subject_id} className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2">
                <div className="flex justify-between text-xs gap-2">
                  <span className="font-semibold text-white truncate">{sub.subject_name}</span>
                  <span className="font-mono text-emerald-400 shrink-0">{pct}%</span>
                </div>
                <Progress value={pct} />
                <div className="flex justify-between text-[11px] text-slate-400 font-mono">
                  <span>{sub.mastered_count}/{sub.concept_count} mastered</span>
                  <span>±{Math.round(sub.average_uncertainty * 100)}% uncert</span>
                  <span>{sub.remaining_required_hours.toFixed(1)}h req</span>
                </div>
              </div>
            )
          })}
        </div>
      </Card>

      {/* Concept-Level Mastery, Uncertainty, Learning Rate, Retention */}
      <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-4">
        <CardHeader className="p-0">
          <CardTitle className="text-base">Concept-Level Mathematical State</CardTitle>
          <CardDescription>
            Showing {(knowledgeState || []).length} syllabus concepts in topological order
          </CardDescription>
        </CardHeader>
        <CardContent className="p-0 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {(knowledgeState || []).slice(0, 36).map((c) => {
            const mPct = Math.round(c.mastery * 100)
            const rPct = Math.round(c.retention * 100)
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
                  <Badge variant={mPct >= 80 ? "default" : mPct >= 50 ? "secondary" : "destructive"}>
                    {mPct}%
                  </Badge>
                </div>
                <Progress value={mPct} />
                <div className="grid grid-cols-2 gap-1 font-mono text-[11px] text-slate-400 pt-1">
                  <span>U=±{Math.round(c.uncertainty * 100)}%</span>
                  <span>I={c.academic_importance.toFixed(2)}</span>
                  <span>
                    k={c.learning_rate_k.toFixed(2)}
                    {!c.learning_rate_known && "*"}
                  </span>
                  <span>R={rPct}% (S={c.retention_stability_days.toFixed(0)}d)</span>
                  <span>Req={c.required_learning_hours.toFixed(1)}h</span>
                  <span>RevDue={c.revision_due_in_days.toFixed(1)}d</span>
                </div>
              </div>
            )
          })}
        </CardContent>
      </Card>

      {/* Recent Assessment & Revision Logs */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <CardTitle className="text-base flex items-center gap-2">
            <BookCheck className="w-4 h-4 text-emerald-400" />
            Assessment History
          </CardTitle>
          {(progressSummary?.recent_assessments || []).length === 0 ? (
            <p className="text-xs text-slate-400">No assessments recorded yet.</p>
          ) : (
            <div className="space-y-2 text-xs">
              {progressSummary.recent_assessments.map((a) => (
                <div
                  key={a.assessment_id}
                  className="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800 flex justify-between gap-2"
                >
                  <span className="text-slate-200 truncate">{a.concept_id}</span>
                  <span className="font-mono text-emerald-400 shrink-0">
                    {a.marks_obtained}/{a.max_marks}
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card className="border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <CardTitle className="text-base flex items-center gap-2">
            <RefreshCw className="w-4 h-4 text-teal-400" />
            Revision History
          </CardTitle>
          {(progressSummary?.recent_revisions || []).length === 0 ? (
            <p className="text-xs text-slate-400">No revision sessions recorded yet.</p>
          ) : (
            <div className="space-y-2 text-xs">
              {progressSummary.recent_revisions.map((r) => (
                <div
                  key={r.revision_id}
                  className="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800 flex justify-between gap-2"
                >
                  <span className="text-slate-200 truncate">{r.concept_id}</span>
                  <span className="font-mono text-teal-300 shrink-0">
                    q={Math.round(r.retrieval_score * 100)}% • S={r.stability_after.toFixed(1)}d
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}
