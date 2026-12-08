# Project Studify — Validation Report

**Date:** 2026-12-08  
**Validator Script:** `./syllabus/scripts/validate_syllabus.py`  
**Schema:** `./syllabus/schema/syllabus.schema.json` (JSON Schema Draft 2020-12)  
**C++ Contract:** `./syllabus/schema/README.md`

---

## 1. Validation Scope & Checks Performed

`validate_syllabus.py` executes the following automated checks across every active board (`CBSE`, `CISCE`) and class folder (`class-06` through `class-12`):

1. **Matrix Completeness**: Verifies all 30 expected class-subject JSON files exist for both `CBSE` and `CISCE` (`60` expected files total).
2. **JSON Syntax & Draft 2020-12 Schema Compliance**: Strict schema validation (`FormatChecker` enabled, `additionalProperties: false` enforced on schema objects).
3. **Forbidden Dynamic / Student Fields Scan**: Confirms total absence of all 19 forbidden fields (`priority`, `dynamic_priority`, `mastery`, `weakness`, `student_progress`, `effort`, `learning_rate`, `estimated_learning_hours`, `actual_learning_hours`, `revision_count`, `retention`, `forgetting_rate`, `next_revision`, `student_id`, `completion_status`, `student_specific_difficulty`, `difficulty`, `study_duration`, `estimated_hours`) at every tree depth.
4. **Directory / Metadata Consistency**: Verifies `metadata.board_family` and `metadata.class` match directory structure (`{BOARD}/class-{NN}/`).
5. **Marks & Weightage Integrity**: Verifies `total_marks == theory_marks + practical_marks + internal_assessment_marks` whenever components are non-null, and checks that chapter `exam_weightage.marks` sums do not exceed subject marks.
6. **ID Uniqueness**: Verifies zero duplicate `syllabus_id`, `subject.id`, `chapter.id`, `topic.id`, and `concept.id` values per file, matching `^[a-z0-9]+(?:-[a-z0-9]+)*$`.
7. **Prerequisite Graph Integrity**: Verifies every concept `prerequisites[]` ID resolves within the file and that the prerequisite graph forms a strict DAG with zero self-loops or cycles.
8. **Source Provenance Integrity**: Verifies every `source_references[].document_id` matches an entry in `metadata.source_documents[]` and that all source URLs use valid `http://` or `https://` schemes.

---

## 2. Automated Run Summary

Command executed:
```bash
scratch/.venv/bin/python syllabus/scripts/validate_syllabus.py
```

| Board | Files Validated | Missing Files | Subjects | Chapters | Topics | Concepts | Source Refs | Schema Errors | Duplicate IDs | Unresolved Prereqs | Circular Prereqs | Marks Mismatches | Forbidden Fields | Broken Source Refs |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CBSE** | 30 | 0 | 30 | 272 | 405 | 698 | 1,445 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **CISCE** | 30 | 0 | 49 | 364 | 399 | 644 | 1,492 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **60** | **0** | **79** | **636** | **804** | **1,342** | **2,937** | **0** | **0** | **0** | **0** | **0** | **0** | **0** |

**Result:** **PASS** (exit code `0`, `files_with_issues: {}`).
