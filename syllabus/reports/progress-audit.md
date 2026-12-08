# Project Studify — Syllabus Database Progress & Final Audit

**Date:** 2026-12-08  
**Project Root:** `/home/pritam/Projects/project-studify-rsbvp`  
**Active Scope:** CBSE (Classes 6–12) and CISCE (Classes 6–12) — **60 canonical JSON files**  
**Dropped Scope (Per User Instruction, 2026-12-08):** West Bengal (`WEST-BENGAL`: WBBSE / WBCHSE) and Uttar Pradesh (`UTTAR-PRADESH`: SCERT-UP / UPMSP)

---

## 1. Existing Directory Structure

```text
./syllabus/
├── CBSE/
│   ├── class-06/  (4 JSON files: english, mathematics, science, social-science)
│   ├── class-07/  (4 JSON files)
│   ├── class-08/  (4 JSON files)
│   ├── class-09/  (4 JSON files)
│   ├── class-10/  (4 JSON files)
│   ├── class-11/  (5 JSON files: chemistry, computer-science, english, mathematics, physics)
│   └── class-12/  (5 JSON files)
├── CISCE/
│   ├── class-06/  (4 JSON files: english, mathematics, science, social-science)
│   ├── class-07/  (4 JSON files)
│   ├── class-08/  (4 JSON files)
│   ├── class-09/  (4 JSON files)
│   ├── class-10/  (4 JSON files)
│   ├── class-11/  (5 JSON files: chemistry, computer-science, english, mathematics, physics)
│   └── class-12/  (5 JSON files)
├── UTTAR-PRADESH/  (empty class-06..12 scaffold directories; dropped per user request)
├── WEST-BENGAL/    (empty class-06..12 scaffold directories; dropped per user request)
├── reports/
│   ├── progress-audit.md
│   ├── research-report.md
│   ├── coverage-report.md
│   ├── validation-report.md
│   └── missing-data-report.md
├── schema/
│   ├── README.md
│   └── syllabus.schema.json
├── scripts/
│   ├── common_builder.py
│   ├── validate_syllabus.py
│   ├── build_cbse_middle.py
│   ├── build_cbse_sec.py
│   ├── build_cisce_up.py
│   └── build_cisce_sec.py
└── sources/
    ├── CBSE/          (36 PDFs)
    ├── CISCE/         (31 PDFs)
    ├── UTTAR-PRADESH/ (35 pre-existing source PDFs preserved; excluded from build)
    └── WEST-BENGAL/   (25 pre-existing source PDFs preserved; excluded from build)
```

---

## 2. Files and Components Present

| Path | Description | Status |
| :--- | :--- | :--- |
| `./syllabus/schema/syllabus.schema.json` | JSON Schema Draft 2020-12 canonical syllabus contract | COMPLETE |
| `./syllabus/schema/README.md` | C++20 `nlohmann::json` contract, conventions, and documented `extensions` | COMPLETE (updated) |
| `./syllabus/scripts/common_builder.py` | Deterministic `IdRegistry`, `slugify`, source-reference & weightage builders | COMPLETE |
| `./syllabus/scripts/validate_syllabus.py` | Draft 2020-12 schema validator + ID, DAG, marks, forbidden-field, URL, and `document_id` checks | COMPLETE (enhanced) |
| `./syllabus/scripts/build_cbse_middle.py` | Generator for CBSE Classes 6–8 (12 JSONs from NCERT textbooks) | COMPLETE |
| `./syllabus/scripts/build_cbse_sec.py` | Generator for CBSE Classes 9–12 (18 JSONs from CBSE 2026–27 syllabi) | COMPLETE |
| `./syllabus/scripts/build_cisce_up.py` | Generator for CISCE Classes 6–8 (12 JSONs from CISCE Upper Primary framework) | COMPLETE |
| `./syllabus/scripts/build_cisce_sec.py` | Generator for ICSE Classes 9–10 and ISC Classes 11–12 (18 JSONs) | COMPLETE |
| `./syllabus/CBSE/class-{06..12}/*.json` | 30 generated CBSE syllabus JSON files | COMPLETE & VALIDATED |
| `./syllabus/CISCE/class-{06..12}/*.json` | 30 generated CISCE syllabus JSON files | COMPLETE & VALIDATED |
| `./syllabus/reports/*.md` | All 5 audit, research, coverage, validation, and missing-data reports | COMPLETE |

---

## 3. Work Completed and Verified

1. **Canonical Schema & C++20 Contract**: Single Draft 2020-12 JSON Schema (`syllabus.schema.json`) shared across all boards, enforcing `Syllabus -> Subjects -> Chapters -> Topics -> Concepts`, forbidden student-state field rejection, numeric marks uniformity, and documented `extensions` in `syllabus/schema/README.md`.
2. **CBSE Database (30/30 files)**: Built from official NCERT `2026-27` reprints (Classes 6–8, marked `prescribed_textbook_derived`) and official CBSE `2026-27` Secondary & Senior Secondary curriculum PDFs (Classes 9–12, marked `officially_published_syllabus`).
3. **CISCE Database (30/30 files)**: Built from CISCE's official `Curriculum for Upper Primary Classes (VI - VIII)` (Classes 6–8), ICSE `2028` (Class 9) & `2027` (Class 10) syllabi, and ISC `2028` (Class 11) & `2027` (Class 12) syllabi — all 30 marked `officially_published_syllabus`, faithfully separating split papers (`Science Paper 1/2/3`, `H.C.G. Paper 1/2`, `English Paper 1/2`) via multiple `Subject` objects (`availability: "split_disciplines"`).
4. **Scope Revision Applied**: Per explicit user instruction on `2026-12-08` (*"okay drop wb and up boards"*), West Bengal (`WBBSE` / `WBCHSE`) and Uttar Pradesh (`SCERT-UP` / `UPMSP`) were excluded from JSON generation and active validation while preserving pre-existing source PDFs untouched.

---

## 4. Work Partially Completed / Excluded by Scope

- **UTTAR-PRADESH (`SCERT-UP` / `UPMSP`)**: Excluded from active build/database per user instruction; `class-06..12` JSON folders remain empty and pre-existing source PDFs in `./syllabus/sources/UTTAR-PRADESH/` were left intact.
- **WEST-BENGAL (`WBBSE` / `WBCHSE`)**: Excluded from active build/database per user instruction; `class-06..12` JSON folders remain empty and pre-existing source PDFs in `./syllabus/sources/WEST-BENGAL/` were left intact.

---

## 5. Final Validation Summary

Running `validate_syllabus.py` across the 60 active syllabus JSON files (`30` CBSE + `30` CISCE) completed with **exit code 0**:
- `missing_expected_files`: `[]`
- `schema_errors`: `0`
- `duplicate_ids`: `0`
- `unresolved_prereqs`: `0`
- `circular_prereqs`: `0`
- `marks_inconsistencies`: `0`
- `forbidden_fields`: `0`
- `broken_source_refs`: `0`
