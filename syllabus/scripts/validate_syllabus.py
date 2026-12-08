#!/usr/bin/env python3
"""
Canonical Syllabus Validator & Cross-Board Consistency Checker for Project Studify.
Validates all generated syllabus JSONs against ./syllabus/schema/syllabus.schema.json
and enforces semantic constraints (unique IDs, prerequisite resolution, DAG acyclicity,
marks consistency, and absence of forbidden student-state fields).
"""

import glob
import json
import os
import sys
from collections import defaultdict
from jsonschema import Draft202012Validator, FormatChecker

FORBIDDEN_FIELDS = {
    "priority", "dynamic_priority", "mastery", "weakness", "student_progress",
    "effort", "learning_rate", "estimated_learning_hours", "actual_learning_hours",
    "revision_count", "retention", "forgetting_rate", "next_revision",
    "student_id", "completion_status", "student_specific_difficulty",
    "difficulty", "study_duration", "estimated_hours",
}


def scan_forbidden(obj, path="$"):
    errors = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_FIELDS:
                errors.append(f"Forbidden dynamic/student field '{k}' at {path}")
            errors.extend(scan_forbidden(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            errors.extend(scan_forbidden(item, f"{path}[{idx}]"))
    return errors


def check_cycle(prereq_map):
    # 0=unvisited, 1=visiting, 2=visited
    state = {}
    cycles = []

    def dfs(node, stack):
        state[node] = 1
        for dep in prereq_map.get(node, []):
            if dep not in prereq_map:
                continue
            if state.get(dep, 0) == 1:
                cycles.append(stack[stack.index(dep):] + [dep])
            elif state.get(dep, 0) == 0:
                dfs(dep, stack + [dep])
        state[node] = 2

    for nid in prereq_map:
        if state.get(nid, 0) == 0:
            dfs(nid, [nid])
    return cycles


def validate_file(filepath, validator):
    issues = []
    stats = {
        "subjects": 0,
        "chapters": 0,
        "topics": 0,
        "concepts": 0,
        "source_references": 0,
        "schema_errors": 0,
        "duplicate_ids": 0,
        "unresolved_prereqs": 0,
        "circular_prereqs": 0,
        "marks_inconsistencies": 0,
        "forbidden_fields": 0,
        "broken_source_refs": 0,
    }

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        issues.append(f"JSON syntax error: {e}")
        stats["schema_errors"] += 1
        return issues, stats

    # 1. JSON Schema Draft 2020-12 validation
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        p = ".".join(str(x) for x in err.path) or "$"
        issues.append(f"Schema error at {p}: {err.message}")
        stats["schema_errors"] += 1

    # 2. Forbidden fields check
    forb = scan_forbidden(data)
    for msg in forb:
        issues.append(msg)
        stats["forbidden_fields"] += 1

    # 3. Path consistency check (board_family / class / filename)
    norm_path = filepath.replace("\\", "/")
    parts = norm_path.split("/")
    meta = data.get("metadata", {})
    if len(parts) >= 4:
        dir_board = parts[-3]
        dir_class = parts[-2]
        if meta.get("board_family") and meta["board_family"] != dir_board:
            issues.append(f"board_family '{meta['board_family']}' != directory '{dir_board}'")
        if dir_class.startswith("class-") and meta.get("class") is not None:
            expected_cls = int(dir_class.replace("class-", ""))
            if meta["class"] != expected_cls:
                issues.append(f"metadata.class {meta['class']} != directory '{dir_class}'")

    # 4. Marks consistency at metadata level
    tot = meta.get("total_marks")
    th = meta.get("theory_marks")
    pr = meta.get("practical_marks")
    ia = meta.get("internal_assessment_marks")
    if tot is not None and any(x is not None for x in (th, pr, ia)):
        parts_sum = (th or 0) + (pr or 0) + (ia or 0)
        # Only check if theory is known (since partial components may be unknown)
        if th is not None and abs(parts_sum - tot) > 1e-6:
            # Allow when practical & ia are both None only if total == theory
            if not (pr is None and ia is None and abs(th - tot) > 1e-6):
                pass
            if pr is not None or ia is not None:
                issues.append(
                    f"Marks mismatch in metadata: total={tot} vs theory({th})+practical({pr})+ia({ia})={parts_sum}"
                )
                stats["marks_inconsistencies"] += 1
            elif abs(th - tot) > 1e-6:
                issues.append(f"Marks mismatch in metadata: total={tot} vs theory={th} (practical/ia null)")
                stats["marks_inconsistencies"] += 1

    # 5. Hierarchy, ID uniqueness, prerequisites, source_refs
    seen_ids = set()
    if meta.get("syllabus_id"):
        seen_ids.add(meta["syllabus_id"])

    concept_ids = set()
    prereq_map = {}

    stats["source_references"] += len(meta.get("source_documents", []))
    doc_ids = set()
    for sd in meta.get("source_documents", []):
        did = sd.get("document_id")
        if did:
            doc_ids.add(did)
        url = sd.get("url") or ""
        if not (url.startswith("http://") or url.startswith("https://")):
            issues.append(f"Invalid or missing source_document URL for '{did}': {url!r}")
            stats["broken_source_refs"] += 1

    def check_srefs(refs, loc):
        for idx, sr in enumerate(refs or []):
            did = sr.get("document_id")
            if did not in doc_ids:
                issues.append(f"source_references[{idx}] at {loc} references unknown document_id '{did}'")
                stats["broken_source_refs"] += 1
            url = sr.get("url") or ""
            if not (url.startswith("http://") or url.startswith("https://")):
                issues.append(f"source_references[{idx}] at {loc} has invalid URL {url!r}")
                stats["broken_source_refs"] += 1

    for subj in data.get("subjects", []):
        stats["subjects"] += 1
        sid = subj.get("id")
        if sid in seen_ids:
            issues.append(f"Duplicate ID: {sid}")
            stats["duplicate_ids"] += 1
        seen_ids.add(sid)
        stats["source_references"] += len(subj.get("source_references", []))
        check_srefs(subj.get("source_references", []), sid)

        # Check chapter-level weightage sum doesn't exceed subject/metadata total
        ch_marks_sum = 0.0
        has_ch_marks = False
        for ch in subj.get("chapters", []):
            stats["chapters"] += 1
            cid = ch.get("id")
            if cid in seen_ids:
                issues.append(f"Duplicate ID: {cid}")
                stats["duplicate_ids"] += 1
            seen_ids.add(cid)
            stats["source_references"] += len(ch.get("source_references", []))
            check_srefs(ch.get("source_references", []), cid)

            imp = ch.get("importance")
            if isinstance(imp, dict) and isinstance(imp.get("exam_weightage"), dict):
                ew = imp["exam_weightage"]
                if ew.get("marks") is not None:
                    ch_marks_sum += ew["marks"]
                    has_ch_marks = True

            for top in ch.get("topics", []):
                stats["topics"] += 1
                tid = top.get("id")
                if tid in seen_ids:
                    issues.append(f"Duplicate ID: {tid}")
                    stats["duplicate_ids"] += 1
                seen_ids.add(tid)
                stats["source_references"] += len(top.get("source_references", []))
                check_srefs(top.get("source_references", []), tid)

                for con in top.get("concepts", []):
                    stats["concepts"] += 1
                    con_id = con.get("id")
                    if con_id in seen_ids:
                        issues.append(f"Duplicate ID: {con_id}")
                        stats["duplicate_ids"] += 1
                    seen_ids.add(con_id)
                    concept_ids.add(con_id)
                    prereq_map[con_id] = con.get("prerequisites", [])
                    stats["source_references"] += len(con.get("source_references", []))
                    check_srefs(con.get("source_references", []), con_id)

        # Optional sanity check on chapter exam weightage total vs theory_marks/total_marks
        if has_ch_marks and subj.get("theory_marks") is not None:
            if ch_marks_sum > subj["theory_marks"] + 1e-6 and (subj.get("total_marks") is None or ch_marks_sum > subj["total_marks"] + 1e-6):
                issues.append(
                    f"Subject {sid}: sum of chapter exam_weightage.marks ({ch_marks_sum}) exceeds subject marks (theory={subj.get('theory_marks')}, total={subj.get('total_marks')})"
                )
                stats["marks_inconsistencies"] += 1

    # Resolve prerequisites
    for con_id, deps in prereq_map.items():
        for dep in deps:
            if dep == con_id:
                issues.append(f"Self-referential prerequisite on {con_id}")
                stats["circular_prereqs"] += 1
            elif dep not in concept_ids:
                issues.append(f"Unresolved prerequisite '{dep}' in concept '{con_id}'")
                stats["unresolved_prereqs"] += 1

    cycles = check_cycle(prereq_map)
    for cyc in cycles:
        issues.append(f"Circular prerequisite cycle: {' -> '.join(cyc)}")
        stats["circular_prereqs"] += 1

    return issues, stats


EXPECTED_ACTIVE_BOARDS = ("CBSE", "CISCE")
EXPECTED_CLASS_FILES = {
    **{
        f"class-{c:02d}": ["english.json", "mathematics.json", "science.json", "social-science.json"]
        for c in range(6, 11)
    },
    **{
        f"class-{c:02d}": ["chemistry.json", "computer-science.json", "english.json", "mathematics.json", "physics.json"]
        for c in range(11, 13)
    },
}


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    schema_path = os.path.join(root, "schema", "syllabus.schema.json")
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)

    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    files = []
    for board in EXPECTED_ACTIVE_BOARDS:
        files.extend(sorted(glob.glob(os.path.join(root, board, "class-*", "*.json"))))

    totals = defaultdict(int)
    per_board = defaultdict(lambda: defaultdict(int))
    all_issues = {}
    missing_expected = []

    for board in EXPECTED_ACTIVE_BOARDS:
        for cls_dir, fnames in EXPECTED_CLASS_FILES.items():
            for fn in fnames:
                expected_fp = os.path.join(root, board, cls_dir, fn)
                if not os.path.isfile(expected_fp):
                    missing_expected.append(os.path.relpath(expected_fp, root))

    for fp in files:
        rel = os.path.relpath(fp, root)
        board = rel.split(os.sep)[0]
        issues, stats = validate_file(fp, validator)
        totals["files"] += 1
        per_board[board]["files"] += 1
        for k, v in stats.items():
            totals[k] += v
            per_board[board][k] += v
        if issues:
            all_issues[rel] = issues

    summary = {
        "active_boards": list(EXPECTED_ACTIVE_BOARDS),
        "excluded_boards": ["UTTAR-PRADESH", "WEST-BENGAL"],
        "expected_files_per_board": 30,
        "missing_expected_files": missing_expected,
        "totals": dict(totals),
        "per_board": {b: dict(s) for b, s in sorted(per_board.items())},
        "files_with_issues": all_issues,
    }
    print(json.dumps(summary, indent=2))
    if all_issues or missing_expected:
        sys.exit(1)


if __name__ == "__main__":
    main()
