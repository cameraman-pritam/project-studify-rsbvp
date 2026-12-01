import React, { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { allSyllabi, getSyllabusById } from "@/data/syllabi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import {
  BookOpen,
  Search,
  CheckCircle2,
  Calendar,
  Layers,
  ArrowRight,
  Clock,
  Compass,
  Award
} from "lucide-react"

export default function SyllabusPage() {
  const { profile, updateProfile, regenerateTimeline } = useApp()
  const navigate = useNavigate()
  const [activeSyllabusId, setActiveSyllabusId] = useState(profile.targetExam || "jee")
  const [searchQuery, setSearchQuery] = useState("")

  const activeSyllabus = getSyllabusById(activeSyllabusId)

  const handleSelectTrack = (sId) => {
    setActiveSyllabusId(sId)
  }

  const handleAdoptAndGenerate = (sId) => {
    updateProfile({ targetExam: sId })
    regenerateTimeline({ syllabusId: sId })
    navigate("/timeline")
  }

  const filteredSubjects = activeSyllabus.subjects.map((sub) => {
    const matchingChapters = sub.chapters.filter((ch) => {
      if (!searchQuery) return true
      const q = searchQuery.toLowerCase()
      return (
        ch.name.toLowerCase().includes(q) ||
        ch.concepts.some((c) => c.toLowerCase().includes(q))
      )
    })
    return {
      ...sub,
      chapters: matchingChapters,
    }
  })

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-3xl font-extrabold text-white tracking-tight">
              Pre-Loaded Syllabus Directory
            </h1>
            <Badge variant="glow">6 Track Curriculums</Badge>
          </div>
          <p className="text-sm text-slate-400 mt-1">
            Browse full module breakdowns, conceptual dependency links, and exam weightages.
          </p>
        </div>

        <div className="w-full md:w-72">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
            <Input
              type="text"
              placeholder="Search concepts, chapters..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {allSyllabi.map((s) => {
          const isSelected = activeSyllabusId === s.id
          const isCurrentActive = profile.targetExam === s.id

          return (
            <button
              key={s.id}
              onClick={() => handleSelectTrack(s.id)}
              className={`p-3.5 rounded-xl border text-left transition-all cursor-pointer relative ${
                isSelected
                  ? "bg-slate-900 border-emerald-500 ring-2 ring-emerald-500/50 shadow-lg shadow-emerald-500/10"
                  : "bg-slate-900/50 border-slate-800 hover:border-slate-700 hover:bg-slate-900/80"
              }`}
            >
              {isCurrentActive && (
                <span className="absolute -top-1.5 -right-1.5 h-3 w-3 rounded-full bg-emerald-500 ring-4 ring-slate-950"></span>
              )}
              <span className="text-[10px] font-mono uppercase text-slate-500 block mb-1">
                {s.category}
              </span>
              <h4 className="text-xs font-bold text-slate-100 truncate">{s.name}</h4>
              <span className="text-[11px] text-emerald-400 font-mono mt-1 block">
                {s.totalChapters} Modules
              </span>
            </button>
          )
        })}
      </div>

      <Card className="border-slate-800 bg-slate-900/80 p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-2xl font-bold text-white">{activeSyllabus.name}</h2>
              {profile.targetExam === activeSyllabus.id && (
                <Badge variant="glow">Currently Enrolled Track</Badge>
              )}
            </div>
            <p className="text-xs text-slate-400 mt-1 max-w-2xl">{activeSyllabus.description}</p>
          </div>

          <Button
            variant="glow"
            onClick={() => handleAdoptAndGenerate(activeSyllabus.id)}
            className="gap-2 shrink-0"
          >
            <Calendar className="w-4 h-4 fill-slate-950" />
            Set as Active Track & Generate Timeline
          </Button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 font-mono text-xs text-slate-300">
          <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800">
            <span className="text-slate-500 block">Estimated Study Hours:</span>
            <span className="text-base font-bold text-emerald-400">{activeSyllabus.estimatedHours} Hours</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800">
            <span className="text-slate-500 block">Recommended Velocity:</span>
            <span className="text-base font-bold text-teal-300">{activeSyllabus.recommendedPace}</span>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800">
            <span className="text-slate-500 block">Competitive Target Benchmark:</span>
            <span className="text-base font-bold text-slate-100">{activeSyllabus.targetScore}</span>
          </div>
        </div>
      </Card>

      <div className="space-y-6">
        {filteredSubjects.map((subject) => (
          <div key={subject.id} className="space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-emerald-500"></span>
                {subject.name}
              </h3>
              <span className="text-xs text-slate-500 font-mono">
                {subject.chapters.length} Chapters Available
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {subject.chapters.map((ch) => (
                <Card
                  key={ch.id}
                  className="border-slate-800 bg-slate-900/60 p-4 space-y-3 hover:border-slate-700 transition-colors"
                >
                  <div className="flex items-start justify-between gap-2">
                    <h4 className="text-sm font-semibold text-slate-100">{ch.name}</h4>
                    <Badge variant="outline" className="text-[10px] shrink-0 font-mono">
                      {ch.weightage}
                    </Badge>
                  </div>

                  <div className="space-y-1">
                    <span className="text-[11px] font-semibold text-slate-400">Micro-Concepts:</span>
                    <ul className="text-xs text-slate-300 space-y-0.5 list-disc pl-4">
                      {ch.concepts.map((c, i) => (
                        <li key={i}>{c}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-500 font-mono">
                    <span>Est. {ch.hoursNeeded} Hours</span>
                    <span className="text-emerald-400 font-semibold">{ch.difficulty}</span>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
