import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { compareAnswersWithAnn } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import {
  Sparkles,
  Brain,
  AlertTriangle,
  CheckCircle2,
  Info,
  Send,
} from "lucide-react"

export default function PracticePage() {
  const { annStatus, knowledgeState, submitAssessment, isBusy } = useApp()

  // ANN Answer Comparison state
  const [referenceAnswer, setReferenceAnswer] = useState(
    "To simulate the behaviour of portions of the desired software product."
  )
  const [studentAnswer, setStudentAnswer] = useState(
    "To simulate parts of the final software product before building the whole system."
  )
  const [annLoading, setAnnLoading] = useState(false)
  const [annResult, setAnnResult] = useState(null)
  const [annError, setAnnError] = useState(null)

  // Assessment evidence state
  const [selectedConceptId, setSelectedConceptId] = useState("")
  const [marksObtained, setMarksObtained] = useState(8)
  const [maxMarks, setMaxMarks] = useState(10)
  const [totalQuestions, setTotalQuestions] = useState(5)
  const [independentQuestions, setIndependentQuestions] = useState(5)
  const [assessmentResult, setAssessmentResult] = useState(null)
  const [assessmentError, setAssessmentError] = useState(null)

  const activeConceptId = selectedConceptId || knowledgeState?.[0]?.concept_id || ""

  const handleCompareAnswers = async (e) => {
    e?.preventDefault()
    setAnnLoading(true)
    setAnnError(null)
    setAnnResult(null)
    try {
      const res = await compareAnswersWithAnn({
        referenceAnswer,
        studentAnswer,
      })
      setAnnResult(res)
    } catch (err) {
      setAnnError(err.message || "Answer comparison failed.")
    } finally {
      setAnnLoading(false)
    }
  }

  const handleSubmitAssessment = async (e) => {
    e.preventDefault()
    if (!activeConceptId) return
    setAssessmentError(null)
    setAssessmentResult(null)
    try {
      const res = await submitAssessment({
        concept_id: activeConceptId,
        marks_obtained: Number(marksObtained),
        max_marks: Number(maxMarks),
        total_questions: Number(totalQuestions),
        independent_questions: Number(independentQuestions),
        concept_coverage: 1.0,
        reliability: 0.9,
        assessment_type: "practice",
      })
      setAssessmentResult(res)
    } catch (err) {
      setAssessmentError(err.message || "Failed to submit assessment.")
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Answer Evaluation & Assessment
            </h1>
            <Badge variant={annStatus?.ready ? "glow" : "warning"}>
              {annStatus?.ready ? `LibTorch ANN: ${annStatus.model_version}` : "ANN Not Ready"}
            </Badge>
          </div>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Compare student responses against reference answers using the trained C++ LibTorch ANN, and record concept-level assessment evidence.
          </p>
        </div>
      </div>

      {/* LibTorch ANN Answer Comparison */}
      <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
        <form onSubmit={handleCompareAnswers}>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle className="text-lg flex items-center gap-2">
                <Brain className="w-5 h-5 text-emerald-400" />
                ANN Answer Similarity Comparison
              </CardTitle>
              <div className="flex flex-wrap gap-1.5">
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  className="text-xs h-8"
                  onClick={() => {
                    setReferenceAnswer(
                      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree."
                    )
                    setStudentAnswer(
                      "In a binary search tree, left child nodes hold smaller keys while right child nodes hold greater keys."
                    )
                  }}
                >
                  Similar Sample
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  className="text-xs h-8"
                  onClick={() => {
                    setReferenceAnswer(
                      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree."
                    )
                    setStudentAnswer(
                      "Photosynthesis converts sunlight into glucose inside plant chloroplasts."
                    )
                  }}
                >
                  Unrelated Sample
                </Button>
              </div>
            </div>
            <CardDescription>
              Calls <code className="text-emerald-400">POST /api/v1/answers/compare</code> on the Crow C++ backend.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-4">
            {!annStatus?.ready && (
              <div className="p-3 rounded-lg bg-amber-950/40 border border-amber-500/40 text-xs text-amber-200 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />
                <span>
                  Trained ANN checkpoint is not loaded on the backend. Comparison requests will return HTTP 503 until trained.
                </span>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label htmlFor="ref-answer" className="text-xs font-semibold text-slate-300">
                  Reference Answer
                </label>
                <textarea
                  id="ref-answer"
                  rows={4}
                  value={referenceAnswer}
                  onChange={(e) => setReferenceAnswer(e.target.value)}
                  className="w-full rounded-xl bg-slate-950 border border-slate-800 p-3 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                  placeholder="Enter reference answer..."
                />
              </div>

              <div className="space-y-1.5">
                <label htmlFor="stu-answer" className="text-xs font-semibold text-slate-300">
                  Student Answer
                </label>
                <textarea
                  id="stu-answer"
                  rows={4}
                  value={studentAnswer}
                  onChange={(e) => setStudentAnswer(e.target.value)}
                  className="w-full rounded-xl bg-slate-950 border border-slate-800 p-3 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                  placeholder="Enter student answer..."
                />
              </div>
            </div>

            {annError && (
              <div className="p-3 rounded-lg bg-rose-950/40 border border-rose-500/40 text-xs text-rose-300 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{annError}</span>
              </div>
            )}

            {annResult && (
              <div className="p-4 rounded-xl bg-slate-950/90 border border-emerald-500/40 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                    <span className="text-sm font-bold text-white">
                      Estimated Similarity Score: {(annResult.similarity_score * 100).toFixed(1)}%
                    </span>
                  </div>
                  <Badge variant="outline" className="font-mono text-[11px]">
                    raw={annResult.similarity_score.toFixed(4)} • {annResult.model_version}
                  </Badge>
                </div>
                <p className="text-xs sm:text-sm text-emerald-300">{annResult.interpretation}</p>
                <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-[11px] text-slate-400 flex items-start gap-2">
                  <Info className="w-4 h-4 text-teal-400 shrink-0 mt-0.5" />
                  <span>{annResult.limitation_notice}</span>
                </div>
              </div>
            )}
          </CardContent>

          <CardFooter className="border-t border-slate-800/80 pt-4 flex justify-end">
            <Button type="submit" variant="glow" disabled={annLoading} className="gap-2 min-h-[40px]">
              <Sparkles className="w-4 h-4 fill-slate-950" />
              {annLoading ? "Evaluating..." : "Compare Answers"}
            </Button>
          </CardFooter>
        </form>
      </Card>

      {/* Concept Assessment Evidence Submission */}
      <Card className="border-slate-800 bg-slate-900/70">
        <form onSubmit={handleSubmitAssessment}>
          <CardHeader>
            <CardTitle className="text-lg">Submit Concept Assessment Evidence</CardTitle>
            <CardDescription>
              Updates Beta parameters (alpha, beta, M_i, U_i), re-estimates learning rate k_i, and recalibrates the schedule via{" "}
              <code className="text-emerald-400">POST /api/v1/students/:id/assessments</code>.
            </CardDescription>
          </CardHeader>

          <CardContent className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="sm:col-span-2 space-y-1.5 min-w-0">
              <label className="text-xs font-semibold text-slate-300">Concept</label>
              <Select
                value={activeConceptId}
                onChange={(e) => setSelectedConceptId(e.target.value)}
                className="w-full min-w-0"
              >
                {(knowledgeState || []).map((c) => (
                  <option key={c.concept_id} value={c.concept_id}>
                    {c.concept_name.length > 52
                      ? `${c.concept_name.slice(0, 52)}...`
                      : c.concept_name}{" "}
                    ({Math.round(c.mastery * 100)}%)
                  </option>
                ))}
              </Select>
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">Marks Obtained</label>
              <Input
                type="number"
                min={0}
                max={maxMarks}
                step="0.5"
                value={marksObtained}
                onChange={(e) => setMarksObtained(e.target.value)}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">Maximum Marks</label>
              <Input
                type="number"
                min={1}
                step="1"
                value={maxMarks}
                onChange={(e) => setMaxMarks(e.target.value)}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">Total Questions</label>
              <Input
                type="number"
                min={1}
                value={totalQuestions}
                onChange={(e) => setTotalQuestions(e.target.value)}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">Independent Questions</label>
              <Input
                type="number"
                min={1}
                max={totalQuestions}
                value={independentQuestions}
                onChange={(e) => setIndependentQuestions(e.target.value)}
              />
            </div>

            {assessmentError && (
              <div className="sm:col-span-2 lg:col-span-4 p-3 rounded-lg bg-rose-950/40 border border-rose-500/40 text-xs text-rose-300">
                {assessmentError}
              </div>
            )}

            {assessmentResult && (
              <div className="sm:col-span-2 lg:col-span-4 p-3 rounded-lg bg-emerald-950/30 border border-emerald-500/40 text-xs text-emerald-200 flex flex-wrap justify-between gap-2">
                <span>
                  Updated mastery:{" "}
                  <strong>{Math.round(assessmentResult.knowledge_state.mastery * 100)}%</strong> (±
                  {Math.round(assessmentResult.knowledge_state.uncertainty * 100)}%)
                </span>
                {assessmentResult.schedule_recalibrated && (
                  <span className="font-mono text-emerald-400">
                    Schedule recalibrated to v{assessmentResult.schedule_version}
                  </span>
                )}
              </div>
            )}
          </CardContent>

          <CardFooter className="border-t border-slate-800/80 pt-4 flex justify-end">
            <Button
              type="submit"
              disabled={isBusy || !activeConceptId}
              className="gap-2 min-h-[40px] w-full sm:w-auto text-xs sm:text-sm px-3"
            >
              <Send className="w-4 h-4 shrink-0" />
              <span className="truncate">
                {isBusy ? "Submitting..." : "Submit Assessment"}
              </span>
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
