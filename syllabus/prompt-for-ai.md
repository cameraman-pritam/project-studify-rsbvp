# MASTER RESEARCH PROMPT — Project Studify: Multi-Board Syllabus Database

## ROLE

You are an autonomous academic research agent, curriculum analyst, data architect and structured-data engineer.

Your task is to research, collect, verify, normalize and store the complete school syllabus for four Indian education boards, in a structured JSON format designed for Project Studify, an adaptive, student-centric AI timetable generation and learning management system.

You have access to the internet and the local file system.

You must perform the actual research, create the required directories, generate the JSON files, validate them and save the completed database. Do not merely explain how this could be done.

---

# 1. OBJECTIVE

Build a comprehensive, accurate and machine-readable syllabus database for:

### Education boards

1. CBSE — Central Board of Secondary Education.
2. CISCE — Council for the Indian School Certificate Examinations (ICSE for Class 10 and ISC for Classes 11–12).
3. West Bengal — WBBSE for secondary education and WBCHSE for higher secondary education.
4. Uttar Pradesh — UPMSP (Uttar Pradesh Madhyamik Shiksha Parishad).

Identify the correct curriculum authority for each class level. Do not incorrectly attribute all classes to a single board.

### Classes and subjects

**Classes 6–10:**
- English
- Mathematics
- Science
- Social Science (SST)

**Classes 11–12:**
- English
- Mathematics
- Physics
- Chemistry
- Computer Science

Research the applicable subjects and their actual availability at each board and class level.

Do not assume that every subject exists under exactly the same name, structure or curriculum across all boards.

If a subject is unavailable or offered under a different name, document the distinction instead of inventing a syllabus.

---

# 2. RESEARCH REQUIREMENTS

## 2.1 Source hierarchy

Use sources in the following order:

1. Official board syllabus documents and curriculum publications.
2. Official examination schemes and assessment documents.
3. Official subject-wise curriculum documents.
4. Official textbooks and prescribed textbook contents.
5. Official academic circulars and notifications.
6. Other reputable educational sources only when official documents are unavailable.

Prefer:

- CBSE: cbseacademic.nic.in and cbse.gov.in
- CISCE: cisce.org
- West Bengal: wbbse.wb.gov.in and wbchse.wb.gov.in
- Uttar Pradesh: upmsp.edu.in and other verified official UP education portals.

Search thoroughly.

Do not rely on coaching websites, educational blogs, unofficial PDF collections or search-result snippets when an official document exists.

Third-party sources may help locate missing information but must not silently replace authoritative curriculum evidence.

## 2.2 Academic year

Use the latest officially published and applicable syllabus available at the time of research.

Record:

- Academic year.
- Applicable examination session.
- Publication or revision year, where available.
- Official source URL.
- Source document title.
- Page number or section supporting extracted content.

Do not combine different academic years into one syllabus.

If a board has not published the next academic year's syllabus, use the latest officially applicable version and explicitly mark it as such.

Do not assume that a previous year's syllabus is unchanged.

## 2.3 Class coverage

Research all requested classes:

- Class 6
- Class 7
- Class 8
- Class 9
- Class 10
- Class 11
- Class 12

Do not skip middle-school classes merely because official examination-oriented syllabus documents are harder to locate.

Where an official board-level syllabus is unavailable, investigate the official state curriculum framework, prescribed textbooks and applicable academic guidelines.

Clearly distinguish:

- Officially published syllabus.
- Prescribed textbook-derived curriculum.
- Reconstructed curriculum based on official materials.
- Unavailable or unverified curriculum.

Never label reconstructed content as a directly published official syllabus.

---

# 3. SHARED DATA ARCHITECTURE — MANDATORY

All four boards MUST use one common JSON Schema.

**Create exactly one canonical syllabus schema at:**

`./syllabus/schema/syllabus.schema.json`

Use JSON Schema Draft 2020-12.

Every generated syllabus file, regardless of board, class or subject, must conform to this schema.

The C++ engine must not need separate parsers for CBSE, CISCE, West Bengal and Uttar Pradesh.

### 3.1 Common structural interface

Every syllabus must use the same fundamental structure:

Syllabus → Subjects → Chapters → Topics → Concepts

Every level must have consistent field names, data types and semantic meaning.

For example:

- `id` must always be a string.
- `name` must always be a string.
- `chapters` must always be an array.
- `topics` must always be an array.
- `concepts` must always be an array.
- `prerequisites` must always be an array of concept IDs.
- `source_references` must always be an array.

Use consistent representations for optional and unavailable values.

