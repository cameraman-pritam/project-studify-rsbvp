import { describe, it, expect } from "vitest"
import { allSyllabi, getSyllabusById, getAllChaptersForSyllabus } from "@/data/syllabi"

describe("Syllabi dataset integrity", () => {
  it("includes all requested exam tracks and classes", () => {
    const ids = allSyllabi.map((s) => s.id)
    expect(ids).toContain("jee")
    expect(ids).toContain("neet")
    expect(ids).toContain("nda")
    expect(ids).toContain("class-10")
    expect(ids).toContain("class-11")
    expect(ids).toContain("class-12")
  })

  it("retrieves syllabus by ID correctly", () => {
    const jee = getSyllabusById("jee")
    expect(jee.name).toContain("JEE")
    expect(jee.subjects.length).toBeGreaterThanOrEqual(3)

    const neet = getSyllabusById("neet")
    expect(neet.name).toContain("NEET")
    expect(neet.subjects.some((s) => s.name.includes("Biology"))).toBe(true)

    const nda = getSyllabusById("nda")
    expect(nda.name).toContain("NDA")
  })

  it("extracts all chapters with prerequisite metadata", () => {
    const chapters = getAllChaptersForSyllabus("jee")
    expect(chapters.length).toBeGreaterThan(10)
    chapters.forEach((ch) => {
      expect(ch.id).toBeDefined()
      expect(ch.name).toBeDefined()
      expect(ch.subjectName).toBeDefined()
      expect(Array.isArray(ch.concepts)).toBe(true)
      expect(Array.isArray(ch.prerequisites)).toBe(true)
    })
  })
})
