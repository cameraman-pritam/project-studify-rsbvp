# Project Studify Canonical Syllabus Schema & C++20 Parser Contract

**Schema Path:** `./syllabus/schema/syllabus.schema.json`  
**JSON Schema Dialect:** Draft 2020-12 (`https://json-schema.org/draft/2020-12/schema`)  
**Current Schema Version:** `1.0.0`

---

## 1. Purpose & Design Philosophy

Project Studify consumes syllabus files across four distinct Indian school education ecosystems:
1. **CBSE** (and **NCERT** Middle Stage framework for Classes 6–8)
2. **CISCE** (**ICSE** for Classes 6–10; **ISC** for Classes 11–12)
3. **West Bengal** (**WBBSE** for Classes 6–10; **WBCHSE** for Classes 11–12)
4. **Uttar Pradesh** (**SCERT-UP / Basic Shiksha Parishad** for Classes 6–8; **UPMSP** for Classes 9–12)

A **C++20 syllabus parser** (e.g., using `nlohmann::json`) must be able to load **any** valid syllabus JSON file without board-specific parsing branches. Structural uniformity is enforced at the root, metadata, subject, chapter, topic, and concept levels, while genuine board-specific attributes (such as WBCHSE semester splits, ICSE Group I/II/III classifications, or CBSE unit period counts) are preserved in controlled `extensions` objects.

---

## 2. Canonical Hierarchy

Every syllabus file strictly follows a 5-level tree:

```
Syllabus (root)
 └── subjects[]          (Subject; usually 1 primary subject, or split disciplines where a board bifurcates Science/SST)
      └── chapters[]     (Chapter, Unit, Section, or Assessment Module)
           └── topics[]  (Topic / Sub-unit)
                └── concepts[]  (Smallest independently assessable learning unit)
```

---

## 3. Standard Fields & Types

### 3.1 Root Object

| Field | Type | Required | Description |
|---|---|---|---|
| `schema_version` | `string` (`^\d+\.\d+\.\d+$`) | Yes | Canonical schema semver (`"1.0.0"`). |
| `metadata` | `object` | Yes | Document, board, class, assessment, and provenance metadata. |
| `subjects` | `array<Subject>` (`minItems: 1`) | Yes | List of subjects represented in the file. |
| `extensions` | `object` | No | Optional root-level board-specific metadata. |

### 3.2 `metadata` Object

| Field | Type | Required | Description |
|---|---|---|---|
| `syllabus_id` | `stableId` (`string`) | Yes | Unique file-level identifier (e.g., `cbse-class11-mathematics-2026-27`). |
| `board` | `enum` (`CBSE`, `CISCE`, `WBBSE`, `WBCHSE`, `UPMSP`, `SCERT-UP`) | Yes | Exact governing board/authority for this class. |
| `board_full_name` | `string` | Yes | Full official name of the board. |
| `board_family` | `enum` (`CBSE`, `CISCE`, `WEST-BENGAL`, `UTTAR-PRADESH`) | Yes | Directory-level board family. |
| `curriculum_authority` | `string` | Yes | Specific authority/wing (e.g., `CISCE (ICSE)`, `NCERT / CBSE`). |
| `class` | `integer` (`6..12`) | Yes | Grade / Class level. |
| `academic_year` | `string` | Yes | Applicable academic year (e.g., `"2026-27"`). |
| `applicable_examination_session` | `string \| null` | Yes | Target board/annual exam year (e.g., `"2027"`, `"2026-27"`). |
| `publication_year` | `string \| null` | Yes | Year the official document was published/revised, or `null` if unstated. |
| `examination` | `string \| null` | Yes | Name of exam/assessment (e.g., `"Madhyamik Pariksha"`, `"ISC Examination"`). |
| `language` | `string` | Yes | Medium/language of the curriculum extracted (e.g., `"English"`). |
| `subject_code` | `string \| null` | Yes | Official board subject code (e.g., `"041"`, `"MATH"`), or `null`. |
| `curriculum_status` | `enum` | Yes | One of: `officially_published_syllabus`, `prescribed_textbook_derived`, `reconstructed_from_official_materials`, `unavailable_or_unverified`. |
| `total_marks` | `number \| null` | Yes | Total subject marks where officially specified. |
| `theory_marks` | `number \| null` | Yes | Written theory marks where officially specified. |
| `practical_marks` | `number \| null` | Yes | Practical exam marks where officially specified. |
| `internal_assessment_marks` | `number \| null` | Yes | Internal/project assessment marks where officially specified. |
| `assessment_structure` | `object \| null` | No | Detailed breakdown (`components[]`, `passing_criteria`, `notes`). |
| `retrieval_date` | `string` (`YYYY-MM-DD`) | No | Date sources were retrieved. |
| `source_documents` | `array<SourceDocument>` | Yes | Inventory of authoritative source documents used for this file. |
| `notes` | `string \| null` | No | Clarifications (e.g., why a subject splits into Paper 1 & 2). |
| `extensions` | `object` | No | Board-specific metadata extensions. |

