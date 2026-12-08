import React, { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { registerWithEmail } from "@/services/firebaseClient"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import { UserPlus, AlertTriangle, Sparkles } from "lucide-react"

const SUBJECT_OPTIONS = [
  "Physics",
  "Chemistry",
  "Mathematics",
  "Biology",
  "Computer Science",
  "English",
  "Science",
  "Social Science",
]

export default function CreateAccountPage() {
  const { firebaseUser, configStatus, saveProfileAndSchedule, isBusy } = useApp()
  const navigate = useNavigate()

  const [name, setName] = useState("")
  const [email, setEmail] = useState(firebaseUser?.email || "")
  const [password, setPassword] = useState("")
  const [mobileNumber, setMobileNumber] = useState("")
  const [schoolName, setSchoolName] = useState("")
  const [gradeClass, setGradeClass] = useState("11")
  const [boardStream, setBoardStream] = useState("JEE")
  const [selectedSubjects, setSelectedSubjects] = useState([
    "Physics",
    "Chemistry",
    "Mathematics",
  ])
  const [isRepeater, setIsRepeater] = useState(false)
  const [daysRemaining, setDaysRemaining] = useState(45)
  const [dailyHours, setDailyHours] = useState(6)
  const [error, setError] = useState(null)

  const toggleSubject = (sub) => {
    setSelectedSubjects((prev) =>
      prev.includes(sub) ? prev.filter((s) => s !== sub) : [...prev, sub]
    )
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    try {
      let activeUser = firebaseUser
      if (!activeUser) {
        if (password.length < 6) {
          throw new Error("Password must be at least 6 characters.")
        }
        activeUser = await registerWithEmail(email, password)
      }

      await saveProfileAndSchedule(
        {
          name,
          email: email || activeUser.email,
          mobile_number: mobileNumber,
          school_name: schoolName,
          grade_class: gradeClass,
          board_stream: boardStream,
          selected_subjects: selectedSubjects,
          is_repeater: isRepeater,
          days_remaining: Number(daysRemaining),
          daily_hours: Number(dailyHours),
        },
        activeUser
      )

      navigate("/dashboard")
    } catch (err) {
      setError(err.message || "Failed to create student profile.")
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-10 space-y-6">
      <div className="text-center space-y-2">
        <Badge variant="glow">Student Onboarding</Badge>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          {firebaseUser ? "Complete Your Student Profile" : "Create Studify Account"}
        </h1>
        <p className="text-xs sm:text-sm text-slate-400 max-w-xl mx-auto">
          Set up your class, syllabus, subjects, and daily study time to build a personalized weightage-prioritized plan.
        </p>
      </div>

      {(!configStatus.firebase || !configStatus.supabase) && (
        <div className="p-4 rounded-xl bg-amber-950/35 border border-amber-500/40 text-xs text-amber-200 flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
          <span>
            Configure <code className="text-amber-300">VITE_FIREBASE_*</code> and{" "}
            <code className="text-amber-300">VITE_SUPABASE_*</code> in{" "}
            <code className="text-amber-300">frontend/.env</code> before creating an account.
          </span>
        </div>
      )}

      <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
        <form onSubmit={handleSubmit}>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <UserPlus className="w-5 h-5 text-emerald-400" />
              Account & Academic Details
            </CardTitle>
            <CardDescription>
              Used to select your canonical syllabus, subject weights, and daily study plan.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Full Name</label>
                <Input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Aarav Sharma"
                  required
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Email</label>
                <Input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@school.edu"
                  disabled={Boolean(firebaseUser)}
                  required
                />
              </div>

              {!firebaseUser && (
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-300">Password</label>
                  <Input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Minimum 6 characters"
                    required
                  />
                </div>
              )}

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Mobile Number</label>
                <Input
                  type="tel"
                  value={mobileNumber}
                  onChange={(e) => setMobileNumber(e.target.value)}
                  placeholder="+91 98XXXXXXXX"
                  required
                />
              </div>

              <div className="space-y-1.5 sm:col-span-2">
                <label className="text-xs font-semibold text-slate-300">School / Institute Name</label>
                <Input
                  type="text"
                  value={schoolName}
                  onChange={(e) => setSchoolName(e.target.value)}
                  placeholder="e.g. Kendriya Vidyalaya / Delhi Public School"
                  required
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Class</label>
                <Select value={gradeClass} onChange={(e) => setGradeClass(e.target.value)}>
                  {["6", "7", "8", "9", "10", "11", "12"].map((c) => (
                    <option key={c} value={c}>
                      Class {c}
                    </option>
                  ))}
                </Select>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">
                  Board / Stream / Entrance Track
                </label>
                <Select value={boardStream} onChange={(e) => setBoardStream(e.target.value)}>
                  <option value="CBSE">CBSE Board</option>
                  <option value="CISCE">CISCE (ICSE / ISC)</option>
                  <option value="JEE">JEE (Main & Advanced)</option>
                  <option value="NEET">NEET (UG Medical)</option>
                  <option value="NDA">NDA & NA Defence</option>
                </Select>
              </div>
            </div>

            {/* Subject Combo */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-300 block">
                Subject Combination (filters syllabus chapters scheduled)
              </label>
              <div className="flex flex-wrap gap-2">
                {SUBJECT_OPTIONS.map((sub) => {
                  const active = selectedSubjects.includes(sub)
                  return (
                    <button
                      key={sub}
                      type="button"
                      onClick={() => toggleSubject(sub)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-medium border cursor-pointer transition-colors ${
                        active
                          ? "bg-emerald-500/20 border-emerald-500 text-emerald-300"
                          : "bg-slate-950 border-slate-800 text-slate-400 hover:border-slate-700"
                      }`}
                    >
                      {sub}
                    </button>
                  )
                })}
              </div>
            </div>

            {/* Repeater Flag */}
            <label className="flex items-center gap-3 p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 cursor-pointer">
              <input
                type="checkbox"
                checked={isRepeater}
                onChange={(e) => setIsRepeater(e.target.checked)}
                className="h-4 w-4 accent-emerald-500 rounded"
              />
              <div className="text-xs">
                <span className="font-semibold text-white block">
                  Repeater / Dropper Student
                </span>
                <span className="text-slate-400">
                  Adapts AI test difficulty and diagnostic focus for repeat exam attempts.
                </span>
              </div>
            </label>

            {/* Time Remaining & Daily Budget */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <span className="font-semibold text-slate-300">Days Remaining:</span>
                  <span className="font-mono text-emerald-400">{daysRemaining} days</span>
                </div>
                <Slider
                  min={7}
                  max={180}
                  step={1}
                  value={daysRemaining}
                  onChange={(e) => setDaysRemaining(Number(e.target.value))}
                />
              </div>

              <div className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <span className="font-semibold text-slate-300">Daily Study Hours:</span>
                  <span className="font-mono text-emerald-400">{dailyHours}h / day</span>
                </div>
                <Slider
                  min={1}
                  max={12}
                  step={0.5}
                  value={dailyHours}
                  onChange={(e) => setDailyHours(Number(e.target.value))}
                />
              </div>
            </div>

            {error && (
              <div className="p-3 rounded-lg bg-rose-950/40 border border-rose-500/40 text-xs text-rose-300">
                {error}
              </div>
            )}
          </CardContent>

          <CardFooter className="border-t border-slate-800/80 pt-5 flex flex-wrap items-center justify-between gap-3">
            <Link to="/auth/login" className="text-xs text-slate-400 hover:text-emerald-400">
              Already have an account? Login
            </Link>
            <Button
              type="submit"
              variant="glow"
              disabled={isBusy}
              className="gap-2 min-h-[40px] w-full sm:w-auto"
            >
              <Sparkles className="w-4 h-4 fill-slate-950" />
              {isBusy ? "Creating & Scheduling..." : "Create Account & Generate Schedule"}
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
