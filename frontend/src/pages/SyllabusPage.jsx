import React, { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { fetchSyllabusDetail } from "@/services/crowApi"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { LoadingSpinner } from "@/components/common/LoadingSpinner"
import {
  Search,
  Calendar,
  GitFork,
} from "lucide-react"

export default function SyllabusPage() {
  const { profile, syllabi, updateProfile, generateSchedule, isLoading, isBusy } = useApp()
  const navigate = useNavigate()
  const [activeId, setActiveId] = useState(profile?.target_syllabus_id || "jee")
  const [detail, setDetail] = useState(null)
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [searchQuery, setSearchQuery] = useState("")

  useEffect(() => {
    if (profile?.target_syllabus_id && !activeId) {
      setActiveId(profile.target_syllabus_id)
    }
  }, [profile, activeId])

  useEffect(() => {
    if (!activeId) return
    let cancelled = false
    setLoadingDetail(true)
    fetchSyllabusDetail(activeId)
      .then((data) => {
        if (!cancelled) setDetail(data)
      })
      .catch(() => {
        if (!cancelled) setDetail(null)
      })
      .finally(() => {
        if (!cancelled) setLoadingDetail(false)
      })
    return () => {
      cancelled = true
    }
  }, [activeId])

  if (isLoading) {
    return <LoadingSpinner text="Loading canonical syllabi from Crow C++..." />
  }

  const handleAdoptAndGenerate = async (sId) => {
    await updateProfile({ target_syllabus_id: sId })
    await generateSchedule({ syllabus_id: sId })
    navigate("/timeline")
  }

  const q = searchQuery.trim().toLowerCase()
  const subjects = (detail?.subjects || []).map((sub) => {
    const chapters = (sub.chapters || []).filter((ch) => {
      if (!q) return true
      if (ch.name.toLowerCase().includes(q)) return true
      return (ch.topics || []).some(
        (tp) =>
          tp.name.toLowerCase().includes(q) ||
          (tp.concepts || []).some((co) => co.name.toLowerCase().includes(q))
      )
    })
    return { ...sub, chapters }
  })

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Static Syllabus Directory
            </h1>
            <Badge variant="glow">{syllabi.length} Loaded Tracks & Board Files</Badge>
          </div>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Canonical 5-level hierarchy (Syllabus → Subject → Chapter → Topic → Concept) served from the C++ backend without student-state mixing.
          </p>
        </div>

        <div className="w-full md:w-72 relative">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
          <Input
            type="text"
            placeholder="Search chapters, concepts..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      {/* Track Selector */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {syllabi.slice(0, 12).map((s) => {
          const isSelected = activeId === s.id
          const isCurrent = profile?.target_syllabus_id === s.id
          return (
            <button
              key={s.id}
              onClick={() => setActiveId(s.id)}
              className={`p-3 rounded-xl border text-left transition-all cursor-pointer relative ${
                isSelected
                  ? "bg-slate-900 border-emerald-500 ring-2 ring-emerald-500/40"
                  : "bg-slate-900/50 border-slate-800 hover:border-slate-700"
              }`}
            >
              {isCurrent && (
                <span className="absolute -top-1.5 -right-1.5 h-3 w-3 rounded-full bg-emerald-500 ring-4 ring-slate-950" />
              )}
              <span className="text-[10px] font-mono uppercase text-slate-500 block truncate">
                {s.board} • Cl {s.class}
              </span>
              <h4 className="text-xs font-bold text-slate-100 truncate mt-0.5">{s.name}</h4>
              <span className="text-[11px] text-emerald-400 font-mono mt-1 block">
                {s.concept_count} Concepts
              </span>
            </button>
          )
        })}
      </div>

      {loadingDetail ? (
        <LoadingSpinner text="Loading syllabus hierarchy..." />
      ) : detail ? (
        <div className="space-y-6">
          <Card className="border-slate-800 bg-slate-900/80 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1 min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-xl sm:text-2xl font-bold text-white">{detail.name}</h2>
                <Badge variant={detail.dag_valid ? "default" : "destructive"} className="gap-1">
                  <GitFork className="w-3 h-3" />
                  {detail.dag_valid ? "Valid Prerequisite DAG" : "DAG Error"}
                </Badge>
              </div>
              <p className="text-xs text-slate-400 font-mono">
                ID: {detail.id} • {detail.board} • {detail.topological_order?.length || 0} concepts in topological order
              </p>
            </div>
            <Button
              variant="glow"
              disabled={isBusy}
              onClick={() => handleAdoptAndGenerate(detail.id)}
              className="gap-2 shrink-0 min-h-[40px]"
            >
              <Calendar className="w-4 h-4 fill-slate-950" />
              Set Active & Generate Schedule
            </Button>
          </Card>

          {subjects.map((sub) => (
            <div key={sub.id} className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-bold text-white">{sub.name}</h3>
                <span className="text-xs text-slate-500 font-mono">
                  {sub.chapters.length} Chapters
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {sub.chapters.map((ch) => (
                  <Card key={ch.id} className="border-slate-800 bg-slate-900/60 p-4 space-y-2.5">
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-sm font-semibold text-slate-100">{ch.name}</h4>
                      <Badge variant="outline" className="text-[10px] font-mono shrink-0">
                        I={ch.derived_importance?.toFixed(2)}
                      </Badge>
                    </div>
                    <div className="space-y-2 text-xs text-slate-300">
                      {(ch.topics || []).map((tp) => (
                        <div key={tp.id} className="space-y-1">
                          <p className="text-[11px] font-semibold text-emerald-400">{tp.name}</p>
                          <ul className="list-disc pl-4 space-y-0.5 text-slate-300">
                            {(tp.concepts || []).map((co) => (
                              <li key={co.id}>{co.name}</li>
                            ))}
                          </ul>
                        </div>
                      ))}
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <Card className="p-6 text-center text-slate-400 text-sm">
          Select a syllabus to inspect its canonical concept tree.
        </Card>
      )}
    </div>
  )
}
