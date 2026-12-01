import { jeeSyllabus } from "./jee"
import { neetSyllabus } from "./neet"
import { ndaSyllabus } from "./nda"
import { class10Syllabus, class11Syllabus, class12Syllabus } from "./classes"

export const allSyllabi = [
  jeeSyllabus,
  neetSyllabus,
  ndaSyllabus,
  class12Syllabus,
  class11Syllabus,
  class10Syllabus,
]

export function getSyllabusById(id) {
  return allSyllabi.find((s) => s.id === id) || jeeSyllabus
}

export function getAllChaptersForSyllabus(id) {
  const syllabus = getSyllabusById(id)
  return syllabus.subjects.flatMap((subject) =>
    subject.chapters.map((ch) => ({
      ...ch,
      subjectName: subject.name,
      subjectId: subject.id,
      color: subject.color,
    }))
  )
}
