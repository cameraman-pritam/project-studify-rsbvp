import React, { createContext, useContext, useState, useEffect } from "react"
import { generateLocalTimeline, recalibrateTimeline, checkBackendHealth, updateBKTState } from "@/services/crowApi"

const AppContext = createContext(null)

const INITIAL_PROFILE = {
  name: "Aarav Sharma",
  email: "aarav.rsbvp@studify.local",
  targetExam: "jee",
  targetYear: 2027,
  dailyHoursTarget: 6,
  durationMonths: 12,
  offDaysPerWeek: 1,
  streak: 14,
  cognitiveFatigueScore: 28,
  isDailyPracticeEnabled: true,
  dailyPracticeTime: "19:00",
}

export function AppProvider({ children }) {
  const [profile, setProfile] = useState(() => {
    const saved = localStorage.getItem("studify_profile")
    return saved ? JSON.parse(saved) : INITIAL_PROFILE
  })

  const [timeline, setTimeline] = useState(() => {
    const saved = localStorage.getItem("studify_timeline")
    if (saved) return JSON.parse(saved)
    return generateLocalTimeline({
      syllabusId: INITIAL_PROFILE.targetExam,
      durationMonths: INITIAL_PROFILE.durationMonths,
      dailyHours: INITIAL_PROFILE.dailyHoursTarget,
      offDaysPerWeek: INITIAL_PROFILE.offDaysPerWeek,
    })
  })

  const [bktSkills, setBktSkills] = useState(() => {
    const saved = localStorage.getItem("studify_bkt")
    return saved
      ? JSON.parse(saved)
      : {
          projectile_range: { pL: 0.82, pT: 0.15, pG: 0.2, pS: 0.1, label: "Projectile Motion & Resolution" },
          vector_dot_product: { pL: 0.74, pT: 0.15, pG: 0.2, pS: 0.1, label: "Vector Scalar & Cross Products" },
          linear_motion: { pL: 0.91, pT: 0.15, pG: 0.2, pS: 0.1, label: "1D Kinematics & Calculus" },
          relative_velocity: { pL: 0.65, pT: 0.15, pG: 0.2, pS: 0.1, label: "2D Relative Frame Velocity" },
          rotation_torque: { pL: 0.42, pT: 0.12, pG: 0.25, pS: 0.15, label: "Torque & Moment of Inertia (Deficit)" },
          organic_resonance: { pL: 0.58, pT: 0.14, pG: 0.2, pS: 0.1, label: "Resonance & Mesomeric Effects" },
        }
  })

  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    engine: "Checking C++ backend...",
    mode: "local",
  })

  const [recalibrationNotice, setRecalibrationNotice] = useState(null)

  useEffect(() => {
    localStorage.setItem("studify_profile", JSON.stringify(profile))
  }, [profile])

  useEffect(() => {
    localStorage.setItem("studify_timeline", JSON.stringify(timeline))
  }, [timeline])

  useEffect(() => {
    localStorage.setItem("studify_bkt", JSON.stringify(bktSkills))
  }, [bktSkills])

  useEffect(() => {
    checkBackendHealth().then((status) => {
      setBackendStatus(status)
    })
  }, [])

  const updateProfile = (updates) => {
    setProfile((prev) => {
      const next = { ...prev, ...updates }
      if (
        updates.targetExam !== undefined &&
        updates.targetExam !== prev.targetExam
      ) {
        const newTimeline = generateLocalTimeline({
          syllabusId: updates.targetExam,
          durationMonths: next.durationMonths,
          dailyHours: next.dailyHoursTarget,
          offDaysPerWeek: next.offDaysPerWeek,
        })
        setTimeline(newTimeline)
      }
      return next
    })
  }

  const regenerateTimeline = (opts = {}) => {
    const newTimeline = generateLocalTimeline({
      syllabusId: opts.syllabusId || profile.targetExam,
      durationMonths: opts.durationMonths || profile.durationMonths,
      dailyHours: opts.dailyHours || profile.dailyHoursTarget,
      offDaysPerWeek: opts.offDaysPerWeek || profile.offDaysPerWeek,
    })
    setTimeline(newTimeline)
  }

  const markTaskToggle = (dayNumber, taskId) => {
    setTimeline((prev) => {
      const updatedDays = prev.timelineDays.map((day) => {
        if (day.dayNumber !== dayNumber) return day
        const updatedTasks = day.tasks.map((task) => {
          if (task.id === taskId) {
            return { ...task, completed: !task.completed }
          }
          return task
        })
        return { ...day, tasks: updatedTasks }
      })
      return { ...prev, timelineDays: updatedDays }
    })
  }

  const simulateMissedDay = (dayNumber) => {
    const updated = recalibrateTimeline(timeline, { missedDays: 1 })
    setTimeline(updated)
    setRecalibrationNotice({
      title: "Schedule Recalibrated",
      message: `Day ${dayNumber} was unfulfilled. Genetic algorithm slotted deferred study blocks into upcoming focus slots without increasing daily fatigue.`,
      timestamp: new Date().toLocaleTimeString(),
    })
  }

  const triggerDiagnosticRecalibration = (deficitChapters = []) => {
    const updated = recalibrateTimeline(timeline, {
      missedDays: 0,
      testDeficitChapters: deficitChapters,
    })
    setTimeline(updated)
    setRecalibrationNotice({
      title: "Diagnostic Adaptation Applied",
      message: `Identified learning deficit in [${deficitChapters.join(", ")}]. Inserted DAG prerequisite backtracks.`,
      timestamp: new Date().toLocaleTimeString(),
    })
  }

  const recordPracticeResult = (results) => {
    setBktSkills((prev) => {
      const next = { ...prev }
      results.forEach(({ skillId, isCorrect }) => {
        if (next[skillId]) {
          next[skillId] = updateBKTState(next[skillId], isCorrect)
        }
      })
      return next
    })

    const incorrectSkills = results
      .filter((r) => !r.isCorrect)
      .map((r) => r.chapterName || r.skillId)

    if (incorrectSkills.length > 0) {
      triggerDiagnosticRecalibration(Array.from(new Set(incorrectSkills)))
    }
  }

  const clearNotice = () => setRecalibrationNotice(null)

  return (
    <AppContext.Provider
      value={{
        profile,
        updateProfile,
        timeline,
        regenerateTimeline,
        markTaskToggle,
        simulateMissedDay,
        triggerDiagnosticRecalibration,
        bktSkills,
        recordPracticeResult,
        backendStatus,
        recalibrationNotice,
        clearNotice,
      }}
    >
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error("useApp must be used within an AppProvider")
  }
  return context
}
