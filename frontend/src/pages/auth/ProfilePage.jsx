import React, { useState, useEffect } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import { User, LogOut, Save, FileUp } from "lucide-react"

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

export default function ProfilePage() {
  const {
    firebaseUser,
    profile,
    activeBlueprint,
    saveProfileAndSchedule,
    signOutUser,
    isBusy,
  } = useApp()
  const navigate = useNavigate()

  const [name, setName] = useState(profile?.name || "")
  const [mobileNumber, setMobileNumber] = useState(profile?.mobile_number || "")
  const [schoolName, setSchoolName] = useState(profile?.school_name || "")
  const [gradeClass, setGradeClass] = useState(profile?.grade_class || "11")
  const [boardStream, setBoardStream] = useState(profile?.board_stream || "JEE")
  const [selectedSubjects, setSelectedSubjects] = useState(
    profile?.selected_subjects || ["Physics", "Chemistry", "Mathematics"]
  )
  const [isRepeater, setIsRepeater] = useState(Boolean(profile?.is_repeater))
  const [daysRemaining, setDaysRemaining] = useState(profile?.days_remaining || 30)
  const [dailyHours, setDailyHours] = useState(profile?.daily_hours || 6)
  const [savedMsg, setSavedMsg] = useState(null)

  useEffect(() => {
    if (profile) {
      setName(profile.name || "")
      setMobileNumber(profile.mobile_number || "")
      setSchoolName(profile.school_name || "")
      setGradeClass(profile.grade_class || "11")
      setBoardStream(profile.board_stream || "JEE")
      setSelectedSubjects(profile.selected_subjects || [])
      setIsRepeater(Boolean(profile.is_repeater))
      setDaysRemaining(profile.days_remaining || 30)
      setDailyHours(profile.daily_hours || 6)
    }
  }, [profile])

  if (!firebaseUser) {
    return (
      <div className="max-w-xl mx-auto px-4 py-14 text-center space-y-4">
        <h1 className="text-2xl font-bold text-white">Not Signed In</h1>
        <p className="text-sm text-slate-400">
          Log in to your Studify account to view and edit your profile.
        </p>
        <div className="flex justify-center gap-3">
          <Link to="/auth/login">
            <Button variant="glow">Login</Button>
          </Link>
          <Link to="/auth/create-acc">
            <Button variant="outline">Create Account</Button>
          </Link>
        </div>
      </div>
    )
  }

  const toggleSubject = (sub) => {
    setSelectedSubjects((prev) =>
      prev.includes(sub) ? prev.filter((s) => s !== sub) : [...prev, sub]
    )
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setSavedMsg(null)
    await saveProfileAndSchedule({
      name,
      email: firebaseUser.email,
      mobile_number: mobileNumber,
      school_name: schoolName,
      grade_class: gradeClass,
      board_stream: boardStream,
      selected_subjects: selectedSubjects,
      is_repeater: isRepeater,
      days_remaining: Number(daysRemaining),
      daily_hours: Number(dailyHours),
    })
    setSavedMsg("Profile updated and study schedule regenerated.")
  }

  const handleSignOut = async () => {
    await signOutUser()
    navigate("/auth/login")
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Student Profile
          </h1>
          <p className="text-xs text-slate-400 font-mono mt-1">
            Account ID: {firebaseUser.uid}
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={handleSignOut} className="gap-2 border-slate-700">
          <LogOut className="w-4 h-4 text-rose-400" />
          Sign Out
        </Button>
      </div>

      {activeBlueprint && (
        <div className="p-4 rounded-xl bg-emerald-950/25 border border-emerald-500/40 flex flex-wrap items-center justify-between gap-3 text-xs">
          <div>
            <Badge variant="glow" className="mb-1">Active School Blueprint</Badge>
            <p className="text-slate-200 font-semibold">{activeBlueprint.title}</p>
          </div>
          <Link to="/materials/syllabus">
            <Button size="sm" variant="outline" className="gap-1.5">
              <FileUp className="w-3.5 h-3.5" />
              Manage Blueprints
            </Button>
          </Link>
        </div>
      )}

      <Card className="border-slate-800 bg-slate-900/80">
        <form onSubmit={handleSave}>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <User className="w-5 h-5 text-emerald-400" />
              Academic & Personal Profile
            </CardTitle>
            <CardDescription>Keep your academic profile and daily study budget up to date.</CardDescription>
          </CardHeader>

          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Full Name</label>
                <Input value={name} onChange={(e) => setName(e.target.value)} required />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Mobile Number</label>
                <Input
                  value={mobileNumber}
                  onChange={(e) => setMobileNumber(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1.5 sm:col-span-2">
                <label className="text-xs font-semibold text-slate-300">School Name</label>
                <Input
                  value={schoolName}
                  onChange={(e) => setSchoolName(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Class</label>
                <Select value={gradeClass} onChange={(e) => setGradeClass(e.target.value)}>
                  {["6", "7", "8", "9", "10", "11", "12"].map((c) => (
                    <option key={c} value={c}>Class {c}</option>
                  ))}
                </Select>
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300">Board / Stream</label>
                <Select value={boardStream} onChange={(e) => setBoardStream(e.target.value)}>
                  <option value="CBSE">CBSE Board</option>
                  <option value="CISCE">CISCE (ICSE / ISC)</option>
                  <option value="JEE">JEE (Main & Advanced)</option>
                  <option value="NEET">NEET (UG Medical)</option>
                  <option value="NDA">NDA & NA Defence</option>
                </Select>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-300 block">Subjects</label>
              <div className="flex flex-wrap gap-2">
                {SUBJECT_OPTIONS.map((sub) => {
                  const active = selectedSubjects.includes(sub)
                  return (
                    <button
                      key={sub}
                      type="button"
                      onClick={() => toggleSubject(sub)}
                      className={`px-3 py-1.5 rounded-lg text-xs border cursor-pointer ${
                        active
                          ? "bg-emerald-500/20 border-emerald-500 text-emerald-300"
                          : "bg-slate-950 border-slate-800 text-slate-400"
                      }`}
                    >
                      {sub}
                    </button>
                  )
                })}
              </div>
            </div>

            <label className="flex items-center gap-3 p-3 rounded-xl bg-slate-950/70 border border-slate-800 cursor-pointer text-xs">
              <input
                type="checkbox"
                checked={isRepeater}
                onChange={(e) => setIsRepeater(e.target.checked)}
                className="h-4 w-4 accent-emerald-500"
              />
              <span className="font-semibold text-slate-200">Repeater / Dropper Student</span>
            </label>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <span className="text-slate-300">Days Remaining:</span>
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
                  <span className="text-slate-300">Daily Hours:</span>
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

            {savedMsg && (
              <div className="p-3 rounded-lg bg-emerald-950/40 border border-emerald-500/40 text-xs text-emerald-300">
                {savedMsg}
              </div>
            )}
          </CardContent>

          <CardFooter className="border-t border-slate-800/80 pt-4 flex justify-end">
            <Button type="submit" variant="glow" disabled={isBusy} className="gap-2 min-h-[40px]">
              <Save className="w-4 h-4" />
              {isBusy ? "Saving..." : "Save Profile & Regenerate Schedule"}
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
