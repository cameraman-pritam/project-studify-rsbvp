#!/usr/bin/env python3
"""
Shared deterministic builders, slugifiers, and schema-compliant helpers
for Project Studify syllabus extraction scripts.
"""

import json
import os
import re
import unicodedata

RETRIEVAL_DATE = "2026-12-07"


def slugify(text: str, max_len: int = 48) -> str:
    """Deterministic ASCII lowercase hyphenated slug."""
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if not s:
        s = "unit"
    if len(s) > max_len:
        s = s[:max_len].rstrip("-")
    return s or "unit"


class IdRegistry:
    """Guarantees deterministic, unique IDs within a syllabus file."""

    def __init__(self):
        self.used = set()

    def alloc(self, prefix: str, label: str, max_len: int = 140) -> str:
        base_slug = slugify(label, max_len=max(16, max_len - len(prefix) - 6))
        candidate = f"{prefix}-{base_slug}"
        if candidate not in self.used:
            self.used.add(candidate)
            return candidate
        idx = 2
        while True:
            cand = f"{candidate}-{idx}"
            if cand not in self.used:
                self.used.add(cand)
                return cand
            idx += 1


def make_src_doc(
    document_id: str,
    document_title: str,
    url: str,
    local_path: str,
    academic_year: str,
    authority: str,
    document_type: str = "official_syllabus",
    publication_year: str | None = None,
) -> dict:
    return {
        "document_id": document_id,
        "document_title": document_title,
        "url": url,
        "local_path": local_path,
        "publication_year": publication_year,
        "academic_year": academic_year,
        "retrieval_date": RETRIEVAL_DATE,
        "authority": authority,
        "document_type": document_type,
    }


def make_src_ref(
    doc: dict,
    page: int | None,
    section: str | None,
    extraction_type: str = "direct",
    page_range: str | None = None,
) -> dict:
    ref = {
        "document_id": doc["document_id"],
        "document_title": doc["document_title"],
        "url": doc["url"],
        "page": page,
        "section": section,
        "extraction_type": extraction_type,
    }
    if page_range is not None:
        ref["page_range"] = page_range
    return ref


def make_weightage(
    marks: float | None,
    total_exam_marks: float | None,
    status: str = "officially_verified",
    notes: str | None = None,
    periods: int | None = None,
    source_references: list | None = None,
) -> dict | None:
    imp = {}
    if marks is not None and total_exam_marks is not None:
        pct = round((marks / total_exam_marks) * 100.0, 2) if total_exam_marks > 0 else None
        ew = {
            "marks": marks,
            "total_exam_marks": total_exam_marks,
            "weightage_percent": pct,
            "status": status,
        }
        if notes:
            ew["notes"] = notes
        if source_references:
            ew["source_references"] = source_references
        imp["exam_weightage"] = ew
    if periods is not None:
        ce = {
            "periods": periods,
            "status": "officially_verified",
        }
        if source_references:
            ce["source_references"] = source_references
        imp["curriculum_emphasis"] = ce
    return imp if imp else None


def save_syllabus(out_path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
