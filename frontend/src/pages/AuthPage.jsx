import React, { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { User, ShieldCheck, CheckCircle2, Sparkles } from "lucide-react"

export default function AuthPage() {
  const { profile, syllabi, updateProfile, generateSchedule, setStudentId, isBusy } = useApp()
  const navigate = useNavigate()

  const [name, setName] = useState(profile?.name || "Aarav Sharma")
  const [email, setEmail] = useState(profile?.email || "aarav.rsbvp@studify.local")
  const [targetSyllabus, setTargetSyllabus] = useState(profile?.target_syllabus_id || "jee")
  const [targetYear, setTargetYear] = useState(profile?.target_year || 2027)
  const [dailyHours, setDailyHours] = useState(profile?.availability?.default_daily_hours || 6)
  const [savedSuccess, setSavedSuccess] = useState(false)

  useEffect(() => {
    if (profile) {
      setName(profile.name || "")
      setEmail(profile.email || "")
      setTargetSyllabus(profile.target_syllabus_id || "jee")
      setTargetYear(profile.target_year || 2027)
      setDailyHours(profile.availability?.default_daily_hours || 6)
    }
  }, [profile])

  const handleSaveProfile = async (e) => {
    e?.preventDefault()
    const nextAvail = {
      ...(profile?.availability || {}),
      default_daily_hours: Number(dailyHours),
    }
    await updateProfile({
      name,
      email,
      target_syllabus_id: targetSyllabus,
      target_year: Number(targetYear),
      availability: nextAvail,
    })
    await generateSchedule({
      syllabus_id: targetSyllabus,
      availability: nextAvail,
    })
    setSavedSuccess(true)
    setTimeout(() => {
      setSavedSuccess(false)
      navigate("/dashboard")
    }, 600)
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12 space-y-6">
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-medium">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>SQLite Local Persistence • C++ Backend Owned</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          Student Profile & Availability
        </h1>
        <p className="text-slate-400 text-xs sm:text-sm max-w-lg mx-auto">
          Student profiles, availability budgets, and schedules are persisted durably in SQLite via the Crow C++ API.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {[
          { id: "student-default", label: "Aarav (JEE)", sub: "Track: jee" },
          { id: "student-neet", label: "Priya (NEET)", sub: "Track: neet" },
          { id: "student-nda", label: "Vikram (NDA)", sub: "Track: nda" },
        ].map((preset) => (
          <button
            key={preset.id}
            type="button"
            onClick={() => setStudentId(preset.id)}
            className="p-3 rounded-xl border border-slate-800 bg-slate-900/60 hover:border-emerald-500/50 text-left transition-all cursor-pointer"
          >
            <span className="text-[10px] font-mono text-emerald-400 block">Profile Switch</span>
            <h4 className="text-xs font-bold text-white mt-0.5">{preset.label}</h4>
            <p className="text-[11px] text-slate-400">{preset.sub}</p>
          </button>
        ))}
      </div>

      <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
        <form onSubmit={handleSaveProfile}>
          <CardHeader>
            <CardTitle className="text-xl flex items-center gap-2">
              <User className="w-5 h-5 text-emerald-400" />
              Edit Active Student Profile
            </CardTitle>
            <CardDescription>
              Updates backend student record and regenerates adaptive timetable.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Student Name</label>
                <Input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Email / Identifier</label>
                <Input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Target Syllabus</label>
                <Select
                  value={targetSyllabus}
                  onChange={(e) => setTargetSyllabus(e.target.value)}
                >
                  {syllabi.length > 0 ? (
                    syllabi.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.name}
                      </option>
                    ))
                  ) : (
                    <>
                      <option value="jee">JEE (Main & Advanced)</option>
                      <option value="neet">NEET (UG Medical)</option>
                      <option value="nda">NDA & NA</option>
                    </>
                  )}
                </Select>
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Target Year</label>
                <Select
                  value={targetYear}
                  onChange={(e) => setTargetYear(Number(e.target.value))}
                >
                  <option value={2026}>2026</option>
                  <option value={2027}>2027</option>
                  <option value={2028}>2028</option>
                </Select>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-300">Daily Study Hours Budget:</span>
                <span className="font-mono font-bold text-emerald-400">{dailyHours} Hours / Day</span>
              </div>
              <Slider
                min={1}
                max={12}
                step={0.5}
                value={dailyHours}
                onChange={(e) => setDailyHours(Number(e.target.value))}
              />
            </div>
          </CardContent>

          <CardFooter className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-5">
            <span className="text-xs text-slate-500 font-mono">
              Persisted in SQLite via Crow C++
            </span>
            <Button type="submit" disabled={isBusy} variant="glow" className="gap-2 min-h-[40px]">
              {savedSuccess ? (
                <>
                  <CheckCircle2 className="w-4 h-4 text-emerald-950" />
                  Saved!
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 fill-slate-950" />
                  {isBusy ? "Saving..." : "Save & Generate Schedule"}
                </>
              )}
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