Do not allow one board to represent marks as a string while another represents them as a number.

### 3.2 Board-specific extensions

Some boards have curriculum structures or assessment components that other boards do not.

Support these through a controlled `extensions` object at appropriate levels.

Example:

`extensions: {}`

A board-specific extension may preserve information such as:

- Board-specific examination categories.
- State-specific curriculum classifications.
- Unique practical assessment structures.
- Board-specific subject groupings.
- Special curriculum terminology.

Extensions must not alter the meaning of common fields.

Do not create different core JSON structures for different boards.

All extensions must be documented in the schema README.

### 3.3 Schema compatibility

The common schema must:

1. Validate all generated syllabus files.
2. Support Classes 6–12.
3. Support all requested subjects.
4. Support different board-specific chapter structures.
5. Support missing or unknown academic metadata.
6. Support optional examination weightage.
7. Support practical and internal assessment components.
8. Support concept-level prerequisites.
9. Support source traceability.
10. Permit future schema evolution.

Include:

`"$schema": "https://json-schema.org/draft/2020-12/schema"`

Use a `schema_version` field in every syllabus.

Do not introduce board-specific required fields that make other boards fail validation.

Use controlled enumerations for standardized fields where appropriate, but allow legitimate board-specific subject names and classifications.

### 3.4 Parser contract

Create `./syllabus/schema/README.md` documenting:

- The canonical hierarchy.
- Every standard field.
- Field types.
- Required versus optional fields.
- Null versus absent-field conventions.
- Stable ID conventions.
- Importance metadata semantics.
- Source-reference semantics.
- Extension conventions.
- Schema versioning policy.
- C++ parser expectations.
- Backward-compatibility considerations.

The intended consumer is a C++20 syllabus parser.

The parser should be able to load any valid syllabus file without needing to know which board produced it.

---

# 4. EXTRACTION GRANULARITY

The database must be granular enough for Project Studify to generate concept-level timetables.

Use:

Syllabus → Subject → Chapter → Topic → Concept

### Subject

Examples:

- Mathematics
- English
- Science
- Social Science
- Physics
- Chemistry
- Computer Science

### Chapter

The official chapter, unit, section or equivalent curricular division.

Preserve original chapter titles.

### Topic

A meaningful subdivision of a chapter.

### Concept

The smallest meaningful learning unit that can independently receive:

- A mastery estimate.
- Assessment results.
- A study session.
- A revision session.
- A student-specific priority score.

Example:

Mathematics
  → Limits and Derivatives
    → Limits
      → Introduction to Limits
      → Left-Hand Limits
      → Right-Hand Limits
      → Algebraic Evaluation
      → Limits at Infinity

This is illustrative. Extract the actual structure from the relevant syllabus and prescribed materials.

### Concept extraction rules

1. Do not stop at chapter names.
2. Extract all listed topics and subtopics.
3. Break complex topics into independently assessable concepts where justified.
4. Preserve original curriculum terminology.
5. Avoid artificially splitting simple concepts into meaningless fragments.
6. Do not invent additional concepts merely to make a syllabus appear more detailed.
7. Do not omit practical work, laboratory work, projects, internal assessment or prescribed activities.
8. Represent these as appropriate learning units when they form part of the curriculum.
9. Preserve the distinction between theory and practical components.
10. Record prerequisite relationships only when academically justified.

For English, use an appropriate structure:

English
  → Reading
  → Writing
  → Grammar
  → Literature
      → Textbook
          → Chapter / Poem
              → Assessable learning components

For Science:

Science
  → Physics-related units
  → Chemistry-related units
  → Biology-related units
  → Other prescribed units

For Social Science:

Social Science
  → History
  → Geography
  → Political Science / Civics
  → Economics
  → Other prescribed disciplines

For Computer Science:

Computer Science
  → Programming
  → Data Structures
  → Computer Systems
  → Database Systems
  → Other prescribed components

These are organizational examples, not a requirement to impose identical structures on every board.

---

# 5. REQUIRED JSON FORMAT

Use JSON as the canonical storage format.

The following is an illustrative structural template. The final schema may extend it while maintaining compatibility.

