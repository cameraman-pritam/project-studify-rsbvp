import React, { createContext, useContext, useState, useEffect, useCallback } from "react"
import {
  checkBackendHealth,
  getAnswerModelStatus,
  fetchSyllabiList,
  generateBackendSchedule,
  recalculateBackendSchedule,
  evaluateKnowledgeStatesWithBackend,
  compareAnswersWithAnn,
} from "@/services/crowApi"
import {
  isFirebaseConfigured,
  subscribeAuthState,
  logoutFirebase,
} from "@/services/firebaseClient"
import {
  isSupabaseConfigured,
  fetchSupabaseProfile,
  upsertSupabaseProfile,
  uploadSchoolBlueprintToSupabase,
  listSchoolBlueprintsFromSupabase,
  fetchConceptStatesFromSupabase,
  upsertConceptStatesToSupabase,
  saveScheduleToSupabase,
  fetchCurrentScheduleFromSupabase,
  fetchScheduleHistoryFromSupabase,
  updateSchedulePayloadInSupabase,
  saveDppSetToSupabase,
  listDppSetsFromSupabase,
  createStudyTestInSupabase,
  listStudyTestsFromSupabase,
  completeStudyTestInSupabase,
  upsertLeaderboardEntry,
} from "@/services/supabaseClient"
import {
  isGeminiConfigured,
  generateTestWithGemini,
  generateDppWithGemini,
  parseSchoolBlueprintFile,
} from "@/services/geminiApi"

const AppContext = createContext(null)

export function resolveSyllabusIdFromProfile({ board_stream, grade_class }) {
  const s = (board_stream || "").toLowerCase()
  if (s === "jee") return "jee"
  if (s === "neet") return "neet"
  if (s === "nda") return "nda"
  const cls = Number(grade_class) || 11
  if (cls >= 10 && cls <= 12 && s.includes("cbse")) return `class-${cls}`
  if (cls >= 10 && cls <= 12) return `class-${cls}`
  return "jee"
}

