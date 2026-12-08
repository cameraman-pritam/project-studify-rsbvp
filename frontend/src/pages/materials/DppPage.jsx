import React, { useMemo, useState } from "react"
import { Link } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { compareAnswersWithAnn } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Select } from "@/components/ui/select"
import { Input } from "@/components/ui/input"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  Sparkles,
  BrainCircuit,
  BookOpen,
  Lightbulb,
  Eye,
  EyeOff,
  CheckCircle2,
  AlertTriangle,
  Send,
  LogIn,
} from "lucide-react"

export default function DppPage() {
  const {
    firebaseUser,
    profile,
    activeBlueprint,
    schedule,
    dppSets,
    annStatus,
    configStatus,
    isLoading,
    isBusy,
    createDppSet,
  } = useApp()

  const chapterCatalog = useMemo(() => {
    const items = []
    const seen = new Set()

    const bpSubjects = activeBlueprint?.parsed_syllabus?.subjects || []
    for (const subj of bpSubjects) {
      for (const ch of subj.chapters || []) {
        const key = `${subj.name}::${ch.name}`
        if (!seen.has(key)) {
          seen.add(key)
          items.push({
            key,
            subjectName: subj.name,
            chapterName: ch.name,
            weightage: ch.weightage ?? 0.5,
            topics: (ch.concepts || []).map((c) => ({
              concept_id: c.id || c.concept_id,
              name: c.name || c.concept_name,
              importance: c.importance ?? ch.weightage ?? 0.5,
            })),
          })
        }
      }
    }

    const analyses = schedule?.concept_analyses || []
    const byChapter = new Map()
    for (const ca of analyses) {
      const sName = ca.subject_name || "General"
      const cName = ca.chapter_name || ca.concept_name
      const key = `${sName}::${cName}`
      if (!byChapter.has(key)) {
        byChapter.set(key, {
          key,
          subjectName: sName,
          chapterName: cName,
          weightage: ca.academic_importance ?? 0.5,
          topics: [],
        })
      }
      byChapter.get(key).topics.push({
        concept_id: ca.concept_id,
        name: ca.concept_name,
        importance: ca.academic_importance ?? 0.5,
      })
    }

    for (const [key, entry] of byChapter.entries()) {
      if (!seen.has(key)) {
        seen.add(key)
        items.push(entry)
      }
    }

    return items
  }, [activeBlueprint, schedule])

  const [selectedChapterKey, setSelectedChapterKey] = useState("")
  const [customSubject, setCustomSubject] = useState("Physics")
  const [customChapter, setCustomChapter] = useState("")
  const [customTopics, setCustomTopics] = useState("")
  const [activeSetId, setActiveSetId] = useState(null)
  const [answers, setAnswers] = useState({})
  const [annGrades, setAnnGrades] = useState({})
  const [gradingId, setGradingId] = useState(null)
  const [revealedHints, setRevealedHints] = useState({})
  const [revealedRefs, setRevealedRefs] = useState({})
  const [localError, setLocalError] = useState("")

  if (isLoading) {
    return <LoadingSpinner text="Loading DPP sets..." />
  }

  if (!firebaseUser) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-14">
        <Card className="border-slate-800 bg-slate-900/80 p-6 text-center space-y-4">
          <LogIn className="w-10 h-10 text-emerald-400 mx-auto" />
          <h1 className="text-xl font-bold text-white">Sign In for DPP Question Sets</h1>
          <p className="text-sm text-slate-400">
            Daily Practice Problem sets are personalized to your syllabus and saved to your account.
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

  const effectiveKey = selectedChapterKey || chapterCatalog[0]?.key || "__custom__"
  const selectedCatalogEntry = chapterCatalog.find((c) => c.key === effectiveKey)

  const currentDpp =
    dppSets.find((s) => s.id === activeSetId) || dppSets[0] || null

  const handleGenerateDpp = async (e) => {
    e.preventDefault()
    setLocalError("")
    try {
      let subjectName = customSubject.trim()
      let chapterName = customChapter.trim()
      let topics = customTopics
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean)
      let weightageContext = "Standard exam weightage"

      if (selectedCatalogEntry && effectiveKey !== "__custom__") {
        subjectName = selectedCatalogEntry.subjectName
        chapterName = selectedCatalogEntry.chapterName
        if (topics.length === 0) {
          topics = selectedCatalogEntry.topics.map((t) => t.name)
        }
        weightageContext = `Chapter weightage ${Math.round(
          selectedCatalogEntry.weightage * 100
        )}% (${selectedCatalogEntry.topics.length} core concepts)`
      }

      if (!subjectName || !chapterName) {
        setLocalError("Please choose a syllabus chapter or enter a subject and chapter name.")
        return
      }
      if (topics.length === 0) {
        topics = [chapterName]
      }

      const created = await createDppSet({
        subjectName,
        chapterName,
        topics,
        weightageContext,
      })
      setActiveSetId(created.id)
    } catch (err) {
      setLocalError(err.message)
    }
  }

  const handleCheckWithAnn = async (q) => {
    const stuAns = (answers[q.id] || "").trim()
    if (!stuAns) {
      setLocalError("Enter your answer before checking.")
      return
    }
    setLocalError("")
    setGradingId(q.id)
    try {
      const res = await compareAnswersWithAnn({
        referenceAnswer: q.reference_answer,
        studentAnswer: stuAns,
      })
      setAnnGrades((prev) => ({
        ...prev,
        [q.id]: res,
      }))
    } catch (err) {
      setLocalError(err.message)
    } finally {
      setGradingId(null)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <Badge variant="purple">Daily Practice Problems (DPP)</Badge>
            <Badge variant={configStatus.gemini ? "success" : "warning"}>
              {configStatus.gemini ? "AI Ready" : "AI Setup Required"}
            </Badge>
            <Badge variant={annStatus.ready ? "success" : "outline"}>
              {annStatus.ready ? "Grader Ready" : "Grader Offline"}
            </Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            AI DPP Generator &amp; Smart Practice
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Generate targeted practice question sets from your weighted chapters, then check your conceptual answers with instant evaluation.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to="/materials/syllabus">
            <Button variant="outline" size="sm">
              Syllabus & Blueprint
            </Button>
          </Link>
          <Link to="/dashboard">
            <Button variant="ghost" size="sm">
              Dashboard
            </Button>
          </Link>
        </div>
      </div>

      {(!configStatus.gemini || !configStatus.supabase) && (
        <Card className="border-amber-500/30 bg-amber-950/20 p-4 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="text-xs sm:text-sm text-amber-200 space-y-1">
            <p className="font-semibold">Configuration Notice</p>
            <p>
              {!configStatus.gemini && "Set VITE_GEMINI_API_KEY in frontend/.env to generate DPP sets. "}
              {!configStatus.supabase && "Set VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY to persist DPP sets."}
            </p>
          </div>
        </Card>
      )}

      {localError && (
        <div className="p-3 rounded-xl border border-rose-500/30 bg-rose-500/10 text-xs sm:text-sm text-rose-200">
          {localError}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Generator & Saved DPP History */}
        <div className="lg:col-span-4 space-y-6">
          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <Sparkles className="w-4 h-4 text-violet-400" /> Generate DPP Set
              </CardTitle>
              <CardDescription>
                {profile
                  ? `Tailored for Class ${profile.grade_class} (${profile.board_stream}${
                      profile.is_repeater ? ", Repeater" : ""
                    })`
                  : "Generate chapter-level conceptual & analytical DPPs"}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleGenerateDpp} className="space-y-4">
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                    Syllabus Chapter
                  </label>
                  <Select
                    value={effectiveKey}
                    onChange={(e) => setSelectedChapterKey(e.target.value)}
                  >
                    {chapterCatalog.map((c) => (
                      <option key={c.key} value={c.key}>
                        {c.subjectName} — {c.chapterName} ({Math.round(c.weightage * 100)}%)
                      </option>
                    ))}
                    <option value="__custom__">Custom Subject / Chapter...</option>
                  </Select>
                </div>

                {effectiveKey === "__custom__" && (
                  <>
                    <div>
                      <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                        Subject
                      </label>
                      <Input
                        value={customSubject}
                        onChange={(e) => setCustomSubject(e.target.value)}
                        placeholder="e.g. Physics"
                      />
                    </div>
                    <div>
                      <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                        Chapter
                      </label>
                      <Input
                        value={customChapter}
                        onChange={(e) => setCustomChapter(e.target.value)}
                        placeholder="e.g. Electrostatics"
                      />
                    </div>
                  </>
                )}

                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                    Focus Topics (optional, comma-separated)
                  </label>
                  <Input
                    value={customTopics}
                    onChange={(e) => setCustomTopics(e.target.value)}
                    placeholder={
                      selectedCatalogEntry
                        ? selectedCatalogEntry.topics.slice(0, 3).map((t) => t.name).join(", ")
                        : "Gauss Law, Electric Flux"
                    }
                  />
                </div>

                <Button
                  type="submit"
                  variant="glow"
                  className="w-full"
                  disabled={isBusy || !profile}
                >
                  <Sparkles className="w-4 h-4 mr-2" />
                  {isBusy ? "Generating DPP..." : "Generate DPP Set"}
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base flex items-center justify-between">
                <span>Saved DPP Sets</span>
                <Badge variant="outline">{dppSets.length}</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 max-h-80 overflow-y-auto">
              {dppSets.length === 0 ? (
                <p className="text-xs text-slate-500">
                  No DPP sets generated yet. Create your first set above.
                </p>
              ) : (
                dppSets.map((set) => {
                  const isActive = currentDpp?.id === set.id
                  return (
                    <button
                      key={set.id}
                      type="button"
                      onClick={() => setActiveSetId(set.id)}
                      className={`w-full text-left p-3 rounded-xl border transition-colors ${
                        isActive
                          ? "border-emerald-500/50 bg-emerald-950/25"
                          : "border-slate-800 bg-slate-950/60 hover:border-slate-700"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-white truncate">
                          {set.chapter_name}
                        </span>
                        <Badge variant="outline" className="text-[10px] shrink-0">
                          {(set.questions || []).length} Qs
                        </Badge>
                      </div>
                      <div className="text-[11px] text-slate-400 mt-0.5 truncate">
                        {set.subject_name}
                      </div>
                    </button>
                  )
                })
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right: Active DPP Questions */}
        <div className="lg:col-span-8 space-y-4">
          {!currentDpp ? (
            <Card className="border-slate-800 bg-slate-900/60 p-8 text-center space-y-3">
              <BookOpen className="w-10 h-10 text-slate-600 mx-auto" />
              <h2 className="text-lg font-bold text-white">Select or Generate a DPP Set</h2>
              <p className="text-xs sm:text-sm text-slate-400 max-w-md mx-auto">
                Pick a chapter from your active syllabus or school blueprint on the left to generate conceptual and analytical practice questions.
              </p>
            </Card>
          ) : (
            <>
              <Card className="border-slate-800 bg-slate-900/70">
                <CardHeader className="pb-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <Badge variant="purple" className="mb-1">
                        {currentDpp.subject_name}
                      </Badge>
                      <CardTitle className="text-xl">{currentDpp.chapter_name}</CardTitle>
                    </div>
                    <Badge variant="outline">
                      {(currentDpp.questions || []).length} Questions
                    </Badge>
                  </div>
                  {currentDpp.weightage_context && (
                    <CardDescription>{currentDpp.weightage_context}</CardDescription>
                  )}
                </CardHeader>
              </Card>

              {(currentDpp.questions || []).map((q, idx) => {
                const grade = annGrades[q.id]
                const showHint = !!revealedHints[q.id]
                const showRef = !!revealedRefs[q.id]

                return (
                  <Card key={q.id || idx} className="border-slate-800 bg-slate-900/80">
                    <CardHeader className="pb-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-2">
                          <Badge variant="outline">Q{idx + 1}</Badge>
                          <Badge variant="default">{q.topic || currentDpp.chapter_name}</Badge>
                          <Badge
                            variant={
                              q.difficulty === "Hard"
                                ? "warning"
                                : q.difficulty === "Easy"
                                ? "success"
                                : "purple"
                            }
                          >
                            {q.difficulty || "Medium"}
                          </Badge>
                        </div>
                        <span className="text-xs font-mono text-slate-400">
                          {q.max_marks || 5} marks
                        </span>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <p className="text-sm sm:text-base font-medium text-slate-100 leading-relaxed">
                        {q.question}
                      </p>

                      <div>
                        <label className="text-xs font-semibold text-slate-400 block mb-1.5">
                          Your Answer
                        </label>
                        <textarea
                          rows={3}
                          value={answers[q.id] || ""}
                          onChange={(e) =>
                            setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))
                          }
                          placeholder="Write your concise conceptual derivation or explanation..."
                          className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/40"
                        />
                      </div>

                      <div className="flex flex-wrap items-center gap-2">
                        <Button
                          size="sm"
                          variant="glow"
                          disabled={gradingId === q.id}
                          onClick={() => handleCheckWithAnn(q)}
                        >
                          <Send className="w-3.5 h-3.5 mr-1.5" />
                          {gradingId === q.id ? "Checking..." : "Check Answer"}
                        </Button>
                        {q.hint && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() =>
                              setRevealedHints((p) => ({ ...p, [q.id]: !p[q.id] }))
                            }
                          >
                            <Lightbulb className="w-3.5 h-3.5 mr-1.5 text-amber-400" />
                            {showHint ? "Hide Hint" : "Show Hint"}
                          </Button>
                        )}
                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() =>
                            setRevealedRefs((p) => ({ ...p, [q.id]: !p[q.id] }))
                          }
                        >
                          {showRef ? (
                            <EyeOff className="w-3.5 h-3.5 mr-1.5" />
                          ) : (
                            <Eye className="w-3.5 h-3.5 mr-1.5" />
                          )}
                          {showRef ? "Hide Reference" : "Reference Answer"}
                        </Button>
                      </div>

                      {showHint && q.hint && (
                        <div className="p-3 rounded-xl border border-amber-500/20 bg-amber-950/20 text-xs text-amber-200">
                          <span className="font-semibold">Hint: </span>
                          {q.hint}
                        </div>
                      )}

                      {showRef && (
                        <div className="p-3 rounded-xl border border-slate-700 bg-slate-950/90 text-xs sm:text-sm text-slate-300">
                          <span className="font-semibold text-emerald-300 block mb-1">
                            Model Reference Answer:
                          </span>
                          {q.reference_answer}
                        </div>
                      )}

                      {grade && (
                        <div className="p-3.5 rounded-xl border border-emerald-500/30 bg-emerald-950/20 space-y-1.5">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-xs font-semibold text-emerald-300 flex items-center gap-1.5">
                              <BrainCircuit className="w-4 h-4" /> Smart Answer Evaluation
                            </span>
                            <Badge variant="success" className="font-mono">
                              {Math.round((grade.similarity_score || 0) * 100)}% match (
                              {((grade.similarity_score || 0) * (q.max_marks || 5)).toFixed(2)} /{" "}
                              {q.max_marks || 5})
                            </Badge>
                          </div>
                          <p className="text-xs text-slate-300 flex items-center gap-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                            {grade.interpretation}
                          </p>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                )
              })}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
