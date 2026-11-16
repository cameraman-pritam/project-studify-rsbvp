import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { generateAlgorithmicQuestions } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import {
  Layers,
  Sparkles,
  CheckCircle2,
  XCircle,
  HelpCircle,
  ArrowRight,
  RotateCcw,
  RefreshCw,
  Cpu,
  Brain,
  AlertTriangle
} from "lucide-react"

export default function PracticePage() {
  const { profile, recordPracticeResult, bktSkills } = useApp()
  const [subject, setSubject] = useState("Physics")
  const [chapter, setChapter] = useState("Kinematics & Vectors")
  const [questions, setQuestions] = useState(() => generateAlgorithmicQuestions("Physics", "Kinematics & Vectors"))
  const [currentIdx, setCurrentIdx] = useState(0)
  const [selectedAnswers, setSelectedAnswers] = useState({})
  const [submitted, setSubmitted] = useState(false)
  const [scoreSummary, setScoreSummary] = useState(null)

  const activeQuestion = questions[currentIdx]

  const handleSelectOption = (opt) => {
    if (submitted) return
    setSelectedAnswers((prev) => ({
      ...prev,
      [activeQuestion.id]: opt,
    }))
  }

  const handleNumericInput = (val) => {
    if (submitted) return
    setSelectedAnswers((prev) => ({
      ...prev,
      [activeQuestion.id]: val.trim(),
    }))
  }

  const handleGenerateNewSet = (sub = subject, ch = chapter) => {
    const newSet = generateAlgorithmicQuestions(sub, ch)
    setQuestions(newSet)
    setCurrentIdx(0)
    setSelectedAnswers({})
    setSubmitted(false)
    setScoreSummary(null)
  }

  const handleSubmitTest = () => {
    let correctCount = 0
    const results = questions.map((q) => {
      const userAns = selectedAnswers[q.id]
      const isCorrect = userAns !== undefined && userAns.toString().trim() === q.correctAnswer.toString().trim()
      if (isCorrect) correctCount++
      return {
        questionId: q.id,
        skillId: q.bktSkill,
        chapterName: q.chapter,
        isCorrect,
      }
    })

    recordPracticeResult(results)
    setSubmitted(true)
    setScoreSummary({
      correct: correctCount,
      total: questions.length,
      percentage: Math.round((correctCount / questions.length) * 100),
    })
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-3xl font-extrabold text-white tracking-tight">
              Algorithmic Practice & DPP
            </h1>
            <Badge variant="glow">C++ Engine Synthesized</Badge>
          </div>
          <p className="text-sm text-slate-400 mt-1">
            Questions are generated procedurally on-device with randomized variables and evaluated using local IRT/BKT algorithms.
          </p>
        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={() => handleGenerateNewSet()}
          className="gap-2 border-slate-700 bg-slate-900"
        >
          <RotateCcw className="w-4 h-4 text-emerald-400" />
          Regenerate Parameters
        </Button>
      </div>

      <div className="flex items-center justify-between bg-slate-900/60 p-4 rounded-xl border border-slate-800 text-xs">
        <div className="flex items-center gap-3">
          <span className="text-slate-400">Current Chapter:</span>
          <span className="font-semibold text-emerald-400">{chapter}</span>
        </div>
        <div className="flex items-center gap-2 font-mono text-slate-400">
          <span>Question {currentIdx + 1} of {questions.length}</span>
        </div>
      </div>

      {!submitted ? (
        <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
          <CardHeader className="space-y-3">
            <div className="flex items-center justify-between">
              <Badge variant="secondary" className="font-mono text-xs">
                {activeQuestion.subject} • {activeQuestion.difficulty}
              </Badge>
              <span className="text-xs font-mono text-slate-400">
                Skill Node: <span className="text-emerald-400">{activeQuestion.bktSkill}</span>
              </span>
            </div>
            <CardTitle className="text-lg sm:text-xl font-normal leading-relaxed text-slate-100">
              {activeQuestion.question}
            </CardTitle>
          </CardHeader>

          <CardContent className="space-y-4 pt-2">
            {activeQuestion.type === "mcq" ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {activeQuestion.options.map((opt, oIdx) => {
                  const isSelected = selectedAnswers[activeQuestion.id] === opt
                  return (
                    <button
                      key={oIdx}
                      type="button"
                      onClick={() => handleSelectOption(opt)}
                      className={`p-4 rounded-xl border text-left text-sm font-medium transition-all cursor-pointer ${
                        isSelected
                          ? "bg-emerald-950/60 border-emerald-500 text-emerald-300 shadow-md shadow-emerald-500/10"
                          : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700 hover:bg-slate-900"
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span
                          className={`h-6 w-6 rounded-md flex items-center justify-center text-xs font-mono font-bold ${
                            isSelected
                              ? "bg-emerald-500 text-slate-950"
                              : "bg-slate-800 text-slate-400"
                          }`}
                        >
                          {String.fromCharCode(65 + oIdx)}
                        </span>
                        <span>{opt}</span>
                      </div>
                    </button>
                  )
                })}
              </div>
            ) : (
              <div className="space-y-2 max-w-sm">
                <label className="text-xs text-slate-400">
                  Enter Calculated Numeric Answer:
                </label>
                <Input
                  type="text"
                  placeholder="e.g. 20"
                  value={selectedAnswers[activeQuestion.id] || ""}
                  onChange={(e) => handleNumericInput(e.target.value)}
                />
              </div>
            )}
          </CardContent>

          <CardFooter className="flex items-center justify-between border-t border-slate-800/80 pt-4">
            <Button
              variant="ghost"
              size="sm"
              disabled={currentIdx === 0}
              onClick={() => setCurrentIdx((i) => i - 1)}
            >
              Previous
            </Button>

            <div className="flex items-center gap-2">
              {currentIdx < questions.length - 1 ? (
                <Button
                  size="sm"
                  onClick={() => setCurrentIdx((i) => i + 1)}
                  className="gap-1.5"
                >
                  Next Question
                  <ArrowRight className="w-3.5 h-3.5" />
                </Button>
              ) : (
                <Button
                  size="sm"
                  variant="glow"
                  onClick={handleSubmitTest}
                  className="gap-2"
                >
                  <Sparkles className="w-4 h-4 fill-slate-950" />
                  Submit & Score Diagnostic
                </Button>
              )}
            </div>
          </CardFooter>
        </Card>
      ) : (
        <div className="space-y-6">
          <Card className="border-slate-800 bg-slate-900/90 shadow-2xl p-6 text-center space-y-4">
            <div className="inline-flex h-16 w-16 rounded-full bg-emerald-500/20 text-emerald-400 items-center justify-center mx-auto">
              <Sparkles className="w-8 h-8" />
            </div>
            <h2 className="text-2xl font-bold text-white">
              Diagnostic Session Completed!
            </h2>
            <p className="text-slate-400 text-sm max-w-md mx-auto">
              Scored <span className="text-emerald-400 font-bold">{scoreSummary.correct} / {scoreSummary.total}</span> ({scoreSummary.percentage}%).
              BKT probabilities updated on local storage.
            </p>

            <div className="flex justify-center gap-3 pt-2">
              <Button variant="glow" onClick={() => handleGenerateNewSet()} className="gap-2">
                <RotateCcw className="w-4 h-4" />
                Generate Another Variation
              </Button>
              <Button variant="outline" onClick={() => setSubmitted(false)}>
                Review Responses
              </Button>
            </div>
          </Card>

          <div className="space-y-4">
            <h3 className="text-lg font-bold text-slate-200">Question Solutions & IRT Breakdown</h3>
            {questions.map((q, idx) => {
              const userAns = selectedAnswers[q.id]
              const isCorrect = userAns !== undefined && userAns.toString().trim() === q.correctAnswer.toString().trim()

              return (
                <Card key={q.id} className="border-slate-800 bg-slate-900/60 p-5 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono text-slate-400">
                      Problem {idx + 1} • {q.bktSkill}
                    </span>
                    <Badge variant={isCorrect ? "default" : "destructive"}>
                      {isCorrect ? "Correct (+ Mastery)" : "Incorrect (Deficit Flagged)"}
                    </Badge>
                  </div>
                  <p className="text-sm text-slate-200">{q.question}</p>

                  <div className="p-3 rounded-lg bg-slate-950/80 border border-slate-800 text-xs space-y-1">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Your Answer:</span>
                      <span className={isCorrect ? "text-emerald-400 font-mono" : "text-rose-400 font-mono"}>
                        {userAns || "Unanswered"}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Correct Answer:</span>
                      <span className="text-emerald-400 font-mono font-semibold">
                        {q.correctAnswer}
                      </span>
                    </div>
                    <div className="pt-2 border-t border-slate-800/80 mt-2 text-slate-300">
                      <strong className="text-slate-400">Explanation:</strong> {q.explanation}
                    </div>
                  </div>
                </Card>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
