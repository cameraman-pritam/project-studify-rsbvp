import React, { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import {
  User,
  ShieldCheck,
  CheckCircle2,
  HardDrive,
  Compass,
  ArrowRight,
  Sparkles
} from "lucide-react"

export default function AuthPage() {
  const { profile, updateProfile, regenerateTimeline } = useApp()
  const navigate = useNavigate()

  const [name, setName] = useState(profile.name || "")
  const [email, setEmail] = useState(profile.email || "")
  const [targetExam, setTargetExam] = useState(profile.targetExam || "jee")
  const [targetYear, setTargetYear] = useState(profile.targetYear || 2027)
  const [dailyHours, setDailyHours] = useState(profile.dailyHoursTarget || 6)
  const [savedSuccess, setSavedSuccess] = useState(false)

  const handleSaveProfile = (e) => {
    e?.preventDefault()
    updateProfile({
      name,
      email,
      targetExam,
      targetYear: Number(targetYear),
      dailyHoursTarget: Number(dailyHours),
    })
    regenerateTimeline({
      syllabusId: targetExam,
      dailyHours: Number(dailyHours),
    })
    setSavedSuccess(true)
    setTimeout(() => {
      setSavedSuccess(false)
      navigate("/dashboard")
    }, 800)
  }

  const handleApplyPreset = (pName, pExam, pYear, pHours) => {
    setName(pName)
    setTargetExam(pExam)
    setTargetYear(pYear)
    setDailyHours(pHours)
    updateProfile({
      name: pName,
      targetExam: pExam,
      targetYear: pYear,
      dailyHoursTarget: pHours,
    })
    regenerateTimeline({
      syllabusId: pExam,
      dailyHours: pHours,
    })
    setSavedSuccess(true)
    setTimeout(() => {
      setSavedSuccess(false)
      navigate("/dashboard")
    }, 600)
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-medium">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Local-First Identity • Zero Cloud Data Transmission</span>
        </div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">
          Student Profile & Study Parameters
        </h1>
        <p className="text-slate-400 text-sm max-w-lg mx-auto">
          In alignment with RSBVP privacy guidelines, all coursework schedules, test scores, and fatigue telemetry remain securely encrypted on your local hardware.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <button
          onClick={() => handleApplyPreset("Aarav Sharma", "jee", 2027, 7)}
          className="p-3 rounded-xl border border-slate-800 bg-slate-900/60 hover:border-emerald-500/50 text-left transition-all cursor-pointer"
        >
          <span className="text-[10px] font-mono text-emerald-400 block mb-1">Preset Demo 1</span>
          <h4 className="text-xs font-bold text-white">Aarav (JEE 2027)</h4>
          <p className="text-[11px] text-slate-400 mt-0.5">7h/day • Intensive Track</p>
        </button>

        <button
          onClick={() => handleApplyPreset("Priya Verma", "neet", 2027, 6)}
          className="p-3 rounded-xl border border-slate-800 bg-slate-900/60 hover:border-emerald-500/50 text-left transition-all cursor-pointer"
        >
          <span className="text-[10px] font-mono text-teal-400 block mb-1">Preset Demo 2</span>
          <h4 className="text-xs font-bold text-white">Priya (NEET 2027)</h4>
          <p className="text-[11px] text-slate-400 mt-0.5">6h/day • Biology Focus</p>
        </button>

        <button
          onClick={() => handleApplyPreset("Vikram Singh", "nda", 2026, 5)}
          className="p-3 rounded-xl border border-slate-800 bg-slate-900/60 hover:border-emerald-500/50 text-left transition-all cursor-pointer"
        >
          <span className="text-[10px] font-mono text-amber-400 block mb-1">Preset Demo 3</span>
          <h4 className="text-xs font-bold text-white">Vikram (NDA 2026)</h4>
          <p className="text-[11px] text-slate-400 mt-0.5">5h/day • Defence Service</p>
        </button>
      </div>

      <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
        <form onSubmit={handleSaveProfile}>
          <CardHeader>
            <CardTitle className="text-xl flex items-center gap-2">
              <User className="w-5 h-5 text-emerald-400" />
              Configure Custom Profile
            </CardTitle>
            <CardDescription>
              Customize your target exam velocity and daily commitment budget.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Student Name</label>
                <Input
                  type="text"
                  placeholder="e.g. Aarav Sharma"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Local Identifier / Email</label>
                <Input
                  type="email"
                  placeholder="student@offline.local"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Target Examination Track</label>
                <Select
                  value={targetExam}
                  onChange={(e) => setTargetExam(e.target.value)}
                >
                  <option value="jee">JEE Main & Advanced</option>
                  <option value="neet">NEET-UG Medical</option>
                  <option value="nda">NDA & NA Defence</option>
                  <option value="class-12">CBSE Class 12 Boards</option>
                  <option value="class-11">CBSE Class 11 Science</option>
                  <option value="class-10">CBSE Class 10 Foundation</option>
                </Select>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Target Year</label>
                <Select
                  value={targetYear}
                  onChange={(e) => setTargetYear(Number(e.target.value))}
                >
                  <option value={2026}>2026 Examination</option>
                  <option value={2027}>2027 Examination</option>
                  <option value={2028}>2028 Examination</option>
                </Select>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-300">Daily Study Hours Target:</span>
                <span className="font-mono font-bold text-emerald-400">{dailyHours} Hours / Day</span>
              </div>
              <Slider
                min={2}
                max={12}
                step={1}
                value={dailyHours}
                onChange={(e) => setDailyHours(Number(e.target.value))}
              />
              <p className="text-[11px] text-slate-500">
                The local C++ scheduler uses this budget to space out chapters without causing mental exhaustion.
              </p>
            </div>
          </CardContent>

          <CardFooter className="flex items-center justify-between border-t border-slate-800/80 pt-5">
            <span className="text-xs text-slate-500 font-mono">
              Saved automatically to browser storage
            </span>

            <Button type="submit" variant="glow" className="gap-2">
              {savedSuccess ? (
                <>
                  <CheckCircle2 className="w-4 h-4 text-emerald-950" />
                  Profile Saved & Synced!
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 fill-slate-950" />
                  Save & Regenerate Timeline
                </>
              )}
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