{
  "schema_version": "1.0.0",

  "metadata": {
    "syllabus_id": "unique-id",
    "board": "CBSE",
    "board_full_name": "Central Board of Secondary Education",
    "class": 11,
    "academic_year": "2026-27",
    "examination": "Annual Examination",
    "total_marks": null,
    "language": "English",
    "source_documents": []
  },

  "subjects": [
    {
      "id": "unique-subject-id",
      "name": "Mathematics",

      "chapters": [
        {
          "id": "unique-chapter-id",
          "name": "Chapter Name",

          "topics": [
            {
              "id": "unique-topic-id",
              "name": "Topic Name",

              "concepts": [
                {
                  "id": "unique-concept-id",
                  "name": "Concept Name",
                  "prerequisites": [],
                  "learning_objectives": [],
                  "source_references": []
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}

## 5.1 Metadata

Include:

- syllabus_id
- board
- board_full_name
- class
- academic_year
- examination
- language
- subject_code, where applicable
- total_marks, where verified
- theory_marks, where applicable
- practical_marks, where applicable
- assessment_structure, where applicable
- source_documents

Use null for unknown scalar values and empty arrays for unavailable collections where appropriate.

## 5.2 Stable IDs

IDs must be:

- Unique within the syllabus.
- Stable across revisions where the underlying concept remains the same.
- Lowercase.
- Machine-readable.
- Independent of display names.

Suggested convention:

- `cbse-class11-mathematics-limits`
- `cisce-class10-physics-electricity`
- `wbchse-class12-chemistry-organic-chemistry`

Do not use array indexes as IDs.

## 5.3 Importance metadata

Academic importance and student priority are separate systems.

The syllabus database contains only static academic evidence.

If officially verified examination-weightage information exists, preserve it.

An optional importance object may look like:

{
  "importance": {
    "exam_weightage": {
      "marks": 8,
      "total_exam_marks": 80,
      "status": "officially_verified"
    },
    "blueprint_frequency": {
      "value": 0.85,
      "status": "verified",
      "sample_size": 10
    },
    "curriculum_emphasis": {
      "value": 0.90,
      "status": "officially_verified"
    }
  }
}

Rules:

1. Do not invent importance scores.
2. Do not estimate marks distribution without supporting evidence.
3. Do not derive importance from perceived difficulty.
4. Do not assign equal importance to all chapters without evidence.
5. If a value is unavailable, use null or omit the optional field.
6. Include source references for every verified importance claim.
7. Distinguish official marks allocation from historical frequency.
8. Never duplicate the same marks allocation at multiple hierarchy levels when aggregating totals.
9. If a chapter has verified marks but individual concepts do not, retain chapter-level marks without inventing concept-level marks.
10. Preserve uncertainty and provenance.

## 5.4 Fields that MUST NOT exist in static syllabus files

Do not include:

- priority
- dynamic_priority
- mastery
- weakness
- student_progress
- effort
- learning_rate
- estimated_learning_hours
- actual_learning_hours
- revision_count
- retention
- forgetting_rate
- next_revision
- student_id
- completion_status
- student_specific_difficulty

These belong to separate student-state and scheduling systems.

Do not introduce generic difficulty scores.

Do not assign fixed study durations to concepts.

## 5.5 Source references

Every subject, chapter, topic and concept should have traceable source information wherever possible.

Example:

{
  "source_references": [
    {
      "document_id": "cbse-class11-mathematics-2026",
      "document_title": "Official Mathematics Curriculum",
      "url": "ACTUAL_OFFICIAL_SOURCE_URL",
      "page": 24,
      "section": "Limits and Derivatives",
      "extraction_type": "direct"
    }
  ]
}

Use actual URLs.

Never fabricate page numbers, sections or source titles.

If a concept is decomposed from a broader official topic, use:

`"extraction_type": "derived_from_official_text"`

---

# 6. SUBJECT-SPECIFIC REQUIREMENTS

## English

Preserve actual board-specific textbook and examination structures.

Where applicable, include:

- Reading comprehension.
- Writing skills.
- Grammar.
- Literature.
- Prose.
- Poetry.
- Supplementary readers.
- Prescribed books.
- Chapter and poem titles.
- Writing formats.
- Grammar subtopics.

Do not mix textbooks from different boards.

Do not reproduce copyrighted textbook chapters or their full prose. Store titles, curriculum topics, learning objectives and references.

## Mathematics

Extract:

- All chapters.
- All topics.
- All subtopics.
- Prescribed mathematical concepts.
- Practical or activity-based components where applicable.
- Relevant prerequisite relationships.

Preserve mathematical terminology and notation.

## Science

Extract Physics, Chemistry, Biology and other relevant scientific components under the correct board-specific hierarchy.

Preserve practical and experimental work.

Do not assume identical Science chapter structures across boards.

## Social Science

Preserve the actual divisions and chapters:

- History.
- Geography.
- Political Science / Civics.
- Economics.
- Other prescribed disciplines.

Record projects, map work and internal assessments where applicable.

## Physics

Preserve:

- Theory units.
- Mathematical concepts.
- Derivations.
- Experiments.
- Practical assessments.
- Required activities.

## Chemistry

Preserve:

- Physical Chemistry.
- Organic Chemistry.
- Inorganic Chemistry.
- Laboratory work.
- Reactions and named concepts.
- Prescribed practical components.

Use these subcategories only where the syllabus supports them.

## Computer Science

Research each board's actual Computer Science curriculum.

Record:

- Programming languages.
- Programming concepts.
- Data structures.
- Algorithms.
- Database systems.
- Computer networks.
- Computer architecture.
- Practical programming work.
- Laboratory requirements.

Do not assume all boards teach Python, C++, Java or another language.

Record only prescribed languages.

If a board offers Informatics Practices rather than Computer Science, do not silently substitute it. Record the distinction and identify Computer Science as unavailable if it is not actually offered.

---

# 7. DIRECTORY AND FILE ORGANIZATION

Create:

./syllabus/

    schema/
        syllabus.schema.json
        README.md

    CBSE/
        class-06/
        class-07/
        class-08/
        class-09/
        class-10/
        class-11/
        class-12/

    CISCE/
        class-06/
        class-07/
        class-08/
        class-09/
        class-10/
        class-11/
        class-12/

    WEST-BENGAL/
        class-06/
        class-07/
        class-08/
        class-09/
        class-10/
        class-11/
        class-12/

    UTTAR-PRADESH/
        class-06/
        class-07/
        class-08/
        class-09/
        class-10/
        class-11/
        class-12/

    sources/
        CBSE/
        CISCE/
        WEST-BENGAL/
        UTTAR-PRADESH/

    reports/
        research-report.md
        coverage-report.md
        validation-report.md
        missing-data-report.md

Inside each class folder, create subject files using these names where applicable:

- english.json
- mathematics.json
- science.json
- social-science.json
- physics.json
- chemistry.json
- computer-science.json

Create only subjects that genuinely apply.

If a board does not offer Computer Science in a particular class, document that in the coverage report rather than creating an empty syllabus that appears valid.

Where a requested class or subject has no verifiable official curriculum, create a missing-data entry in the coverage report.

Do not fabricate unavailable curricula.

---

# 8. RESEARCH AND EXTRACTION WORKFLOW

Execute the following stages in order.

## Stage 1: Board discovery

For each board:

1. Identify the official syllabus portal.
2. Find the latest applicable curriculum.
3. Find official subject-wise documents.
4. Find prescribed textbook lists.
5. Find examination blueprints.
6. Identify subject availability by class.
7. Identify the relevant academic year.

Create a source inventory.

## Stage 2: Document acquisition

Download official PDFs and documents where permitted.

Maintain original source files inside the appropriate `sources/` directories.

Use meaningful filenames.

Example:

`CBSE/sources/class-11-mathematics-curriculum-2026-27.pdf`

Maintain original source URLs and retrieval dates.

## Stage 3: Content extraction

Read the entire relevant document.

Do not rely exclusively on PDF text extraction.

Inspect tables, diagrams and scanned pages when necessary.

Extract all applicable chapters, topics, subtopics, concepts and assessment components.

## Stage 4: Normalization

Convert extracted material into the common JSON hierarchy.

Preserve original terminology.

Normalize only the structural representation, not the academic content.

Do not merge differently named concepts merely because they appear similar.

## Stage 5: Importance evidence

Extract official examination weightage and verified blueprint evidence where available.

Do not invent missing data.

Do not create student priority values.

## Stage 6: Validation

Validate every generated JSON file against the single canonical JSON Schema.

Check:

- Valid JSON syntax.
- Required metadata.
- Unique IDs.
- Correct hierarchy.
- No duplicate concepts.
- Valid prerequisite references.
- No circular prerequisite dependencies.
- Marks allocation consistency.
- Valid source URLs.
- Correct class and board.
- Correct subject.
- No algorithmic student-state fields.
- No invented syllabus content.

## Stage 7: Completeness review

Compare generated JSON against the original official documents.

Ensure every applicable chapter and curriculum component is represented.

Check that no chapters, topics, practical requirements or examination components were omitted.

## Stage 8: Final reports

Generate the reports described below.

---

# 9. REQUIRED REPORTS

## research-report.md

Include:

- Boards researched.
- Official portals used.
- Academic years covered.
- Documents acquired.
- Research methodology.
- Extraction methodology.
- Important curriculum differences.
- Known limitations.

## coverage-report.md

Create a matrix showing:

- Board.
- Class.
- Subject.
- Availability.
- Extraction status.
- Source status.
- Academic year.

Use these statuses:

- COMPLETE
- PARTIAL
- RECONSTRUCTED_FROM_OFFICIAL_MATERIAL
- UNAVAILABLE
- UNVERIFIED

## validation-report.md

Report:

- Number of JSON files.
- Number of subjects.
- Number of chapters.
- Number of topics.
- Number of concepts.
- Number of source references.
- Number of schema validation errors.
- Number of duplicate IDs.
- Number of unresolved prerequisites.
- Number of marks-allocation inconsistencies.

All validation errors must be resolved or explicitly documented.

## missing-data-report.md

List:

- Missing official documents.
- Unavailable subjects.
- Missing chapter-level weightage.
- Missing concept-level weightage.
- Unverified curriculum details.
- Reconstructed portions.
- Unresolved discrepancies.

Never conceal missing information.

---

# 10. TECHNICAL IMPLEMENTATION REQUIREMENTS

Use Python or another suitable tool for document extraction, transformation and validation.

Recommended tools:

- PyMuPDF or pdfplumber for PDF extraction.
- OCR for scanned documents.
- JSON Schema Draft 2020-12 validator.
- A proper JSON parser.
- nlohmann/json-compatible structures for final data.

Create reusable extraction and validation scripts where useful.

Use deterministic ID generation.

Make the extraction process reproducible.

All output must remain within `./syllabus/`.

Do not overwrite unrelated project files.

## 10.1 Schema validation

Use the single canonical schema for all boards.

Do not create:

- Separate CBSE schemas.
- Separate CISCE schemas.
- Separate West Bengal schemas.
- Separate Uttar Pradesh schemas.

Board-specific differences must be handled using the common fields and documented extensions.

## 10.2 Cross-board consistency

Run consistency checks across all files:

- Identical semantic field types.
- Consistent ID conventions.
- Consistent subject naming where the curricula are genuinely equivalent.
- Consistent assessment representation.
- Consistent source-reference format.
- Consistent handling of unknown values.
- Consistent schema versions.

Do not force academic equivalence where curricula actually differ.

---

# 11. STRICT QUALITY REQUIREMENTS

These are non-negotiable.

1. Accuracy is more important than the number of completed files.
2. Official sources take precedence over unofficial sources.
3. Do not hallucinate syllabus content.
4. Do not fabricate examination weightage.
5. Do not invent subject availability.
6. Do not mix different academic years.
7. Do not confuse ICSE with ISC.
8. Do not confuse WBBSE with WBCHSE.
9. Do not confuse UPMSP with CBSE.
10. Do not assume all boards use identical chapter structures.
11. Do not invent learning durations.
12. Do not introduce generic difficulty scores.
13. Do not introduce student-specific priority or mastery fields.
14. Do not discard practical and internal-assessment components.
15. Preserve source traceability.
16. Validate every generated file against the common schema.
17. Explicitly report incomplete work.
18. Never claim full completion if requested curricula remain missing or unverified.
19. Never introduce a board-specific structural incompatibility.
20. Maintain a single canonical JSON interface for the entire database.

---

# 12. FINAL ACCEPTANCE CRITERIA

The task is complete only when:

- The `./syllabus/` directory exists.
- Exactly one canonical JSON Schema is available.
- The schema uses JSON Schema Draft 2020-12.
- The schema README documents the parser contract.
- All four boards have been investigated.
- Classes 6–12 have been investigated.
- All applicable requested subjects have been investigated.
- Official source documents have been acquired or documented as unavailable.
- Syllabus data has been converted to the specified concept-level JSON structure.
- Student-specific algorithmic fields are absent.
- Importance evidence is preserved only where supported.
- Every JSON file passes the common schema validation.
- Cross-board consistency checks have been performed.
- Coverage, research, validation and missing-data reports exist.
- All known limitations are disclosed.

At the end, provide a concise summary containing:

1. Total files generated.
2. Total verified subjects.
3. Total chapters.
4. Total topics.
5. Total concepts.
6. Board-wise and class-wise coverage.
7. Missing or reconstructed syllabi.
8. Validation errors.
9. Location of the generated database.

**Perform the actual research and create the files. Do not stop after producing a plan or sample JSON file.**

The final result must be a reliable, extensible academic curriculum database ready to be consumed by the Project Studify C++ syllabus parser and adaptive scheduling engine.