### 3.3 `Subject` Object

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | `stableId` | Yes | Unique subject ID within the syllabus. |
| `name` | `string` | Yes | Official board subject name (e.g., `"English - Language and Literature"`, `"Physical Science and Environment"`). |
| `canonical_subject` | `enum` | Yes | Normalized category: `English`, `Mathematics`, `Science`, `Social Science`, `Physics`, `Chemistry`, `Computer Science`. |
| `subject_code` | `string \| null` | No | Official board subject code. |
| `availability` | `enum` | No | `compulsory`, `elective`, `stream_specific`, or `split_disciplines`. |
| `description` | `string \| null` | No | Official course overview if available. |
| `total_marks`, `theory_marks`, `practical_marks`, `internal_assessment_marks` | `number \| null` | No | Subject-level marks (especially useful when a file contains multiple split subjects, e.g. Physics + Chemistry + Biology under `science.json`). |
| `importance` | `Importance \| null` | No | Static academic weightage metadata. |
| `source_references` | `array<SourceReference>` | Yes | Provenance links. |
| `extensions` | `object` | No | Board-specific subject metadata. |
| `chapters` | `array<Chapter>` (`minItems: 1`) | Yes | Ordered curricular chapters/units. |

### 3.4 `Chapter`, `Topic`, `Concept` Objects

- **`Chapter`**: `id` (req), `name` (req), `chapter_number` (`string|null`), `component_type` (`enum`, optional), `discipline` (`string|null`), `description` (`string|null`), `importance` (`Importance|null`), `source_references` (req), `extensions`, `topics` (req, `minItems: 1`).
- **`Topic`**: `id` (req), `name` (req), `component_type` (`enum`, optional), `description` (`string|null`), `importance` (`Importance|null`), `source_references` (req), `extensions`, `concepts` (req, `minItems: 1`).
- **`Concept`**: `id` (req), `name` (req), `component_type` (`enum`, optional), `prerequisites` (req, `array<stableId>`), `learning_objectives` (req, `array<string>`), `keywords` (`array<string>`), `importance` (`Importance|null`), `source_references` (req), `extensions`.

`component_type` enum values: `theory`, `practical`, `internal_assessment`, `project`, `reading`, `writing`, `grammar`, `literature`, `map_work`, `activity`, `mixed`.

---

## 4. Null vs. Absent-Field Conventions

1. **Scalar metadata fields (`marks`, `subject_code`, `publication_year`, `page`, `section`)**: Always use JSON `null` when unknown or inapplicable rather than omitting required keys or substituting `"N/A"` or `0`. Note: `0` is only used if official marks are genuinely 0; unknown marks MUST be `null`.
2. **Numeric uniformity**: Marks and page numbers are strictly JSON numbers (`number` or `integer`) or `null` — never strings. `chapter_number` is always `string` or `null` (to accommodate `"Unit I"`, `"1"`, `"Section A"` uniformly).
3. **Collection fields (`prerequisites`, `learning_objectives`, `source_references`, `source_documents`)**: Always present as JSON arrays (`[]` when empty), never `null`.
4. **Optional enrichment objects (`importance`, `extensions`, `assessment_structure`)**: May be omitted or set to `null` (except `extensions`, which is an `object` when present).

---

## 5. Stable ID Conventions

- Pattern: `^[a-z0-9]+(?:-[a-z0-9]+)*$` (lowercase ASCII alphanumeric with single hyphens).
- Never use bare array indices (`0`, `1`, `2`) as IDs.
- Hierarchy prefixing guarantees uniqueness within a syllabus and across the database:
  - Subject: `<board>-class<NN>-<subject-slug>` (e.g., `cbse-class11-mathematics`)
  - Chapter: `<subject-id>-<chapter-slug>` (e.g., `cbse-class11-mathematics-limits-and-derivatives`)
  - Topic: `<chapter-id>-<topic-slug>`
  - Concept: `<topic-id>-<concept-slug>`
- If two divisions share a slug (e.g., same title in two semesters), disambiguate deterministically using unit/semester slugs (e.g., `-sem1-`, `-ch02-`).

---

## 6. Importance Metadata & Forbidden Dynamic Fields

- **Static Evidence Only**: `importance` captures only officially published or blueprint-verified academic metrics (`exam_weightage`, `blueprint_frequency`, `curriculum_emphasis` including official teaching `periods`).
- **No Double-Counting**: Marks specified at a chapter/unit level are NOT duplicated down to topics or concepts unless the official document explicitly assigns concept-level marks.
- **Forbidden Fields**: The schema explicitly rejects (`false`) student-state and scheduling fields at every node (`priority`, `dynamic_priority`, `mastery`, `weakness`, `student_progress`, `effort`, `learning_rate`, `estimated_learning_hours`, `actual_learning_hours`, `revision_count`, `retention`, `forgetting_rate`, `next_revision`, `student_id`, `completion_status`, `student_specific_difficulty`, `difficulty`, `study_duration`, `estimated_hours`).

