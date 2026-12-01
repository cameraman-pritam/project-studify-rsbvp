import { describe, it, expect } from "vitest"
import {
  generateLocalTimeline,
  recalibrateTimeline,
  generateAlgorithmicQuestions,
  updateBKTState,
} from "@/services/crowApi"

describe("crowApi service & local engine", () => {
  it("generates local timeline for JEE with specified days and hours", () => {
    const timeline = generateLocalTimeline({
      syllabusId: "jee",
      durationMonths: 1,
      dailyHours: 6,
      offDaysPerWeek: 1,
    })

    expect(timeline).toBeDefined()
    expect(timeline.totalDays).toBe(30)
    expect(timeline.dailyHours).toBe(6)
    expect(timeline.timelineDays.length).toBe(30)
    
    // Check rest days are allocated
    const restDays = timeline.timelineDays.filter((d) => d.isRestDay)
    expect(restDays.length).toBeGreaterThan(0)

    // Check study days have tasks
    const studyDays = timeline.timelineDays.filter((d) => !d.isRestDay)
    expect(studyDays[0].tasks.length).toBeGreaterThan(0)
    expect(studyDays[0].tasks[0].chapterName).toBeDefined()
  })

  it("recalibrates timeline when a day is skipped", () => {
    const initialTimeline = generateLocalTimeline({
      syllabusId: "jee",
      durationMonths: 1,
      dailyHours: 6,
      offDaysPerWeek: 1,
    })

    const recalibrated = recalibrateTimeline(initialTimeline, {
      missedDays: 1,
      testDeficitChapters: ["Rotational Dynamics"],
    })

    expect(recalibrated.calibrationVersion).toBeGreaterThan(initialTimeline.calibrationVersion)
    expect(recalibrated.recalibrationReason).toBeDefined()
  })

  it("generates parameterized algorithmic questions with correct properties", () => {
    const questions = generateAlgorithmicQuestions("Physics", "Kinematics & Vectors")
    expect(questions.length).toBeGreaterThanOrEqual(4)

    const firstQ = questions[0]
    expect(firstQ.id).toBeDefined()
    expect(firstQ.question).toContain("projectile")
    expect(firstQ.options.length).toBe(4)
    expect(firstQ.correctAnswer).toBeDefined()
    expect(firstQ.options).toContain(firstQ.correctAnswer)
  })

  it("updates Bayesian Knowledge Tracing (BKT) probability on correct and incorrect attempts", () => {
    const prior = { pL: 0.5, pT: 0.15, pG: 0.2, pS: 0.1 }
    
    // Correct answer should increase mastery probability
    const afterCorrect = updateBKTState(prior, true)
    expect(afterCorrect.pL).toBeGreaterThan(prior.pL)

    // Incorrect answer should decrease mastery probability
    const afterIncorrect = updateBKTState(prior, false)
    expect(afterIncorrect.pL).toBeLessThan(prior.pL)
  })
})
