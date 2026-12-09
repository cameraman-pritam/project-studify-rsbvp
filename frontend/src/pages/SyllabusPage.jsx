import React, { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { fetchSyllabusDetail } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Progress } from "@/components/ui/progress"
import {
  FileUp,
  BookOpen,
  Layers,
  CheckCircle2,
  Sparkles,
  AlertTriangle,
  Database,
  ArrowRight,
} from "lucide-react"

export default function SyllabusPage() {
  const {
    firebaseUser,
    profile,
    syllabi,
    blueprints,
    activeBlueprint,
    schedule,
    configStatus,
    isBusy,
    uploadAndActivateBlueprint,
    activateSavedBlueprint,
  } = useApp()

  const [selectedFile, setSelectedFile] = useState(null)
  const [blueprintTitle, setBlueprintTitle] = useState("")
  const [uploadError, setUploadError] = useState("")
  const [uploadSuccess, setUploadSuccess] = useState("")
  const [previewSyllabusId, setPreviewSyllabusId] = useState("")
  const [canonicalDetail, setCanonicalDetail] = useState(null)

  const targetId =
    previewSyllabusId || profile?.target_syllabus_id || syllabi[0]?.id || "jee"

  useEffect(() => {
    if (!targetId || activeBlueprint?.parsed_syllabus) return
    let active = true
    fetchSyllabusDetail(targetId)
      .then((res) => {
        if (active) setCanonicalDetail(res)
      })
      .catch(() => {})
    return () => {
      active = false
    }
  }, [targetId, activeBlueprint])

  const handleUploadBlueprint = async (e) => {
    e.preventDefault()
    setUploadError("")
    setUploadSuccess("")
    if (!firebaseUser || !profile) {
      setUploadError("Please sign in and complete your profile before uploading a school blueprint.")
      return
    }
    if (!selectedFile) {
      setUploadError("Choose a PDF, JSON, CSV, or Image school blueprint file.")
      return
    }
    try {
      const bp = await uploadAndActivateBlueprint(
        selectedFile,
        blueprintTitle.trim() || selectedFile.name
      )
      setUploadSuccess(
        `Uploaded & activated '${bp.title}'. Your study schedule has been regenerated.`
      )
      setSelectedFile(null)
      setBlueprintTitle("")
    } catch (err) {
      setUploadError(err.message || "Failed to parse or upload blueprint.")
    }
  }

  const activeStructure = activeBlueprint?.parsed_syllabus || canonicalDetail
  const analysesByConcept = new Map(
    (schedule?.concept_analyses || []).map((ca) => [ca.concept_id, ca])
  )

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <Badge variant="purple">Curriculum &amp; Weightage</Badge>
            {activeBlueprint ? (
              <Badge variant="success">Active Blueprint: {activeBlueprint.title}</Badge>
            ) : (
              <Badge variant="outline">
                Canonical Syllabus: {(targetId || "jee").toUpperCase()}
              </Badge>
            )}
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            Syllabus &amp; School Blueprint Manager
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Inspect chapter weightages from your built-in syllabus, or optionally upload your school exam blueprint (PDF, Image, CSV, or JSON) to customize priorities.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link to="/materials/dpp">
            <Button variant="outline" size="sm">
              Generate DPP
            </Button>
          </Link>
          <Link to="/timeline">
            <Button variant="glow" size="sm">
              Open Schedule <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
            </Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: School Blueprint Upload + Saved Blueprints */}
        <div className="lg:col-span-5 space-y-6">
          <Card className="border-slate-800 bg-slate-900/75">
            <CardHeader>
              <CardTitle className="flex items-center justify-between gap-2 text-lg">
                <span className="flex items-center gap-2">
                  <FileUp className="w-4 h-4 text-emerald-400" /> Upload School Blueprint
                </span>
                <Badge variant="outline" className="text-[11px]">Optional</Badge>
              </CardTitle>
              <CardDescription>
                Optional: upload a JSON, CSV, PDF, or Image school blueprint if your school follows custom chapter weightages. Otherwise, Studify uses your built-in syllabus automatically.
              </CardDescription>
            </CardHeader>
            <CardContent>
              {!configStatus.supabase && (
                <div className="mb-3 p-3 rounded-xl border border-amber-500/30 bg-amber-950/20 text-xs text-amber-200 flex items-start gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                  <span>Cloud storage setup required to save uploaded blueprints.</span>
                </div>
              )}

              {uploadError && (
                <div className="mb-3 p-3 rounded-xl border border-rose-500/30 bg-rose-500/10 text-xs text-rose-200">
                  {uploadError}
                </div>
              )}

              {uploadSuccess && (
                <div className="mb-3 p-3 rounded-xl border border-emerald-500/30 bg-emerald-950/30 text-xs text-emerald-200 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                  <span>{uploadSuccess}</span>
                </div>
              )}

              <form onSubmit={handleUploadBlueprint} className="space-y-4">
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                    Blueprint Title
                  </label>
                  <Input
                    value={blueprintTitle}
                    onChange={(e) => setBlueprintTitle(e.target.value)}
                    placeholder="e.g. Pre-Board Term 2 School Blueprint"
                  />
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                    Blueprint File (PDF / Image / CSV / JSON)
                  </label>
                  <input
                    type="file"
                    accept=".pdf,.json,.csv,.png,.jpg,.jpeg,.webp"
                    onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                    className="block w-full text-xs text-slate-300 file:mr-3 file:py-2 file:px-3.5 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-emerald-500/15 file:text-emerald-300 hover:file:bg-emerald-500/25 border border-slate-700 rounded-xl p-1.5 bg-slate-950"
                  />
                  {selectedFile && (
                    <p className="text-[11px] text-slate-400 mt-1">
                      Selected: {selectedFile.name} ({Math.round(selectedFile.size / 1024)} KB)
                    </p>
                  )}
                </div>

                <Button
                  type="submit"
                  variant="glow"
                  className="w-full"
                  disabled={isBusy || !firebaseUser}
                >
                  <Sparkles className="w-4 h-4 mr-2" />
                  {isBusy ? "Parsing & Scheduling..." : "Upload & Activate Blueprint"}
                </Button>
                {!firebaseUser && (
                  <p className="text-[11px] text-slate-400 text-center">
                    <Link to="/auth/login" className="text-emerald-400 underline">
                      Sign in
                    </Link>{" "}
                    to upload and activate custom school blueprints.
                  </p>
                )}
              </form>
            </CardContent>
          </Card>

          <Card className="border-slate-800 bg-slate-900/75">
            <CardHeader>
              <CardTitle className="text-base flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <Database className="w-4 h-4 text-sky-400" /> Saved Blueprints &amp; Syllabi
                </span>
                <Badge variant="outline">{blueprints.length}</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {profile && (
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => activateSavedBlueprint(null)}
                  className={`w-full text-left p-3 rounded-xl border transition-colors ${
                    !activeBlueprint
                      ? "border-emerald-500/50 bg-emerald-950/20"
                      : "border-slate-800 bg-slate-950/60 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-white">
                      Canonical {profile.board_stream} (Class {profile.grade_class})
                    </span>
                    {!activeBlueprint && (
                      <Badge variant="success" className="text-[10px]">
                        Active
                      </Badge>
                    )}
                  </div>
                  <div className="text-[11px] text-slate-400 mt-0.5">
                    Built-in weighted curriculum
                  </div>
                </button>
              )}

              {blueprints.map((bp) => {
                const isActive = activeBlueprint?.id === bp.id
                return (
                  <button
                    key={bp.id}
                    type="button"
                    disabled={isBusy}
                    onClick={() => activateSavedBlueprint(bp)}
                    className={`w-full text-left p-3 rounded-xl border transition-colors ${
                      isActive
                        ? "border-emerald-500/50 bg-emerald-950/20"
                        : "border-slate-800 bg-slate-950/60 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-white truncate">
                        {bp.title}
                      </span>
                      {isActive && (
                        <Badge variant="success" className="text-[10px] shrink-0">
                          Active
                        </Badge>
                      )}
                    </div>
                    <div className="text-[11px] text-slate-400 mt-0.5 truncate">
                      {bp.file_name} ({bp.file_type})
                    </div>
                  </button>
                )
              })}

              {syllabi.length > 0 && !activeBlueprint && (
                <div className="pt-2 border-t border-slate-800 space-y-2">
                  <div className="text-[11px] uppercase tracking-wider text-slate-500 font-semibold">
                    Inspect Built-in Syllabi
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {syllabi.map((s) => (
                      <Button
                        key={s.id}
                        size="sm"
                        variant={targetId === s.id ? "glow" : "outline"}
                        onClick={() => setPreviewSyllabusId(s.id)}
                      >
                        {s.id.toUpperCase()}
                      </Button>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right: Chapter Weightages & Importance/Priority Breakdown */}
        <div className="lg:col-span-7 space-y-4">
          {!activeStructure ? (
            <Card className="border-slate-800 bg-slate-900/60 p-8 text-center space-y-2">
              <BookOpen className="w-10 h-10 text-slate-600 mx-auto" />
              <h2 className="text-lg font-bold text-white">No Syllabus Loaded</h2>
              <p className="text-xs sm:text-sm text-slate-400">
                Select a syllabus or upload a school blueprint on the left.
              </p>
            </Card>
          ) : (
            <>
              <Card className="border-slate-800 bg-slate-900/70">
                <CardHeader className="pb-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <CardTitle className="text-lg">
                        {activeStructure.name || activeBlueprint?.title || "Active Curriculum"}
                      </CardTitle>
                      <CardDescription>
                        Subjects: {(activeStructure.subjects || []).map((s) => s.name).join(", ")}
                      </CardDescription>
                    </div>
                    <Badge variant="outline">
                      {(activeStructure.subjects || []).length} Subjects
                    </Badge>
                  </div>
                </CardHeader>
              </Card>

              {(activeStructure.subjects || [])
                .filter((subj) => {
                  const sel = profile?.selected_subjects
                  if (!Array.isArray(sel) || sel.length === 0) return true
                  return sel.some(
                    (s) => s.toLowerCase() === (subj.name || "").toLowerCase()
                  )
                })
                .map((subj) => (
                  <Card key={subj.id || subj.name} className="border-slate-800 bg-slate-900/80">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-base flex items-center justify-between gap-2">
                        <span className="flex items-center gap-2">
                          <Layers className="w-4 h-4 text-violet-400" /> {subj.name}
                        </span>
                        <Badge variant="purple">
                          {(subj.chapters || []).length} Chapters
                        </Badge>
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {(subj.chapters || []).map((ch) => (
                        <div
                          key={ch.id || ch.name}
                          className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2.5"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-sm font-semibold text-white">
                              {ch.name}
                            </span>
                            <Badge variant="outline" className="font-mono text-[11px]">
                              Weightage {Math.round((ch.weightage ?? 0.5) * 100)}%
                            </Badge>
                          </div>

                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                            {(ch.concepts || []).map((c) => {
                              const cId = c.id || c.concept_id
                              const ca = analysesByConcept.get(cId)
                              const imp = Math.round(
                                (ca?.academic_importance ?? c.importance ?? ch.weightage ?? 0.5) *
                                  100
                              )
                              const prio = ca ? Math.round((ca.learning_priority || 0) * 100) : null
                              const norm = ca
                                ? Math.round((ca.normalized_priority_importance || 0) * 100)
                                : null
                              const mastery = ca
                                ? Math.round((ca.current_mastery || 0) * 100)
                                : null

                              return (
                                <div
                                  key={cId}
                                  className="p-2.5 rounded-lg border border-slate-800/80 bg-slate-900/60 space-y-1.5"
                                >
                                  <div className="flex items-center justify-between gap-2">
                                    <span className="text-xs font-medium text-slate-200 truncate">
                                      {c.name}
                                    </span>
                                    <Badge variant="default" className="text-[10px] font-mono shrink-0">
                                      Imp {imp}%
                                    </Badge>
                                  </div>
                                  {ca ? (
                                    <>
                                      <Progress value={norm ?? imp} />
                                      <div className="flex justify-between text-[10px] font-mono text-slate-400">
                                        <span>Prio {prio}%</span>
                                        <span>Norm {norm}%</span>
                                        <span>Mastery {mastery}%</span>
                                      </div>
                                    </>
                                  ) : (
                                    <div className="text-[10px] text-slate-500 font-mono">
                                      Est. {c.estimated_hours ?? 2}h · Difficulty{" "}
                                      {Math.round((c.difficulty ?? 0.5) * 100)}%
                                    </div>
                                  )}
                                </div>
                              )
                            })}
                          </div>
                        </div>
                      ))}
                    </CardContent>
                  </Card>
                ))}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