---

## 7. Source-Reference Semantics

Every `source_references[]` entry contains:
- `document_id`: Matches an entry in `metadata.source_documents[].document_id`.
- `document_title`: Official document title.
- `url`: Direct `http://` or `https://` official URL.
- `page`: `integer >= 1` (1-indexed PDF page) or `null` (HTML/unpaginated).
- `section`: Official section/unit heading or `null`.
- `extraction_type`:
  - `direct`: Directly extracted from an official board syllabus PDF/page.
  - `derived_from_official_text`: Concept decomposed from a broader official syllabus bullet or paragraph.
  - `prescribed_textbook_toc`: Extracted from an official prescribed textbook's table of contents / chapters (e.g., Classes 6–8 where separate board syllabus PDFs are not published).
  - `reconstructed_from_official_material`: Synthesized from multiple official circulars/textbooks/frameworks.

---

## 8. Extension Conventions

`extensions` is an arbitrary JSON object (forbidden from containing student-state keys) used for board-specific metadata without breaking the C++ core struct. Documented extension keys used in this database:

| Key | Level | Boards | Type | Meaning |
|---|---|---|---|---|
| `ncf_stage` | Metadata | CBSE | `string` | NEP 2020 / NCF-SE 2023 stage (`"Middle Stage"`, `"Secondary Stage"`). |
| `ncert_textbooks` | Metadata / Subject | CBSE | `array<string>` | Prescribed NCERT textbook titles (`Poorvi`, `Ganita Prakash`, `Curiosity`, `Exploring Society`, etc.). |
| `cisce_stage` | Metadata | CISCE | `string` | CISCE curricular stage (`"Upper Primary"`, `"ICSE"`, `"ISC"`). |
| `cisce_group` | Metadata / Subject | CISCE | `string` | `"Group I"`, `"Group II"`, or `"Group III"` classification in ICSE. |
| `split_paper` | Metadata / Subject / Chapter | CISCE | `string` | Paper or sub-discipline identifier (e.g., `"English Paper 1 (Language)"`, `"Science Paper 1: Physics"`). |
| `unit_group_weightage` | Chapter | CBSE | `object` / `string` | Shared mark allocation when an exam blueprint groups multiple chapters under one combined unit weightage. |
| `optional_advanced_track_available` | Metadata | CBSE | `boolean` | Indicates an official NCF-aligned optional Advanced track document exists alongside Standard/Core syllabus (CBSE Class 9 Maths/Science). |
| `optional_advanced_source` | Metadata | CBSE | `string` | Official curriculum document ID/title for the optional Advanced track. |
| `alternative_course` | Metadata | CBSE | `object` / `string` | Alternative board course variant for the same canonical slot (e.g., CBSE Class 10 English Communicative 101 vs English Language & Literature 184; Class 11–12 English Elective 001 vs English Core 301). |
| `course_variants` | Metadata | CBSE | `array<object>` / `object` | Parallel course levels within one subject file (e.g., CBSE Class 10 Mathematics Standard `041` and Mathematics Basic `241`). |
| `programming_language` | Metadata / Subject | CBSE, CISCE | `string` | Prescribed programming language(s) (e.g., `"Python"`, `"Java"`). |
| `semester`, `monthly_distribution`, `sub_papers` | Metadata / Chapter | Optional (reserved) | `string` / `array` / `object` | Reserved board extension keys supported by schema for semesterized or modular curricula. |

---

## 9. C++20 Parser Expectations & Compatibility

1. **Uniform Deserialization**: A C++20 parser using `nlohmann::json` can map each level into fixed structs:
   - Use `j.value("field", default)` or `.contains()` + `.is_null()` checks for nullable fields (`std::optional<double>` for marks, `std::optional<int>` for `page`, `std::optional<std::string>` for `subject_code`, `chapter_number`, `section`).
   - Arrays (`chapters`, `topics`, `concepts`, `prerequisites`, `learning_objectives`, `source_references`, `source_documents`) are guaranteed to be JSON arrays when required, never `null`.
2. **Prerequisite Graph**: `concept.prerequisites` contains concept IDs defined within the same syllabus file. Parsers may build a DAG via a single `unordered_map<std::string, const Concept*>` pass over all concepts in the file. Every prerequisite reference is validated to resolve cleanly with zero cycles.
3. **Schema Versioning Policy**:
   - **Patch (`1.0.x`)**: Documentation or non-breaking enum/extension additions.
   - **Minor (`1.x.0`)**: Additive optional fields; existing C++ parsers remain forward-compatible by ignoring unknown fields.
   - **Major (`x.0.0`)**: Breaking changes to required fields or types; C++ parsers should check major version == `1`.
