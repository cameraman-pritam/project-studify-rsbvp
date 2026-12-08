# Project Studify — Missing Data, Ambiguities & Scope Exclusions Report

**Date:** 2026-12-08  
**Active Scope:** CBSE (Classes 6–12) & CISCE (Classes 6–12)  

This report transparently documents all genuinely unavailable official metadata fields (`null`), structural ambiguities resolved without fabrication, and boards explicitly excluded per user direction.

---

## 1. Officially Unavailable Metadata (Explicitly Set to `null`, Not Fabricated)

1. **CBSE / NCERT Classes 6–8 (12 JSON files):**
   - **What is missing:** Board-published unit-wise `total_marks`, `theory_marks`, `practical_marks`, `internal_assessment_marks`, `exam_weightage`, and board examination schemes.
   - **Reason:** CBSE/NCERT does not conduct standardized central board exams or publish chapter-wise marks distributions for Classes 6–8; schools follow internal CCE / NEP 2020 Middle Stage assessment.
   - **Representation:** All mark fields are JSON `null`, `assessment_structure` records `null` with an explanatory note, and `curriculum_status` is set cleanly to `"prescribed_textbook_derived"` sourced from official 2026–27 NCERT textbooks (*Poorvi*, *Ganita Prakash*, *Curiosity*, *Exploring Society*).

2. **CISCE Upper Primary Classes 6–8 (12 JSON files):**
   - **What is missing:** Official marks division (`total_marks`, `theory_marks`, `practical_marks`, `internal_assessment_marks`) and chapter-level exam weightage.
   - **Reason:** CISCE publishes complete learning outcomes and Key Concepts in `Curriculum for Upper Primary Classes (VI - VIII)` (`UpperPrimary.pdf`) without centralized marks blueprints, leaving assessment design to affiliated schools.
   - **Representation:** `curriculum_status` is `"officially_published_syllabus"`, mark scalars are `null`, and `chapters[].importance.exam_weightage` is `null` or `"status": "not_specified"`.

3. **ICSE Classes 9–10 (`mathematics`, `science`, `social-science`):**
   - **What is missing:** Official chapter-by-chapter mark splits inside CISCE's ICSE `2027` and `2028` PDFs (CISCE specifies total 80 Theory + 20 Internal Assessment marks per paper rather than chapter-wise blueprints).
   - **Representation:** Paper-level marks (`80 + 20 = 100` per paper) are exact; chapter-level `exam_weightage` is not fabricated and remains `null` / `"status": "not_specified"`.

4. **CISCE Split-Paper Totals:**
   - **Ambiguity:** Under ICSE and ISC, English (`Paper 1` + `Paper 2`), ICSE Science (`Physics` + `Chemistry` + `Biology`), and ICSE H.C.G. (`History & Civics` + `Geography`) are examined as separate papers rather than single blended papers.
   - **Resolution:** Each canonical JSON file holds multiple `Subject` objects (`availability: "split_disciplines"`), each carrying exact per-paper marks (`100` per paper: `80 + 20`), with `metadata.total_marks` summing the included papers (`200` for English/H.C.G., `300` for ICSE Science) so parsers avoid double-counting.

---

## 2. Boards Dropped Per User Instruction (`2026-12-08`)

Per explicit user instruction (*"okay drop wb and up boards"*), the following two boards were removed from active database generation and validation:

1. **West Bengal (`WEST-BENGAL` — WBBSE Classes 6–10 & WBCHSE Classes 11–12):**
   - Status: Excluded from database generation; `syllabus/WEST-BENGAL/class-06..12/` contain 0 JSON files.
   - Pre-existing downloaded files in `syllabus/sources/WEST-BENGAL/` were preserved untouched without deletion.

2. **Uttar Pradesh (`UTTAR-PRADESH` — SCERT-UP Classes 6–8 & UPMSP Classes 9–12):**
   - Status: Excluded from database generation; `syllabus/UTTAR-PRADESH/class-06..12/` contain 0 JSON files.
   - Pre-existing downloaded files in `syllabus/sources/UTTAR-PRADESH/` were preserved untouched without deletion.
