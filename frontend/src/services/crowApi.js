import { getAllChaptersForSyllabus } from "@/data/syllabi"

export const API_ORIGIN = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8080"
).replace(/\/+$/, "")

export const CROW_API_BASE = `${API_ORIGIN}/api/v1`

async function apiRequest(path, options = {}) {
  const url = `${CROW_API_BASE}${path}`
  const config = {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    signal: options.signal || AbortSignal.timeout(options.timeoutMs || 15000),
    ...options,
  }

  let res
  try {
    res = await fetch(url, config)
  } catch (err) {
    const error = new Error(
      `Cannot reach Crow C++ backend at ${API_ORIGIN}: ${err?.message || "Network error"}`
    )
    error.code = "BACKEND_UNREACHABLE"
    throw error
  }

  const contentType = res.headers.get("content-type") || ""
  const data = contentType.includes("application/json")
    ? await res.json().catch(() => ({}))
    : await res.text().catch(() => "")

  if (!res.ok) {
    const msg =
      data?.error?.message ||
      data?.message ||
      `Backend request failed with HTTP ${res.status}`
    const error = new Error(msg)
    error.status = res.status
    error.code = data?.error?.code || `HTTP_${res.status}`
    error.details = data
    throw error
  }

  return data
}

// ============================================================================
// System & ANN Endpoints
// ============================================================================

export async function checkBackendHealth() {
  const started = performance.now()
  try {
    const data = await apiRequest("/health", { method: "GET", timeoutMs: 2500 })
    const latencyMs = Math.max(1, Math.round(performance.now() - started))
    return {
      connected: true,
      latencyMs,
      ...data,
    }
  } catch (err) {
    return {
      connected: false,
      server_ready: false,
      ann_ready: false,
      scheduling_engine_ready: false,
      database_ready: false,
      engine: "Disconnected (Backend Offline)",
      error: err.message,
      mode: "offline",
    }
  }
}

export function getBackendInfo() {
  return apiRequest("/info", { method: "GET" })
}

export function getAnswerModelStatus() {
  return apiRequest("/answers/status", { method: "GET" })
}

export function compareAnswersWithAnn({ referenceAnswer, studentAnswer }) {
  return apiRequest("/answers/compare", {
    method: "POST",
    body: JSON.stringify({
      reference_answer: referenceAnswer,
      student_answer: studentAnswer,
    }),
  })
}

// ============================================================================
// Syllabus Endpoints
// ============================================================================

export function fetchSyllabiList() {
  return apiRequest("/syllabi", { method: "GET" })
}

export function fetchSyllabusDetail(syllabusId) {
  return apiRequest(`/syllabi/${encodeURIComponent(syllabusId)}`, { method: "GET" })
}

// ============================================================================
// Student, Availability, Assessments, Sessions, Progress
// ============================================================================

export function fetchStudentProfile(studentId = "student-default") {
  return apiRequest(`/students/${encodeURIComponent(studentId)}`, { method: "GET" })
}

