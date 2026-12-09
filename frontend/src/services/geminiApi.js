const GEMINI_API_KEY = import.meta.env.VITE_GEMINI_API_KEY || ""
const GEMINI_MODEL = import.meta.env.VITE_GEMINI_MODEL || "gemini-3.5-flash-lite"

export function isGeminiConfigured() {
  return Boolean(GEMINI_API_KEY)
}

async function callGemini(parts, generationConfig = {}) {
  if (!GEMINI_API_KEY) {
    throw new Error(
      "Gemini AI API is not configured. Set VITE_GEMINI_API_KEY in frontend/.env."
    )
  }

  const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
    GEMINI_MODEL
  )}:generateContent?key=${encodeURIComponent(GEMINI_API_KEY)}`

  const res = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      contents: [{ parts }],
      generationConfig: {
        temperature: 0.4,
        responseMimeType: "application/json",
        ...generationConfig,
      },
    }),
  })

  const payload = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(
      payload?.error?.message || `Gemini API request failed with HTTP ${res.status}`
    )
  }

  const text = payload?.candidates?.[0]?.content?.parts?.[0]?.text
  if (!text) {
    throw new Error("Gemini API returned an empty response.")
  }

  const cleaned = text.replace(/^```json\s*/i, "").replace(/```$/i, "").trim()
  return JSON.parse(cleaned)
}

export async function generateTestWithGemini({
  topics = [],
  syllabusName = "Curriculum",
  gradeClass = "11",
  isRepeater = false,
  count = 4,
}) {
  const topicLines = topics
    .map(
      (t, idx) =>
        `${idx + 1}. concept_id="${t.concept_id}", concept="${t.concept_name}", subject="${t.subject_name}", chapter="${t.chapter_name}", importance=${Number(
          t.academic_importance ?? 0.5
        ).toFixed(2)}, priority=${Number(t.learning_priority ?? 0.5).toFixed(2)}`
    )
    .join("\n")

  const prompt = `You are an academic examiner creating a diagnostic short-answer test for Project Studify.
Syllabus: ${syllabusName} (Class ${gradeClass}, Student status: ${
    isRepeater ? "Repeater / Dropper (include deeper conceptual edge cases)" : "First-time learner"
  }).

Topics & Weightage Signals studied today:
${topicLines}

Generate ${count} open/short-answer conceptual questions covering these topics (higher importance/priority topics should get more coverage).
Return strict JSON with this schema:
{
  "questions": [
    {
      "id": "q-1",
      "concept_id": "exact concept_id from above",
      "topic_name": "concept or topic name",
      "subject_name": "subject name",
      "difficulty": "Easy | Medium | Hard",
      "max_marks": 5,
      "question": "Clear short-answer question requiring 1-4 sentence conceptual/analytical answer",
      "reference_answer": "Concise, accurate model reference answer (1-3 sentences)"
    }
  ]
}`

  const parsed = await callGemini([{ text: prompt }])
  if (!Array.isArray(parsed?.questions) || parsed.questions.length === 0) {
    throw new Error("Gemini API did not return a valid questions array.")
  }
  return parsed.questions.map((q, i) => ({
    id: q.id || `q-${Date.now()}-${i + 1}`,
    concept_id: q.concept_id || topics[i % Math.max(1, topics.length)]?.concept_id || "general",
    topic_name: q.topic_name || topics[i % Math.max(1, topics.length)]?.concept_name || "General",
    subject_name: q.subject_name || topics[0]?.subject_name || "Subject",
    difficulty: q.difficulty || "Medium",
    max_marks: Number(q.max_marks) || 5,
    question: String(q.question || "").trim(),
    reference_answer: String(q.reference_answer || "").trim(),
  }))
}

export async function generateDppWithGemini({
  subjectName,
  chapterName,
  topics = [],
  weightageContext = "",
  gradeClass = "11",
  isRepeater = false,
  count = 5,
}) {
  const prompt = `You are creating a Daily Practice Problem (DPP) set for a Class ${gradeClass} student (${
    isRepeater ? "Repeater / Exam Dropper" : "Regular Track"
  }).
Subject: ${subjectName}
Chapter: ${chapterName}
Weightage/Importance Context: ${weightageContext || "Standard curriculum weightage"}
Topics: ${topics.map((t) => (typeof t === "string" ? t : t.name || t.concept_name)).join(", ")}

Generate ${count} practice problems (mix of conceptual short-answer and analytical problems) with concise reference answers and solution hints.
Return strict JSON:
{
  "questions": [
    {
      "id": "dpp-1",
      "concept_id": "matching concept id or slug",
      "topic": "topic name",
      "difficulty": "Easy | Medium | Hard",
      "max_marks": 5,
      "question": "Problem statement",
      "reference_answer": "Canonical model answer (1-3 sentences or final derivation)",
      "hint": "1-sentence hint"
    }
  ]
}`

  const parsed = await callGemini([{ text: prompt }])
  if (!Array.isArray(parsed?.questions) || parsed.questions.length === 0) {
    throw new Error("Gemini API did not return valid DPP questions.")
  }
  return parsed.questions
}

function readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const result = String(reader.result || "")
      const comma = result.indexOf(",")
      resolve(comma >= 0 ? result.slice(comma + 1) : result)
    }
    reader.onerror = () => reject(new Error("Failed reading uploaded file."))
    reader.readAsDataURL(file)
  })
}

function slugify(str) {
  return String(str || "item")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60) || "item"
}

export async function parseSchoolBlueprintFile(file, titleFallback = "School Blueprint") {
  const nameLower = file.name.toLowerCase()

  // 1. Structured JSON blueprint
  if (nameLower.endsWith(".json") || file.type === "application/json") {
    const txt = await file.text()
    const raw = JSON.parse(txt)
    if (!raw?.subjects || !Array.isArray(raw.subjects)) {
      throw new Error("JSON blueprint must contain a top-level 'subjects' array.")
    }
    return {
      id: raw.id || raw.metadata?.syllabus_id || `bp-${slugify(titleFallback)}-${Date.now()}`,
      name: raw.name || titleFallback,
      board: raw.board || raw.metadata?.board || "School Blueprint",
      grade_class: Number(raw.grade_class || raw.metadata?.class || 11),
      subjects: raw.subjects,
    }
  }

  // 2. CSV blueprint: columns subject,chapter,topic,concept,weightage
  if (nameLower.endsWith(".csv") || file.type === "text/csv") {
    const txt = await file.text()
    const lines = txt.split(/\r?\n/).filter((l) => l.trim().length > 0)
    if (lines.length < 2) {
      throw new Error("CSV blueprint must have a header row and at least one data row.")
    }
    const headers = lines[0].split(",").map((h) => h.trim().toLowerCase())
    const subIdx = headers.findIndex((h) => h.includes("subject"))
    const chIdx = headers.findIndex((h) => h.includes("chapter") || h.includes("unit"))
    const tpIdx = headers.findIndex((h) => h.includes("topic"))
    const coIdx = headers.findIndex((h) => h.includes("concept"))
    const wtIdx = headers.findIndex((h) => h.includes("weight") || h.includes("mark") || h.includes("imp"))

    const subMap = new Map()
    for (let i = 1; i < lines.length; i++) {
      const cols = lines[i].split(",").map((c) => c.trim())
      const subName = cols[subIdx >= 0 ? subIdx : 0] || "General"
      const chName = cols[chIdx >= 0 ? chIdx : 1] || `Chapter ${i}`
      const tpName = tpIdx >= 0 ? cols[tpIdx] || chName : chName
      const coName = coIdx >= 0 ? cols[coIdx] || tpName : tpName
      let wt = wtIdx >= 0 ? parseFloat(cols[wtIdx]) : 0.5
      if (!Number.isFinite(wt) || wt <= 0) wt = 0.5
      if (wt > 1 && wt <= 100) wt /= 100

      if (!subMap.has(subName)) {
        subMap.set(subName, { id: `bp-sub-${slugify(subName)}`, name: subName, chapters: new Map() })
      }
      const sub = subMap.get(subName)
      if (!sub.chapters.has(chName)) {
        sub.chapters.set(chName, {
          id: `${sub.id}-${slugify(chName)}`,
          name: chName,
          derived_importance: Math.min(1, Math.max(0.05, wt)),
          topics: [{ id: `${sub.id}-${slugify(chName)}-tp`, name: tpName, concepts: [] }],
        })
      }
      const ch = sub.chapters.get(chName)
      ch.topics[0].concepts.push({
        id: `${ch.id}-${slugify(coName)}-${i}`,
        name: coName,
        effective_importance: Math.min(1, Math.max(0.05, wt)),
        prerequisites: [],
      })
    }

    return {
      id: `bp-${slugify(titleFallback)}-${Date.now()}`,
      name: titleFallback,
      board: "School Blueprint (CSV)",
      subjects: Array.from(subMap.values()).map((s) => ({
        ...s,
        chapters: Array.from(s.chapters.values()),
      })),
    }
  }

  // 3. PDF or Image blueprint -> extract via Gemini multimodal API
  const b64 = await readFileAsBase64(file)
  const mimeType =
    file.type || (nameLower.endsWith(".pdf") ? "application/pdf" : "image/png")

  const prompt = `Extract the academic syllabus and exam marks/weightage blueprint from this uploaded school document into canonical JSON.
Normalize all chapter/concept weightages to numbers in [0.05, 1.0] (marks_of_chapter / total_exam_marks, or relative emphasis).
Return strict JSON:
{
  "name": "${titleFallback}",
  "board": "School Blueprint",
  "subjects": [
    {
      "id": "sub-slug",
      "name": "Subject Name",
      "chapters": [
        {
          "id": "sub-slug-ch-slug",
          "name": "Chapter Name",
          "derived_importance": 0.25,
          "topics": [
            {
              "id": "sub-slug-ch-slug-tp-1",
              "name": "Topic Name",
              "concepts": [
                { "id": "sub-slug-ch-slug-co-1", "name": "Concept Name", "effective_importance": 0.25, "prerequisites": [] }
              ]
            }
          ]
        }
      ]
    }
  ]
}`

  const extracted = await callGemini([
    { text: prompt },
    { inlineData: { mimeType, data: b64 } },
  ])

  if (!Array.isArray(extracted?.subjects) || extracted.subjects.length === 0) {
    throw new Error("Could not extract any subjects from the uploaded blueprint.")
  }

  return {
    id: `bp-${slugify(titleFallback)}-${Date.now()}`,
    name: extracted.name || titleFallback,
    board: extracted.board || "School Blueprint",
    subjects: extracted.subjects,
  }
}