export function AppProvider({ children }) {
  const [firebaseUser, setFirebaseUser] = useState(null)
  const [authReady, setAuthReady] = useState(!isFirebaseConfigured())
  const [profile, setProfile] = useState(null)
  const [blueprints, setBlueprints] = useState([])
  const [activeBlueprint, setActiveBlueprint] = useState(null)
  const [scheduleRowId, setScheduleRowId] = useState(null)
  const [schedule, setSchedule] = useState(null)
  const [scheduleHistory, setScheduleHistory] = useState([])
  const [conceptStates, setConceptStates] = useState([])
  const [dppSets, setDppSets] = useState([])
  const [studyTests, setStudyTests] = useState([])

  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    server_ready: false,
    ann_ready: false,
    scheduling_engine_ready: false,
  })
  const [annStatus, setAnnStatus] = useState({ ready: false, status: "checking" })
  const [syllabi, setSyllabi] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [isBusy, setIsBusy] = useState(false)
  const [appError, setAppError] = useState(null)
  const [notice, setNotice] = useState(null)

  const configStatus = {
    firebase: isFirebaseConfigured(),
    supabase: isSupabaseConfigured(),
    gemini: isGeminiConfigured(),
  }

  const refreshBackendStatus = useCallback(async () => {
    const health = await checkBackendHealth()
    setBackendStatus(health)
    if (health.connected) {
      const [ans, syl] = await Promise.all([
        getAnswerModelStatus().catch(() => ({ ready: false })),
        fetchSyllabiList().catch(() => ({ syllabi: [] })),
      ])
      setAnnStatus(ans)
      setSyllabi(syl.syllabi || [])
    }
    return health
  }, [])

  const loadUserWorkspace = useCallback(
    async (user) => {
      setIsLoading(true)
      setAppError(null)
      try {
        await refreshBackendStatus()
        if (!user || !isSupabaseConfigured()) {
          setProfile(null)
          setSchedule(null)
          setConceptStates([])
          setStudyTests([])
          setDppSets([])
          setBlueprints([])
          setActiveBlueprint(null)
          setIsLoading(false)
          return
        }

        const [prof, bps, curSchedRow, histRows, dpps, tests] = await Promise.all([
          fetchSupabaseProfile(user.uid),
          listSchoolBlueprintsFromSupabase(user.uid).catch(() => []),
          fetchCurrentScheduleFromSupabase(user.uid).catch(() => null),
          fetchScheduleHistoryFromSupabase(user.uid).catch(() => []),
          listDppSetsFromSupabase(user.uid).catch(() => []),
          listStudyTestsFromSupabase(user.uid).catch(() => []),
        ])

        setProfile(prof)
        setBlueprints(bps)
        setDppSets(dpps)
        setStudyTests(tests)
        setScheduleHistory(histRows)

        const activeBp =
          prof?.active_blueprint_id && bps.length > 0
            ? bps.find((b) => b.id === prof.active_blueprint_id) || null
            : null
        setActiveBlueprint(activeBp)

        if (curSchedRow) {
          setScheduleRowId(curSchedRow.id)
          setSchedule(curSchedRow.schedule_payload)
        } else {
          setScheduleRowId(null)
          setSchedule(null)
        }

        const effectiveSylId =
          activeBp?.parsed_syllabus?.id || prof?.target_syllabus_id || "jee"
        const states = await fetchConceptStatesFromSupabase(user.uid, effectiveSylId).catch(
          () => []
        )
        setConceptStates(states)
      } catch (err) {
        setAppError(err.message || "Failed to load user workspace.")
      } finally {
        setIsLoading(false)
      }
    },
    [refreshBackendStatus]
  )

  useEffect(() => {
    const unsub = subscribeAuthState((user) => {
      setFirebaseUser(user)
      setAuthReady(true)
      loadUserWorkspace(user)
    })
    return () => unsub()
  }, [loadUserWorkspace])

  const buildAvailabilityPayload = (prof) => ({
    planning_days: Number(prof?.days_remaining) || 30,
    default_daily_hours: Number(prof?.daily_hours) || 6,
    off_days_per_week: Number(prof?.off_days_per_week ?? 1),
    min_session_hours: 0.5,
    max_session_hours: 2.0,
    break_hours: 0.25,
    start_date: new Date().toISOString().slice(0, 10),
  })

  const generateAndSaveInitialSchedule = async (prof, customBp = activeBlueprint) => {
    const syllabusId = customBp?.parsed_syllabus?.id || prof.target_syllabus_id || "jee"
    const gen = await generateBackendSchedule({
      student_id: prof.firebase_uid,
      syllabus_id: syllabusId,
      ...(customBp?.parsed_syllabus ? { custom_syllabus: customBp.parsed_syllabus } : {}),
      ...(Array.isArray(prof.selected_subjects) && prof.selected_subjects.length > 0
        ? { subject_filter: prof.selected_subjects }
        : {}),
      availability: buildAvailabilityPayload(prof),
      knowledge_states: conceptStates,
      persist_local: false,
      version: (schedule?.version || 0) + 1,
    })

    const savedRow = await saveScheduleToSupabase(prof.firebase_uid, gen)
    setScheduleRowId(savedRow.id)
    setSchedule(gen)

    if (gen.concept_analyses?.length > 0) {
      const savedStates = await upsertConceptStatesToSupabase(
        prof.firebase_uid,
        gen.syllabus_id,
        gen.concept_analyses
      )
      setConceptStates(savedStates)
    }

    const hist = await fetchScheduleHistoryFromSupabase(prof.firebase_uid).catch(() => [])
    setScheduleHistory(hist)
    return gen
  }

  const saveProfileAndSchedule = async (profileInput, userOverride = firebaseUser) => {
    if (!userOverride) throw new Error("You must be logged in first.")
    setIsBusy(true)
    setAppError(null)
    try {
      const sylId =
        profileInput.target_syllabus_id ||
        resolveSyllabusIdFromProfile(profileInput)

      const savedProf = await upsertSupabaseProfile({
        firebase_uid: userOverride.uid,
        name: profileInput.name,
        email: profileInput.email || userOverride.email,
        mobile_number: profileInput.mobile_number || "",
        school_name: profileInput.school_name || "",
        grade_class: String(profileInput.grade_class || "11"),
        board_stream: profileInput.board_stream || "CBSE",
        target_syllabus_id: sylId,
        selected_subjects: profileInput.selected_subjects || [],
        is_repeater: Boolean(profileInput.is_repeater),
        days_remaining: Number(profileInput.days_remaining) || 30,
        daily_hours: Number(profileInput.daily_hours) || 6,
        off_days_per_week: Number(profileInput.off_days_per_week ?? 1),
        active_blueprint_id: profileInput.active_blueprint_id ?? activeBlueprint?.id ?? null,
      })
      setProfile(savedProf)

      const gen = await generateAndSaveInitialSchedule(savedProf, activeBlueprint)
      await upsertLeaderboardEntry({
        firebase_uid: savedProf.firebase_uid,
        student_name: savedProf.name,
        school_name: savedProf.school_name,
        board_stream: savedProf.board_stream,
        grade_class: savedProf.grade_class,
        is_repeater: savedProf.is_repeater,
        average_mastery: 0.5,
        completed_checkpoints: 0,
        tests_completed: studyTests.filter((t) => t.status === "completed").length,
        total_study_hours: 0,
        score_points: 0,
      }).catch(() => {})

      setNotice({
        title: `Schedule v${gen.version} Ready`,
        message: `Generated weighted study plan across ${gen.concept_analyses?.length || 0} concepts.`,
      })
      return savedProf
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const uploadAndActivateBlueprint = async (file, title) => {
    if (!firebaseUser || !profile) throw new Error("Sign in and complete your profile first.")
    setIsBusy(true)
    setAppError(null)
    try {
      const parsedSyllabus = await parseSchoolBlueprintFile(file, title || file.name)
      const bpRow = await uploadSchoolBlueprintToSupabase(
        firebaseUser.uid,
        file,
        parsedSyllabus,
        title || parsedSyllabus.name
      )
      const updatedProf = await upsertSupabaseProfile({
        ...profile,
        target_syllabus_id: parsedSyllabus.id,
        active_blueprint_id: bpRow.id,
      })
      setProfile(updatedProf)
      setActiveBlueprint(bpRow)
      setBlueprints((prev) => [bpRow, ...prev])

      const gen = await generateAndSaveInitialSchedule(updatedProf, bpRow)
      setNotice({
        title: "School Blueprint Activated",
        message: `Parsed '${bpRow.title}' and generated Schedule v${gen.version} with C++ engine.`,
      })
      return bpRow
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const activateSavedBlueprint = async (bpRow) => {
    if (!firebaseUser || !profile) return
    setIsBusy(true)
    setAppError(null)
    try {
      const updatedProf = await upsertSupabaseProfile({
        ...profile,
        target_syllabus_id: bpRow ? bpRow.parsed_syllabus.id : resolveSyllabusIdFromProfile(profile),
        active_blueprint_id: bpRow ? bpRow.id : null,
      })
      setProfile(updatedProf)
      setActiveBlueprint(bpRow || null)
      await generateAndSaveInitialSchedule(updatedProf, bpRow || null)
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const toggleSessionCompletion = async (sessionId, completed) => {
    if (!schedule || !scheduleRowId) return
    const nextSchedule = {
      ...schedule,
      days: (schedule.days || []).map((d) => ({
        ...d,
        sessions: (d.sessions || []).map((s) =>
          s.session_id === sessionId ? { ...s, completed } : s
        ),
      })),
    }
    setSchedule(nextSchedule)
    await updateSchedulePayloadInSupabase(scheduleRowId, nextSchedule)
  }

  const completeDayAndTriggerTest = async (dayNumber) => {
    if (!firebaseUser || !profile || !schedule) {
      throw new Error("Profile and active schedule required.")
    }
    setIsBusy(true)
    setAppError(null)
    try {
      const dayObj = (schedule.days || []).find((d) => d.day_number === dayNumber)
      if (!dayObj || !dayObj.sessions || dayObj.sessions.length === 0) {
        throw new Error(`Day ${dayNumber} has no study sessions to test.`)
      }

      // Mark all sessions in that day completed in Supabase
      const updatedSchedule = {
        ...schedule,
        days: schedule.days.map((d) =>
          d.day_number === dayNumber
            ? { ...d, sessions: d.sessions.map((s) => ({ ...s, completed: true })) }
            : d
        ),
      }
      setSchedule(updatedSchedule)
      if (scheduleRowId) {
        await updateSchedulePayloadInSupabase(scheduleRowId, updatedSchedule)
      }

      // Gather concepts & weightages for AI test generation
      const analysisByConcept = new Map(
        (schedule.concept_analyses || []).map((ca) => [ca.concept_id, ca])
      )
      const topics = dayObj.sessions.map((s) => {
        const ca = analysisByConcept.get(s.concept_id)
        return {
          concept_id: s.concept_id,
          concept_name: s.concept_name,
          subject_name: s.subject_name,
          chapter_name: s.chapter_name,
          academic_importance: ca?.academic_importance ?? 0.5,
          learning_priority: ca?.learning_priority ?? 0.5,
        }
      })

      const questions = await generateTestWithGemini({
        topics,
        syllabusName: activeBlueprint?.title || profile.target_syllabus_id,
        gradeClass: profile.grade_class,
        isRepeater: profile.is_repeater,
        count: Math.min(6, Math.max(3, topics.length)),
      })

      const testRow = await createStudyTestInSupabase(firebaseUser.uid, {
        syllabus_id: schedule.syllabus_id,
        day_number: dayNumber,
        topics,
        questions,
      })
      setStudyTests((prev) => [testRow, ...prev])
      setNotice({
        title: `Day ${dayNumber} Completed — Test Unlocked!`,
        message: "AI generated a diagnostic test for today's topics. Open Materials → Test to take it.",
      })
      return testRow
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const submitTestAndRecalibrate = async (testRow, answersByQuestionId) => {
    if (!firebaseUser || !profile || !schedule) {
      throw new Error("Active session required.")
    }
    setIsBusy(true)
    setAppError(null)
    try {
      // 1. Compare every student answer against the AI reference answer using the C++ LibTorch ANN
      const annResults = []
      const assessmentsByConcept = new Map()

      for (const q of testRow.questions || []) {
        const stuAns = String(answersByQuestionId[q.id] || "").trim()
        let simScore = 0.0
        let interpretation = "Empty answer submitted."
        if (stuAns.length > 0) {
          const cmp = await compareAnswersWithAnn({
            referenceAnswer: q.reference_answer,
            studentAnswer: stuAns,
          })
          simScore = cmp.similarity_score
          interpretation = cmp.interpretation
        }
        const marks = Number((simScore * (q.max_marks || 5)).toFixed(2))
        annResults.push({
          question_id: q.id,
          concept_id: q.concept_id,
          topic_name: q.topic_name,
          similarity_score: simScore,
          marks_obtained: marks,
          max_marks: q.max_marks || 5,
          interpretation,
        })

        const cur = assessmentsByConcept.get(q.concept_id) || {
          concept_id: q.concept_id,
          marks_obtained: 0,
          max_marks: 0,
          total_questions: 0,
          independent_questions: 0,
        }
        cur.marks_obtained += marks
        cur.max_marks += q.max_marks || 5
        cur.total_questions += 1
        cur.independent_questions += 1
        assessmentsByConcept.set(q.concept_id, cur)
      }

      const totalObtained = annResults.reduce((a, r) => a + r.marks_obtained, 0)
      const totalMax = annResults.reduce((a, r) => a + r.max_marks, 0)
      const overallScore = totalMax > 0 ? totalObtained / totalMax : 0
      const laggingConcepts = annResults
        .filter((r) => r.similarity_score < 0.6)
        .map((r) => r.topic_name || r.concept_id)

      // 2. Evaluate updated Beta mastery, Importance, Priority & Normalized score in C++
      const evalRes = await evaluateKnowledgeStatesWithBackend({
        student_id: firebaseUser.uid,
        syllabus_id: schedule.syllabus_id,
        ...(activeBlueprint?.parsed_syllabus
          ? { custom_syllabus: activeBlueprint.parsed_syllabus }
          : {}),
        ...(Array.isArray(profile.selected_subjects) && profile.selected_subjects.length > 0
          ? { subject_filter: profile.selected_subjects }
          : {}),
        availability: buildAvailabilityPayload(profile),
        knowledge_states: conceptStates,
        assessments: Array.from(assessmentsByConcept.values()),
      })

      const mergedStates = (evalRes.concept_analyses || []).map((ca) => {
        const st = (evalRes.knowledge_states || []).find((x) => x.concept_id === ca.concept_id)
        return { ...ca, ...(st || {}) }
      })

      await upsertConceptStatesToSupabase(firebaseUser.uid, schedule.syllabus_id, mergedStates)
      setConceptStates(mergedStates)

      // 3. Save completed test results in Supabase
      const completedTest = await completeStudyTestInSupabase(testRow.id, {
        student_responses: answersByQuestionId,
        ann_results: annResults,
        overall_score: overallScore,
        lagging_concepts: Array.from(new Set(laggingConcepts)),
      })
      setStudyTests((prev) => prev.map((t) => (t.id === completedTest.id ? completedTest : t)))

      // 4. Recalculate next-day-onwards schedule using updated Importance + Priority in C++
      const nextDayIndex = Math.max(1, Number(testRow.day_number) || 1)
      const recal = await recalculateBackendSchedule({
        student_id: firebaseUser.uid,
        syllabus_id: schedule.syllabus_id,
        ...(activeBlueprint?.parsed_syllabus
          ? { custom_syllabus: activeBlueprint.parsed_syllabus }
          : {}),
        ...(Array.isArray(profile.selected_subjects) && profile.selected_subjects.length > 0
          ? { subject_filter: profile.selected_subjects }
          : {}),
        availability: buildAvailabilityPayload(profile),
        knowledge_states: mergedStates,
        previous_schedule: schedule,
        current_day_index: nextDayIndex,
        triggering_event: `TEST_DAY_${testRow.day_number}_SUBMITTED`,
        persist_local: false,
      })

      const savedSched = await saveScheduleToSupabase(firebaseUser.uid, recal)
      setScheduleRowId(savedSched.id)
      setSchedule(recal)
      const hist = await fetchScheduleHistoryFromSupabase(firebaseUser.uid).catch(() => [])
      setScheduleHistory(hist)

      // 5. Update Leaderboard entry in Supabase
      const avgMastery =
        mergedStates.length > 0
          ? mergedStates.reduce((s, c) => s + (c.mastery || 0), 0) / mergedStates.length
          : 0.5
      const doneCheckpoints = mergedStates.filter(
        (c) => c.first_pass_completed || (c.mastery || 0) >= 0.6
      ).length
      const completedTestsCount =
        studyTests.filter((t) => t.status === "completed").length + 1
      const totalHours = (recal.days || [])
        .flatMap((d) => d.sessions || [])
        .filter((s) => s.completed)
        .reduce((sum, s) => sum + (s.allocated_hours || 0), 0)

      await upsertLeaderboardEntry({
        firebase_uid: profile.firebase_uid,
        student_name: profile.name,
        school_name: profile.school_name,
        board_stream: profile.board_stream,
        grade_class: profile.grade_class,
        is_repeater: profile.is_repeater,
        average_mastery: avgMastery,
        completed_checkpoints: doneCheckpoints,
        tests_completed: completedTestsCount,
        total_study_hours: totalHours,
        score_points: Math.round(avgMastery * 1000 + completedTestsCount * 50 + doneCheckpoints * 15),
      }).catch(() => {})

      setNotice({
        title: `Test Graded (${Math.round(overallScore * 100)}%) & Schedule v${recal.version} Updated`,
        message: `Updated importance/priority normalization and rescheduled from Day ${
          nextDayIndex + 1
        } onwards.`,
      })
      return { completedTest, recal }
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const createDppSet = async ({ subjectName, chapterName, topics, weightageContext }) => {
    if (!firebaseUser || !profile) throw new Error("Sign in first.")
    setIsBusy(true)
    setAppError(null)
    try {
      const questions = await generateDppWithGemini({
        subjectName,
        chapterName,
        topics,
        weightageContext,
        gradeClass: profile.grade_class,
        isRepeater: profile.is_repeater,
        count: 5,
      })
      const saved = await saveDppSetToSupabase(firebaseUser.uid, {
        syllabus_id: schedule?.syllabus_id || profile.target_syllabus_id,
        subject_name: subjectName,
        chapter_name: chapterName,
        topics,
        weightage_context: weightageContext,
        questions,
      })
      setDppSets((prev) => [saved, ...prev])
      return saved
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const recalculateFromModal = async ({ current_day_index, daily_hours }) => {
    if (!firebaseUser || !profile || !schedule) {
      throw new Error("Active schedule required.")
    }
    setIsBusy(true)
    setAppError(null)
    try {
      const nextProf = daily_hours
        ? await upsertSupabaseProfile({ ...profile, daily_hours })
        : profile
      if (daily_hours) setProfile(nextProf)

      const recal = await recalculateBackendSchedule({
        student_id: firebaseUser.uid,
        syllabus_id: schedule.syllabus_id,
        ...(activeBlueprint?.parsed_syllabus
          ? { custom_syllabus: activeBlueprint.parsed_syllabus }
          : {}),
        ...(Array.isArray(nextProf.selected_subjects) && nextProf.selected_subjects.length > 0
          ? { subject_filter: nextProf.selected_subjects }
          : {}),
        availability: buildAvailabilityPayload(nextProf),
        knowledge_states: conceptStates,
        previous_schedule: schedule,
        current_day_index: current_day_index ?? 0,
        triggering_event: "MANUAL_RECALIBRATION",
        persist_local: false,
      })
      const savedRow = await saveScheduleToSupabase(firebaseUser.uid, recal)
      setScheduleRowId(savedRow.id)
      setSchedule(recal)
      const hist = await fetchScheduleHistoryFromSupabase(firebaseUser.uid).catch(() => [])
      setScheduleHistory(hist)
      setNotice({
        title: `Schedule Recalculated (v${recal.version})`,
        message: recal.diff?.explanation || "Future sessions recalculated.",
      })
      return recal
    } catch (err) {
      setAppError(err.message)
      throw err
    } finally {
      setIsBusy(false)
    }
  }

  const signOutUser = async () => {
    await logoutFirebase()
    setProfile(null)
    setSchedule(null)
    setConceptStates([])
    setStudyTests([])
  }

  const availableTests = studyTests.filter((t) => t.status === "available")

  return (
    <AppContext.Provider
      value={{
        firebaseUser,
        authReady,
        profile,
        blueprints,
        activeBlueprint,
        schedule,
        scheduleHistory,
        conceptStates,
        dppSets,
        studyTests,
        availableTests,
        backendStatus,
        annStatus,
        syllabi,
        configStatus,
        isLoading,
        isBusy,
        appError,
        notice,
        clearNotice: () => setNotice(null),
        refreshAll: () => loadUserWorkspace(firebaseUser),
        refreshBackendStatus,
        saveProfileAndSchedule,
        uploadAndActivateBlueprint,
        activateSavedBlueprint,
        toggleSessionCompletion,
        completeDayAndTriggerTest,
        submitTestAndRecalibrate,
        createDppSet,
        recalculateFromModal,
        signOutUser,
      }}
    >
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error("useApp must be used within an AppProvider")
  return ctx
}
