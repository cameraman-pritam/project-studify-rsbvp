import React, { useState } from "react"
import { Link } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  ClipboardCheck,
  BrainCircuit,
  AlertTriangle,
  ArrowRight,
  Lock,
  Sparkles,
  LogIn,
} from "lucide-react"

export default function TestPage() {
  const {
    firebaseUser,
    availableTests,
    submitTestAndRecalibrate,
    annStatus,
    isLoading,
    isBusy,
  } = useApp()

  const [selectedTestId, setSelectedTestId] = useState(null)
  const [answers, setAnswers] = useState({})
  const [submissionResult, setSubmissionResult] = useState(null)
  const [localError, setLocalError] = useState("")

  if (isLoading) {
    return <LoadingSpinner text="Checking unlocked tests..." />
  }

  if (!firebaseUser) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-14">
        <Card className="border-slate-800 bg-slate-900/80 p-6 text-center space-y-4">
          <LogIn className="w-10 h-10 text-emerald-400 mx-auto" />
          <h1 className="text-xl font-bold text-white">Sign In to Access Tests</h1>
          <p className="text-sm text-slate-400">
            Tests unlock after completing a scheduled study day and are graded automatically.
          </p>
          <Link to="/auth/login">
            <Button variant="glow">Login</Button>
          </Link>
        </Card>
      </div>
    )
  }

  // After finishing a test, display the evaluation & updated Importance/Priority recalibration report
  if (submissionResult) {
    const { completedTest, recal } = submissionResult
    const pct = Math.round((completedTest.overall_score || 0) * 100)
    const lagging = completedTest.lagging_concepts || []
    const topUpdated = [...(recal.concept_analyses || [])]
      .sort(
        (a, b) =>
          (b.normalized_priority_importance || 0) - (a.normalized_priority_importance || 0)
      )
      .slice(0, 6)

    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-6">
        <Card className="border-emerald-500/30 bg-emerald-950/20">
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <Badge variant="success" className="mb-2">
                  Test Graded & Schedule Recalculated (v{recal.version})
                </Badge>
                <CardTitle className="text-2xl">
                  Day {completedTest.day_number} Diagnostic Evaluation
                </CardTitle>
                <CardDescription className="text-slate-300 mt-1">
                  Your answers were evaluated and concept Importance &amp; Priority were recalibrated to regenerate your schedule from Day{" "}
                  {(Number(completedTest.day_number) || 1) + 1} onwards.
                </CardDescription>
              </div>
              <div className="text-left sm:text-right">
                <div className="text-3xl font-bold font-mono text-emerald-400">{pct}%</div>
                <div className="text-xs text-slate-400">Overall Score</div>
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <Progress value={pct} />
            {lagging.length > 0 && (
              <div className="p-3.5 rounded-xl border border-amber-500/30 bg-amber-950/25 flex items-start gap-2.5">
                <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                <div className="text-xs sm:text-sm text-amber-200">
                  <span className="font-semibold">Lagging Topics Boosted in Priority: </span>
                  {lagging.join(", ")}
                </div>
              </div>
            )}
          </CardContent>
          <CardFooter className="flex flex-wrap gap-3 border-t border-slate-800/70 pt-4">
            <Link to="/timeline">
              <Button variant="glow" size="sm">
                View Updated Schedule <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
              </Button>
            </Link>
            <Link to="/dashboard/checkpoints">
              <Button variant="outline" size="sm">
                Inspect Checkpoints
              </Button>
            </Link>
            <Link to="/dashboard/stats">
              <Button variant="ghost" size="sm">
                Stats & Mastery
              </Button>
            </Link>
            {availableTests.length > 0 && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  setSubmissionResult(null)
                  setAnswers({})
                }}
              >
                Take Another Available Test ({availableTests.length})
              </Button>
            )}
          </CardFooter>
        </Card>

        <Card className="border-slate-800 bg-slate-900/70">
          <CardHeader>
            <CardTitle className="text-lg">Question-by-Question Feedback</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {(completedTest.ann_results || []).map((r, idx) => (
              <div
                key={r.question_id || idx}
                className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/70 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div className="space-y-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant="outline">Q{idx + 1}</Badge>
                    <span className="text-sm font-semibold text-white">{r.topic_name}</span>
                  </div>
                  <p className="text-xs text-slate-400">{r.interpretation}</p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <Badge
                    variant={
                      r.similarity_score >= 0.7
                        ? "success"
                        : r.similarity_score >= 0.45
                        ? "warning"
                        : "danger"
                    }
                    className="font-mono"
                  >
                    {Math.round((r.similarity_score || 0) * 100)}% ({r.marks_obtained}/{r.max_marks})
                  </Badge>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/70">
          <CardHeader>
            <CardTitle className="text-lg">
              Recalculated Importance × Priority Normalization (Top Focus Concepts)
            </CardTitle>
            <CardDescription>
              Next-day sessions prioritize concepts with high combined Importance and Priority scores.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {topUpdated.map((ca) => (
              <div
                key={ca.concept_id}
                className="p-3 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-white truncate">
                    {ca.concept_name}
                  </span>
                  <Badge variant="purple" className="font-mono shrink-0">
                    Norm {Math.round((ca.normalized_priority_importance || 0) * 100)}%
                  </Badge>
                </div>
                <div className="flex flex-wrap gap-3 text-[11px] font-mono text-slate-400">
                  <span>Imp: {Math.round((ca.academic_importance || 0) * 100)}%</span>
                  <span>Prio: {Math.round((ca.learning_priority || 0) * 100)}%</span>
                  <span>Mastery: {Math.round((ca.current_mastery || 0) * 100)}%</span>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    )
  }

  // Strictly only show tests when available
  if (availableTests.length === 0) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-14">
        <Card className="border-slate-800 bg-slate-900/75 p-6 sm:p-8 text-center space-y-4">
          <div className="w-12 h-12 rounded-2xl bg-slate-800/80 border border-slate-700 flex items-center justify-center mx-auto">
            <Lock className="w-6 h-6 text-slate-400" />
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-white">
            No Diagnostic Tests Currently Available
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">
            Tests are only unlocked once you complete a scheduled study day. Finish today&apos;s sessions on your Dashboard or Timeline and click &ldquo;Complete Day &amp; Unlock Test&rdquo; to generate topic-weighted questions via AI.
          </p>
          <div className="flex flex-wrap justify-center gap-3 pt-2">
            <Link to="/dashboard">
              <Button variant="glow">Go to Dashboard</Button>
            </Link>
            <Link to="/timeline">
              <Button variant="outline">Open Timeline</Button>
            </Link>
            <Link to="/materials/dpp">
              <Button variant="ghost">Practice DPPs Instead</Button>
            </Link>
          </div>
        </Card>
      </div>
    )
  }

  const activeTest =
    availableTests.find((t) => t.id === selectedTestId) || availableTests[0]

  const answeredCount = (activeTest.questions || []).filter(
    (q) => String(answers[q.id] || "").trim().length > 0
  ).length

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLocalError("")
    try {
      const result = await submitTestAndRecalibrate(activeTest, answers)
      setSubmissionResult(result)
    } catch (err) {
      setLocalError(err.message)
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <Badge variant="success">Unlocked Test Available</Badge>
            <Badge variant={annStatus.ready ? "purple" : "warning"}>
              <BrainCircuit className="w-3 h-3 mr-1" />
              {annStatus.ready ? "Smart Grader Active" : "Grader Offline"}
            </Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            Day {activeTest.day_number} Assessment
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Submit your answers below. Each response is evaluated against the reference answer, then your schedule recalibrates for tomorrow onwards.
          </p>
        </div>

        {availableTests.length > 1 && (
          <div className="flex flex-wrap gap-2">
            {availableTests.map((t) => (
              <Button
                key={t.id}
                size="sm"
                variant={t.id === activeTest.id ? "glow" : "outline"}
                onClick={() => {
                  setSelectedTestId(t.id)
                  setAnswers({})
                }}
              >
                Day {t.day_number} Test
              </Button>
            ))}
          </div>
        )}
      </div>

      {localError && (
        <div className="p-3 rounded-xl border border-rose-500/30 bg-rose-500/10 text-xs sm:text-sm text-rose-200">
          {localError}
        </div>
      )}

      <Card className="border-slate-800 bg-slate-900/60">
        <CardContent className="p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2 text-xs text-slate-300">
            <Sparkles className="w-4 h-4 text-violet-400 shrink-0" />
            <span>Topics tested:</span>
            {(activeTest.topics || []).map((t, i) => (
              <Badge key={i} variant="outline" className="text-[11px]">
                {t.concept_name || t}
              </Badge>
            ))}
          </div>
          <span className="text-xs font-mono text-slate-400">
            {answeredCount} / {(activeTest.questions || []).length} answered
          </span>
        </CardContent>
      </Card>

      <form onSubmit={handleSubmit} className="space-y-4">
        {(activeTest.questions || []).map((q, idx) => (
          <Card key={q.id || idx} className="border-slate-800 bg-slate-900/80">
            <CardHeader className="pb-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant="outline">Question {idx + 1}</Badge>
                  <Badge variant="purple">{q.topic_name}</Badge>
                  <Badge variant="default">{q.difficulty || "Medium"}</Badge>
                </div>
                <span className="text-xs font-mono text-slate-400">
                  {q.max_marks || 5} marks
                </span>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm sm:text-base font-medium text-slate-100 leading-relaxed">
                {q.question}
              </p>
              <textarea
                rows={4}
                value={answers[q.id] || ""}
                onChange={(e) =>
                  setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))
                }
                placeholder="Type your conceptual explanation or derivation..."
                className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/40"
              />
            </CardContent>
          </Card>
        ))}

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2">
          <p className="text-xs text-slate-400">
            Submitting evaluates all answers, saves your results, and recalibrates your study priorities.
          </p>
          <Button type="submit" variant="glow" size="lg" disabled={isBusy}>
            <ClipboardCheck className="w-4 h-4 mr-2" />
            {isBusy ? "Grading & Recalibrating..." : "Submit Test & Recalibrate Schedule"}
          </Button>
        </div>
      </form>
    </div>
  )
}
