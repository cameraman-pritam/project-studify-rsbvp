import React, { createContext, useContext, useState, useEffect, useCallback } from "react"
import {
  checkBackendHealth,
  getAnswerModelStatus,
  fetchSyllabiList,
  fetchStudentProfile,
  saveStudentProfile,
  updateStudentAvailability,
  fetchCurrentSchedule,
  fetchScheduleHistory,
  generateBackendSchedule,
  recalculateBackendSchedule,
  toggleScheduledSession,
  submitAssessmentEvidence,
  recordStudySession,
  recordRevisionSession,
  fetchKnowledgeState,
  fetchStudentProgress,
} from "@/services/crowApi"

const AppContext = createContext(null)

const DEFAULT_PROFILE = {
  student_id: "student-default",
  name: "Aarav Sharma",
  email: "aarav.rsbvp@studify.local",
  target_syllabus_id: "jee",
  target_year: 2027,
  availability: {
    planning_days: 30,
    default_daily_hours: 6,
    off_days_per_week: 1,
    min_session_hours: 0.5,
    max_session_hours: 2.0,
    break_hours: 0.25,
    start_date: new Date().toISOString().slice(0, 10),
    custom_days: [],
    subject_deadlines_days: {},
  },
}

export function AppProvider({ children }) {
  const [studentId, setStudentId] = useState(
    () => localStorage.getItem("studify_student_id") || "student-default"
  )
  const [profile, setProfile] = useState(DEFAULT_PROFILE)
  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    server_ready: false,
    ann_ready: false,
    scheduling_engine_ready: false,
    database_ready: false,
    engine: "Connecting to Crow C++ backend...",
  })
  const [annStatus, setAnnStatus] = useState({ ready: false, status: "checking" })
  const [syllabi, setSyllabi] = useState([])
  const [schedule, setSchedule] = useState(null)
  const [scheduleHistory, setScheduleHistory] = useState([])
  const [knowledgeState, setKnowledgeState] = useState([])
  const [progressSummary, setProgressSummary] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isBusy, setIsBusy] = useState(false)
  const [backendError, setBackendError] = useState(null)
  const [recalibrationNotice, setRecalibrationNotice] = useState(null)

  useEffect(() => {
    localStorage.setItem("studify_student_id", studentId)
  }, [studentId])

  const refreshAll = useCallback(
    async (sid = studentId) => {
      setIsLoading(true)
      setBackendError(null)
      const health = await checkBackendHealth()
      setBackendStatus(health)

      if (!health.connected) {
        setBackendError(
          health.error || "Crow C++ backend is offline. Start the server on 127.0.0.1:8080."
        )
        setIsLoading(false)
        return
      }

      try {
        const [ansRes, sylRes, profRes, ksRes, progRes, histRes] =
          await Promise.all([
            getAnswerModelStatus().catch(() => ({ ready: false })),
            fetchSyllabiList(),
            fetchStudentProfile(sid),
            fetchKnowledgeState(sid),
            fetchStudentProgress(sid),
            fetchScheduleHistory(sid).catch(() => ({ versions: [] })),
          ])

        setAnnStatus(ansRes)
        setSyllabi(sylRes.syllabi || [])
        setProfile(profRes)
        setKnowledgeState(ksRes.concepts || [])
        setProgressSummary(progRes)
        setScheduleHistory(histRes.versions || [])

        try {
          const curSched = await fetchCurrentSchedule(sid)
          setSchedule(curSched)
        } catch (err) {
          if (err.status === 404) {
            // Generate initial schedule on fresh DB from the C++ engine
            const generated = await generateBackendSchedule({
              student_id: sid,
              syllabus_id: profRes.target_syllabus_id,
              availability: profRes.availability,
            })
            setSchedule(generated)
            const h2 = await fetchScheduleHistory(sid).catch(() => ({ versions: [] }))
            setScheduleHistory(h2.versions || [])
          } else {
            throw err
          }
        }
      } catch (err) {
        setBackendError(err.message || "Failed to load data from C++ backend.")
      } finally {
        setIsLoading(false)
      }
    },
    [studentId]
  )

  useEffect(() => {
    refreshAll(studentId)
  }, [refreshAll, studentId])

  const updateProfile = async (updates) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const payload = {
        student_id: studentId,
        name: updates.name ?? profile.name,
        email: updates.email ?? profile.email,
        target_syllabus_id:
          updates.target_syllabus_id ?? updates.targetExam ?? profile.target_syllabus_id,
        target_year: updates.target_year ?? updates.targetYear ?? profile.target_year,
        availability: updates.availability ?? profile.availability,
      }
      const saved = await saveStudentProfile(payload)
      setProfile(saved)
      return saved
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const generateSchedule = async (opts = {}) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const gen = await generateBackendSchedule({
        student_id: studentId,
        syllabus_id: opts.syllabus_id || profile.target_syllabus_id,
        availability: opts.availability || profile.availability,
      })
      setSchedule(gen)
      const [profRes, ksRes, progRes, histRes] = await Promise.all([
        fetchStudentProfile(studentId),
        fetchKnowledgeState(studentId),
        fetchStudentProgress(studentId),
        fetchScheduleHistory(studentId),
      ])
      setProfile(profRes)
      setKnowledgeState(ksRes.concepts || [])
      setProgressSummary(progRes)
      setScheduleHistory(histRes.versions || [])
      setRecalibrationNotice({
        title: `Schedule v${gen.version} Generated`,
        message: gen.feasibility?.summary || "Generated via C++ two-stage optimizer.",
      })
      return gen
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const recalculateSchedule = async (opts = {}) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const recal = await recalculateBackendSchedule({
        student_id: studentId,
        current_day_index: opts.current_day_index ?? 0,
        triggering_event: opts.triggering_event || "MANUAL_RECALIBRATION",
        ...(opts.availability ? { availability: opts.availability } : {}),
        ...(opts.daily_hours ? { daily_hours: opts.daily_hours } : {}),
      })
      setSchedule(recal)
      const histRes = await fetchScheduleHistory(studentId)
      setScheduleHistory(histRes.versions || [])
      setRecalibrationNotice({
        title: `Schedule Recalculated (v${recal.version})`,
        message: recal.diff?.explanation || "Future sessions recalculated.",
      })
      return recal
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const updateAvailability = async (availabilityUpdates) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const res = await updateStudentAvailability(studentId, availabilityUpdates)
      if (res.student) setProfile(res.student)
      if (res.schedule) {
        setSchedule(res.schedule)
        const histRes = await fetchScheduleHistory(studentId)
        setScheduleHistory(histRes.versions || [])
        setRecalibrationNotice({
          title: `Availability Updated (v${res.schedule.version})`,
          message: res.schedule.diff?.explanation || "Future sessions updated.",
        })
      }
      return res
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const toggleSessionCompletion = async (sessionId, completed) => {
    setBackendError(null)
    try {
      const updated = await toggleScheduledSession(studentId, sessionId, completed)
      setSchedule(updated)
      return updated
    } catch (err) {
      setBackendError(err.message)
      throw err
    }
  }

  const submitAssessment = async (assessment) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const res = await submitAssessmentEvidence(studentId, assessment)
      if (res.schedule) {
        setSchedule(res.schedule)
        setRecalibrationNotice({
          title: `Mastery Updated & Schedule v${res.schedule.version} Recalculated`,
          message:
            res.schedule.diff?.explanation ||
            "Bayesian Beta mastery updated and future sessions adapted.",
        })
      }
      const [ksRes, progRes, histRes] = await Promise.all([
        fetchKnowledgeState(studentId),
        fetchStudentProgress(studentId),
        fetchScheduleHistory(studentId),
      ])
      setKnowledgeState(ksRes.concepts || [])
      setProgressSummary(progRes)
      setScheduleHistory(histRes.versions || [])
      return res
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const logStudySession = async (session) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const res = await recordStudySession(studentId, session)
      const [ksRes, progRes, curSched] = await Promise.all([
        fetchKnowledgeState(studentId),
        fetchStudentProgress(studentId),
        fetchCurrentSchedule(studentId).catch(() => schedule),
      ])
      setKnowledgeState(ksRes.concepts || [])
      setProgressSummary(progRes)
      if (curSched) setSchedule(curSched)
      return res
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const logRevision = async (revision) => {
    setIsBusy(true)
    setBackendError(null)
    try {
      const res = await recordRevisionSession(studentId, revision)
      const [ksRes, progRes] = await Promise.all([
        fetchKnowledgeState(studentId),
        fetchStudentProgress(studentId),
      ])
      setKnowledgeState(ksRes.concepts || [])
      setProgressSummary(progRes)
      return res
    } catch (err) {
      setBackendError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const clearNotice = () => setRecalibrationNotice(null)

  return (
    <AppContext.Provider
      value={{
        studentId,
        setStudentId,
        profile,
        updateProfile,
        backendStatus,
        annStatus,
        syllabi,
        schedule,
        scheduleHistory,
        knowledgeState,
        progressSummary,
        isLoading,
        isBusy,
        backendError,
        refreshAll,
        generateSchedule,
        recalculateSchedule,
        updateAvailability,
        toggleSessionCompletion,
        submitAssessment,
        logStudySession,
        logRevision,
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