export function saveStudentProfile(payload) {
  return apiRequest("/students", {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export function updateStudentAvailability(studentId, availability) {
  return apiRequest(`/students/${encodeURIComponent(studentId)}/availability`, {
    method: "PUT",
    body: JSON.stringify(availability),
  })
}

export function submitAssessmentEvidence(studentId, assessment) {
  return apiRequest(`/students/${encodeURIComponent(studentId)}/assessments`, {
    method: "POST",
    body: JSON.stringify(assessment),
  })
}

export function recordStudySession(studentId, session) {
  return apiRequest(`/students/${encodeURIComponent(studentId)}/sessions`, {
    method: "POST",
    body: JSON.stringify(session),
  })
}

export function recordRevisionSession(studentId, revision) {
  return apiRequest(`/students/${encodeURIComponent(studentId)}/revisions`, {
    method: "POST",
    body: JSON.stringify(revision),
  })
}

export function fetchKnowledgeState(studentId, syllabusId) {
  const qs = syllabusId ? `?syllabus_id=${encodeURIComponent(syllabusId)}` : ""
  return apiRequest(`/students/${encodeURIComponent(studentId)}/knowledge-state${qs}`, {
    method: "GET",
  })
}

export function fetchStudentProgress(studentId) {
  return apiRequest(`/students/${encodeURIComponent(studentId)}/progress`, {
    method: "GET",
  })
}

export function evaluateKnowledgeStatesWithBackend(payload) {
  return apiRequest("/knowledge-state/evaluate", {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

// ============================================================================
// Scheduling Endpoints
// ============================================================================

export function generateBackendSchedule(payload) {
  return apiRequest("/schedules/generate", {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export function recalculateBackendSchedule(payload) {
  return apiRequest("/schedules/recalculate", {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export function fetchCurrentSchedule(studentId = "student-default") {
  return apiRequest(
    `/schedules/current?student_id=${encodeURIComponent(studentId)}`,
    { method: "GET" }
  )
}

export function fetchScheduleHistory(studentId = "student-default") {
  return apiRequest(
    `/schedules/history?student_id=${encodeURIComponent(studentId)}`,
    { method: "GET" }
  )
}

export function validateBackendSchedule(studentId = "student-default") {
  return apiRequest("/schedules/validate", {
    method: "POST",
    body: JSON.stringify({ student_id: studentId }),
  })
}

export function toggleScheduledSession(studentId, sessionId, completed) {
  return apiRequest("/schedules/sessions/toggle", {
    method: "POST",
    body: JSON.stringify({
      student_id: studentId,
      session_id: sessionId,
      ...(completed !== undefined ? { completed } : {}),
    }),
  })
}

// ============================================================================
// Legacy helper utilities preserved for pure offline unit tests
// ============================================================================

export function generateLocalTimeline({ syllabusId, durationMonths = 12, dailyHours = 6, offDaysPerWeek = 1 }) {
  const chapters = getAllChaptersForSyllabus(syllabusId)
  const totalDays = durationMonths * 30
  const activeStudyDays = Math.floor(totalDays * ((7 - offDaysPerWeek) / 7))
  const totalSyllabusHours = chapters.reduce((sum, ch) => sum + ch.hoursNeeded, 0)
  const availableStudyHours = activeStudyDays * dailyHours

  const timelineDays = []
  let chapterIndex = 0
  let chapterRemainingHours = chapters[0]?.hoursNeeded || 10
  const startDate = new Date()

  for (let i = 0; i < totalDays; i++) {
    const currentDate = new Date(startDate)
    currentDate.setDate(startDate.getDate() + i)
    const isRestDay = (i % 7) >= (7 - offDaysPerWeek)

    if (isRestDay) {
      timelineDays.push({
        dayNumber: i + 1,
        date: currentDate.toISOString().split("T")[0],
        isRestDay: true,
        hoursAllocated: 0,
        tasks: [],
        status: "pending",
      })
      continue
    }

    let dailyAllocated = 0
    const tasks = []

    while (dailyAllocated < dailyHours && chapterIndex < chapters.length) {
      const currentChapter = chapters[chapterIndex]
      const hoursToTake = Math.min(dailyHours - dailyAllocated, chapterRemainingHours)
      tasks.push({
        id: `task-${i}-${tasks.length}`,
        chapterId: currentChapter.id,
        chapterName: currentChapter.name,
        subjectName: currentChapter.subjectName,
        subjectId: currentChapter.subjectId,
        concept: currentChapter.concepts[0],
        allocatedHours: hoursToTake,
        completed: false,
      })
      dailyAllocated += hoursToTake
      chapterRemainingHours -= hoursToTake
      if (chapterRemainingHours <= 0) {
        chapterIndex++
        if (chapterIndex < chapters.length) {
          chapterRemainingHours = chapters[chapterIndex].hoursNeeded
        }
      }
    }

    timelineDays.push({
      dayNumber: i + 1,
      date: currentDate.toISOString().split("T")[0],
      isRestDay: false,
      hoursAllocated: dailyAllocated,
      tasks,
      status: i === 0 ? "active" : "pending",
    })
  }

  return {
    syllabusId,
    durationMonths,
    dailyHours,
    totalDays,
    totalSyllabusHours,
    availableStudyHours,
    timelineDays,
    calibrationVersion: 1,
  }
}

export function recalibrateTimeline(currentTimeline, { missedDays = 1, testDeficitChapters = [] }) {
  if (!currentTimeline || !currentTimeline.timelineDays) return currentTimeline
  return {
    ...currentTimeline,
    calibrationVersion: (currentTimeline.calibrationVersion || 1) + 1,
    recalibrationReason: missedDays > 0
      ? `Recalibrated for ${missedDays} unstudied day(s).`
      : `Recalibrated for ${testDeficitChapters.join(", ")}.`,
  }
}

export function generateAlgorithmicQuestions(subject = "Physics", chapterName = "Kinematics & Vectors") {
  const seed = Math.floor(Math.random() * 10) + 1
  const u = seed * 4
  const theta = 30
  const g = 10
  const rangeVal = Math.round((u * u * Math.sin((2 * theta * Math.PI) / 180)) / g)

  return [
    {
      id: `q-algo-1-${Date.now()}`,
      chapter: chapterName,
      subject,
      type: "mcq",
      difficulty: "Medium",
      bktSkill: "projectile_range",
      question: `A particle is projected from horizontal ground with initial velocity ${u} m/s at an angle of ${theta}° to the horizontal. Taking g = 10 m/s², what is the horizontal range of the projectile?`,
      options: [
        `${rangeVal} m`,
        `${rangeVal + 12} m`,
        `${Math.max(1, rangeVal - 14)} m`,
        `${Math.round(rangeVal * 1.5)} m`,
      ],
      correctAnswer: `${rangeVal} m`,
      explanation: `Range R = (u² sin 2θ) / g = (${u}² × sin 60°) / 10 ≈ ${rangeVal} m.`,
    },
    {
      id: `q-algo-2-${Date.now()}`,
      chapter: chapterName,
      subject,
      type: "mcq",
      difficulty: "Hard",
      bktSkill: "vector_dot_product",
      question: `Given vector A = ${seed}î + 3ĵ and vector B = 6î - ${seed * 2}ĵ. What is the scalar dot product A · B?`,
      options: [
        `${seed * 6 - 3 * seed * 2}`,
        `${seed * 6 + 3 * seed * 2}`,
        `${seed * 4}`,
        `0`,
      ],
      correctAnswer: `${seed * 6 - 3 * seed * 2}`,
      explanation: `A · B = (${seed} × 6) + (3 × -${seed * 2}) = ${seed * 6 - 3 * seed * 2}.`,
    },
    {
      id: `q-algo-3-${Date.now()}`,
      chapter: chapterName,
      subject,
      type: "numeric",
      difficulty: "Easy",
      bktSkill: "linear_motion",
      question: `A vehicle starts from rest with uniform acceleration ${seed * 2} m/s². What speed (in m/s) does it reach after 5 s?`,
      correctAnswer: `${seed * 2 * 5}`,
      explanation: `v = u + at = 0 + (${seed * 2} × 5) = ${seed * 2 * 5} m/s.`,
    },
    {
      id: `q-algo-4-${Date.now()}`,
      chapter: chapterName,
      subject,
      type: "mcq",
      difficulty: "Medium",
      bktSkill: "relative_velocity",
      question: `Two trains move in opposite directions at ${40 + seed} km/h and ${60 + seed} km/h. What is their relative speed?`,
      options: [
        `${100 + seed * 2} km/h`,
        `20 km/h`,
        `${50 + seed} km/h`,
        `${80 + seed} km/h`,
      ],
      correctAnswer: `${100 + seed * 2} km/h`,
      explanation: `Opposite directions add: ${40 + seed} + ${60 + seed} = ${100 + seed * 2} km/h.`,
    },
  ]
}

export function updateBKTState(currentBkt = { pL: 0.5, pT: 0.15, pG: 0.2, pS: 0.1 }, isCorrect = true) {
  const { pL, pT, pG, pS } = currentBkt
  const posterior = isCorrect
    ? (pL * (1 - pS)) / (pL * (1 - pS) + (1 - pL) * pG)
    : (pL * pS) / (pL * pS + (1 - pL) * (1 - pG))
  const nextPL = posterior + (1 - posterior) * pT
  return {
    ...currentBkt,
    pL: Math.min(0.99, Math.max(0.01, Number(nextPL.toFixed(3)))),
    lastObserved: isCorrect ? "correct" : "incorrect",
  }
}
