#!/usr/bin/env python3
"""
Builds canonical Project Studify syllabus JSON files for CISCE:
- ICSE Classes 9 & 10 (english, mathematics, science, social-science)
- ISC Classes 11 & 12 (english, mathematics, physics, chemistry, computer-science)
from official CISCE 2027 and 2028 examination syllabus PDFs.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common_builder import IdRegistry, make_src_doc, make_src_ref, make_weightage, save_syllabus

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AUTHORITY = "Council for the Indian School Certificate Examinations (CISCE)"

CISCE_URLS = {
    (2027, "english"): "https://cisce.org/wp-content/uploads/2025/03/2.-English.pdf",
    (2027, "mathematics"): "https://cisce.org/wp-content/uploads/2025/03/9.-Mathematics.pdf",
    (2027, "physics"): "https://cisce.org/wp-content/uploads/2025/03/10.-Physics.pdf",
    (2027, "chemistry"): "https://cisce.org/wp-content/uploads/2025/03/11.-Chemistry.pdf",
    (2027, "biology"): "https://cisce.org/wp-content/uploads/2025/03/12.-Biology.pdf",
    (2027, "history-civics"): "https://cisce.org/wp-content/uploads/2025/03/ICSE-History-Civics.pdf",
    (2027, "geography"): "https://cisce.org/wp-content/uploads/2025/03/ICSE-Geography.pdf",
    (2027, "computer-applications"): "https://cisce.org/wp-content/uploads/2025/03/18.-Computer-Applications.pdf",
    (2028, "english"): "https://cisce.org/wp-content/uploads/2026/01/2.-English.pdf",
    (2028, "mathematics"): "https://cisce.org/wp-content/uploads/2026/01/9.-Mathematics.pdf",
    (2028, "physics"): "https://cisce.org/wp-content/uploads/2026/01/10.-Physics.pdf",
    (2028, "chemistry"): "https://cisce.org/wp-content/uploads/2026/01/11.-Chemistry.pdf",
    (2028, "biology"): "https://cisce.org/wp-content/uploads/2026/01/12.-Biology.pdf",
    (2028, "history-civics"): "https://cisce.org/wp-content/uploads/2026/01/5.-History-Civics.pdf",
    (2028, "geography"): "https://cisce.org/wp-content/uploads/2026/01/6.-Geography.pdf",
    (2028, "computer-applications"): "https://cisce.org/wp-content/uploads/2026/01/18.-Computer-Applications.pdf",
    ("isc", 2027, "english"): "https://cisce.org/wp-content/uploads/2025/04/2.-ISC-English.pdf",
    ("isc", 2027, "mathematics"): "https://cisce.org/wp-content/uploads/2025/04/17.-ISC-Mathematics.pdf",
    ("isc", 2027, "physics"): "https://cisce.org/wp-content/uploads/2026/02/ISC-2027-Physics.pdf",
    ("isc", 2027, "chemistry"): "https://cisce.org/wp-content/uploads/2025/04/19.-ISC-Chemistry-1.pdf",
    ("isc", 2027, "computer-science"): "https://cisce.org/wp-content/uploads/2025/04/25.-ISC-Computer-Science.doc.pdf",
    ("isc", 2028, "english"): "https://cisce.org/wp-content/uploads/2026/01/2.-English-1.pdf",
    ("isc", 2028, "mathematics"): "https://cisce.org/wp-content/uploads/2026/01/17.-Mathematics.pdf",
    ("isc", 2028, "physics"): "https://cisce.org/wp-content/uploads/2026/02/ISC-2028-Physics.pdf",
    ("isc", 2028, "chemistry"): "https://cisce.org/wp-content/uploads/2026/01/19.-Chemistry.pdf",
    ("isc", 2028, "computer-science"): "https://cisce.org/wp-content/uploads/2026/01/25.-Computer-Science.pdf",
}


def cisce_doc(exam_prefix: str, year: int, slug: str, title: str, pub_year: str) -> dict:
    url_key = ("isc", year, slug) if exam_prefix == "isc" else (year, slug)
    return make_src_doc(
        document_id=f"{exam_prefix}-{year}-{slug}",
        document_title=title,
        url=CISCE_URLS[url_key],
        local_path=f"syllabus/sources/CISCE/{exam_prefix}-{year}-{slug}.pdf",
        academic_year="2026-27",
        authority=AUTHORITY,
        document_type="official_syllabus",
        publication_year=pub_year,
    )


def ch(
    num: str | None,
    name: str,
    page: int,
    topics: list[dict],
    marks: float | None = None,
    weight_notes: str | None = None,
    ctype: str = "theory",
    discipline: str | None = None,
    doc: dict | None = None,
    section: str | None = None,
    status: str | None = None,
) -> dict:
    return {
        "number": num,
        "name": name,
        "page": page,
        "topics": topics,
        "marks": marks,
        "weightage_notes": weight_notes,
        "component_type": ctype,
        "discipline": discipline,
        "doc": doc,
        "section": section or name,
        "weightage_status": status or ("officially_verified" if marks is not None else "not_published_separately"),
    }


def top(name: str, concepts: list[dict], page: int | None = None, ctype: str | None = None) -> dict:
    t: dict = {"name": name, "concepts": concepts}
    if page is not None:
        t["page"] = page
    if ctype is not None:
        t["component_type"] = ctype
    return t


def con(name: str, objectives: list[str] | None = None, key: str | None = None, prereqs: list[str] | None = None, ctype: str | None = None, page: int | None = None) -> dict:
    c: dict = {"name": name, "objectives": objectives or []}
    if key:
        c["key"] = key
    if prereqs:
        c["prereq_keys"] = prereqs
    if ctype:
        c["component_type"] = ctype
    if page is not None:
        c["page"] = page
    return c


def build_cisce_file(
    cls: int,
    canonical_subject: str,
    filename: str,
    subject_code: str,
    examination: str,
    app_session: str,
    pub_year: str,
    total_marks: int,
    theory_marks: int,
    practical_marks: int,
    ia_marks: int,
    assessment_components: list[dict],
    passing_criteria: str,
    source_docs: list[dict],
    subjects_spec: list[dict],
    notes: str | None = None,
    meta_extensions: dict | None = None,
) -> dict:
    reg = IdRegistry()
    subj_slug = filename.replace(".json", "")
    syllabus_id = f"cisce-class{cls:02d}-{subj_slug}-2026-27"
    reg.used.add(syllabus_id)

    subjects_out = []
    for sp in subjects_spec:
        sid = reg.alloc(f"cisce-class{cls:02d}", sp["slug"])
        sdoc = sp.get("doc", source_docs[0])
        stotal = sp.get("total_marks", total_marks)
        stheory = sp.get("theory_marks", theory_marks)
        spract = sp.get("practical_marks", practical_marks)
        sia = sp.get("ia_marks", ia_marks)
        key_to_id: dict[str, str] = {}
        chapters_out = []

        for c in sp["chapters"]:
            ch_id = reg.alloc(sid, c["name"])
            cdoc = c.get("doc") or sdoc
            ch_ref = [make_src_ref(cdoc, c["page"], c["section"], "direct")]
            topics_out = []

            for tp in c["topics"]:
                top_id = reg.alloc(ch_id, tp["name"])
                tp_page = tp.get("page", c["page"])
                concepts_out = []
                for cn in tp["concepts"]:
                    con_id = reg.alloc(top_id, cn["name"])
                    if "key" in cn:
                        key_to_id[cn["key"]] = con_id
                    prereqs = [
                        key_to_id[k]
                        for k in cn.get("prereq_keys", [])
                        if k in key_to_id and key_to_id[k] != con_id
                    ]
                    concepts_out.append({
                        "id": con_id,
                        "name": cn["name"],
                        "component_type": cn.get("component_type", tp.get("component_type", c["component_type"])),
                        "prerequisites": prereqs,
                        "learning_objectives": cn.get("objectives", []),
                        "source_references": [make_src_ref(cdoc, cn.get("page", tp_page), c["section"], "derived_from_official_text")],
                    })

                topics_out.append({
                    "id": top_id,
                    "name": tp["name"],
                    "component_type": tp.get("component_type", c["component_type"]),
                    "source_references": [make_src_ref(cdoc, tp_page, c["section"], "direct")],
                    "concepts": concepts_out,
                })

            if c["marks"] is not None:
                imp = make_weightage(
                    c["marks"],
                    stheory if c["component_type"] == "theory" else stotal,
                    status=c["weightage_status"],
                    notes=c.get("weightage_notes"),
                    source_references=ch_ref,
                )
            elif c.get("weightage_notes"):
                imp = make_weightage(
                    None,
                    stheory if c["component_type"] == "theory" else stotal,
                    status=c["weightage_status"],
                    notes=c["weightage_notes"],
                    source_references=ch_ref,
                )
            else:
                imp = make_weightage(
                    None,
                    stheory,
                    status="not_published_separately",
                    notes="CISCE prescribes paper-level total marks without per-chapter mark split.",
                    source_references=ch_ref,
                )

            chapters_out.append({
                "id": ch_id,
                "name": c["name"],
                "chapter_number": c["number"],
                "component_type": c["component_type"],
                "discipline": c.get("discipline", sp.get("discipline")),
                "description": None,
                "importance": imp,
                "source_references": ch_ref,
                "topics": topics_out,
            })

        sobj = {
            "id": sid,
            "name": sp["name"],
            "canonical_subject": canonical_subject,
            "subject_code": sp.get("code", subject_code),
            "availability": sp.get("availability", "compulsory" if cls in (9, 10) or canonical_subject == "English" else "elective"),
            "total_marks": stotal,
            "theory_marks": stheory,
            "practical_marks": spract,
            "internal_assessment_marks": sia,
            "importance": None,
            "source_references": [make_src_ref(sdoc, sp.get("start_page", 4), sp["name"], "direct")],
            "chapters": chapters_out,
        }
        if sp.get("extensions"):
            sobj["extensions"] = sp["extensions"]
        subjects_out.append(sobj)

    m_ext = {"cisce_stage": "ICSE (Classes IX-X)" if cls in (9, 10) else "ISC (Classes XI-XII)"}
    if meta_extensions:
        m_ext.update(meta_extensions)

    data = {
        "schema_version": "1.0.0",
        "metadata": {
            "syllabus_id": syllabus_id,
            "board": "CISCE",
            "board_full_name": "Council for the Indian School Certificate Examinations",
            "board_family": "CISCE",
            "curriculum_authority": AUTHORITY,
            "class": cls,
            "academic_year": "2026-27",
            "applicable_examination_session": app_session,
            "publication_year": pub_year,
            "examination": examination,
            "language": "English",
            "subject_code": subject_code,
            "curriculum_status": "officially_published_syllabus",
            "total_marks": total_marks,
            "theory_marks": theory_marks,
            "practical_marks": practical_marks,
            "internal_assessment_marks": ia_marks,
            "assessment_structure": {
                "components": assessment_components,
                "passing_criteria": passing_criteria,
                "notes": None,
            },
            "retrieval_date": "2026-12-07",
            "source_documents": source_docs,
            "notes": notes,
            "extensions": m_ext,
        },
        "subjects": subjects_out,
    }
    save_syllabus(os.path.join(ROOT, "CISCE", f"class-{cls:02d}", filename), data)
    return data


def build_icse_english(cls: int):
    year = 2028 if cls == 9 else 2027
    pub = "2026" if cls == 9 else "2025"
    doc = cisce_doc("icse", year, "english", f"ICSE {year} English (01) Regulations and Syllabuses", pub)
    p2_page = 4 if cls == 9 else 5

    prose_c9 = [
        ("Bonku Babu's Friend - Satyajit Ray", "Explore theme, character, and cultural nuance"),
        ("Oliver Asks for More - Charles Dickens", "Analyze social commentary and realism"),
        ("The Model Millionaire - Oscar Wilde", "Interpret irony and generosity"),
        ("Home-coming - Rabindranath Tagore", "Analyze adolescence and pathos"),
        ("The Boy who Broke the Bank - Ruskin Bond", "Examine humour and rumour propagation"),
    ]
    poems_c9 = [
        ("The Night Mail - W.H. Auden", "Analyze rhythm and imagery"),
        ("Skimbleshanks: The Railway Cat - T.S. Eliot", "Analyze personification and narrative tone"),
        ("I Remember, I Remember - Thomas Hood", "Contrast childhood and adulthood"),
        ("A Doctor's Journal Entry for August 6, 1945 - Vikram Seth", "Analyze anti-war perspective"),
        ("A Work of Artifice - Marge Piercy", "Interpret extended metaphor and feminist critique"),
    ]
    prose_c10 = [
        ("With the Photographer - Stephen Leacock", "Analyze satire and humour"),
        ("The Elevator - William Sleator", "Analyze suspense and psychological fear"),
        ("The Girl Who Can - Ama Ata Aidoo", "Examine gender norms and empowerment"),
        ("The Pedestrian - Ray Bradbury", "Critique dystopian conformity and technology"),
        ("The Last Lesson - Alphonse Daudet", "Examine linguistic identity and patriotism"),
    ]
    poems_c10 = [
        ("Haunted Houses - H.W. Longfellow", "Analyze memory and spectral metaphor"),
        ("The Glove and the Lions - Leigh Hunt", "Examine pride, vanity, and ballad form"),
        ("When Great Trees Fall - Maya Angelou", "Interpret elegiac imagery and grief"),
        ("A Considerable Speck - Robert Frost", "Analyze observation and respect for mind"),
        ("The Power of Music - Sukumar Ray", "Appreciate nonsense verse and exaggeration"),
    ]

    p1_chapters = [
        ch("Q1", "Composition Writing (300-350 words)", 4, [top("Essay Genres", [
            con("Narrative, Descriptive, Argumentative, Short Story & Picture Composition", ["Organize coherent 300-350 word essays"], key="comp"),
        ], page=4)], marks=20),
        ch("Q2", "Letter Writing (Formal and Informal)", 4, [top("Personal & Official Correspondence", [
            con("Formal Letters & Informal Letters", ["Apply CISCE prescribed format, tone, and layout"], prereqs=["comp"]),
        ], page=4)], marks=10),
        ch("Q3", "Notice and Email Writing", 4, [top("Functional Digital/Print Notices", [
            con("School Notice Formatting & Formal Email Writing", ["Match audience and factual details concisely"]),
        ], page=4)], marks=10),
        ch("Q4", "Unseen Reading Comprehension & Summary Writing", 4, [top("Passage Analysis & 50-Word Grid Summary", [
            con("Vocabulary in Context, Direct Inference & 50-Word Precis Summary", ["Extract points cleanly within grid constraints"]),
        ], page=4)], marks=20),
        ch("Q5", "Functional Grammar, Structure and Usage", 4, [top("Applied Grammar Transformations", [
            con("Verb Tenses, Prepositions, Joining Sentences & Transformation of Sentences", ["Rewrite direct/indirect speech, voice, degrees, clauses"]),
        ], page=4)], marks=20),
        ch("IA", "Internal Assessment: Listening and Speaking Skills", 6, [top("Aural & Oral Communication", [
            con("Listening Comprehension Passage (300 words) & Oral Presentation with Q&A", ["3 assessments in IX / 2 in X; 10 marks each"], ctype="internal_assessment", page=6),
        ], page=6, ctype="internal_assessment")], marks=20, ctype="internal_assessment",
           weight_notes="10 marks Listening Skills + 10 marks Speaking Skills (Internal + External Examiner)."),
    ]

    acts_label = "Acts I & II" if cls == 9 else "Acts III, IV & V"
    stories = prose_c9 if cls == 9 else prose_c10
    poems = poems_c9 if cls == 9 else poems_c10
    p2_chapters = [
        ch("Section I", f"Drama: Julius Caesar - William Shakespeare ({acts_label})", p2_page, [top("Shakespearean Drama Study", [
            con(f"Julius Caesar ({acts_label}) - Plot, Character & Theme Analysis", ["Analyze dramatic irony, rhetoric, and motivation"], key="jc"),
        ], page=p2_page)], weight_notes="Paper 2 totals 80 external marks across Drama, Prose, and Poetry without fixed chapter split."),
        ch("Section II", "Prose (Short Stories): Treasure Chest", p2_page, [top("Prescribed Short Stories", [
            con(title, [obj]) for title, obj in stories
        ], page=p2_page)]),
        ch("Section III", "Poetry: Treasure Chest", p2_page, [top("Prescribed Poems", [
            con(title, [obj]) for title, obj in poems
        ], page=p2_page)]),
        ch("IA", "Internal Assessment: Written Assignments", 6, [top("Literary Assignments", [
            con("2-3 Written Literary Assignments (Character, Theme, Socio-Cultural Background, Paraphrase)", ["300-400 words each in IX; max 1500 words total in X"], ctype="internal_assessment", page=6),
        ], page=6, ctype="internal_assessment")], marks=20, ctype="internal_assessment",
           weight_notes="10 marks Subject Teacher + 10 marks External Examiner."),
    ]

    build_cisce_file(
        cls=cls,
        canonical_subject="English",
        filename="english.json",
        subject_code="01",
        examination="ICSE (Indian Certificate of Secondary Education)",
        app_session=f"ICSE {year}" + (" (Class IX Cohort, AY 2026-27)" if cls == 9 else ""),
        pub_year=pub,
        total_marks=200,
        theory_marks=160,
        practical_marks=0,
        ia_marks=40,
        assessment_components=[
            {"name": "Paper 1: English Language (External Theory)", "component_type": "theory", "marks": 80, "notes": "2 hours written paper."},
            {"name": "Paper 1: Internal Assessment (Listening & Speaking)", "component_type": "internal_assessment", "marks": 20, "notes": "10 Listening + 10 Speaking."},
            {"name": "Paper 2: Literature in English (External Theory)", "component_type": "theory", "marks": 80, "notes": "2 hours written paper."},
            {"name": "Paper 2: Internal Assessment (Written Assignments)", "component_type": "internal_assessment", "marks": 20, "notes": "10 Internal + 10 External Examiner."},
        ],
        passing_criteria="ICSE Group I Compulsory subject; pass mark is 33% overall; average of Paper 1 & Paper 2 reported on certificate.",
        source_docs=[doc],
        subjects_spec=[
            {
                "slug": "english-paper-1-language",
                "name": "English Paper 1: English Language",
                "code": "01-P1",
                "availability": "split_disciplines",
                "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20,
                "start_page": 4,
                "chapters": p1_chapters,
                "extensions": {"split_paper": "Paper 1: English Language", "cisce_group": "Group I (Compulsory)"},
            },
            {
                "slug": "english-paper-2-literature",
                "name": "English Paper 2: Literature in English",
                "code": "01-P2",
                "availability": "split_disciplines",
                "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20,
                "start_page": p2_page,
                "chapters": p2_chapters,
                "extensions": {"split_paper": "Paper 2: Literature in English", "cisce_group": "Group I (Compulsory)"},
            },
        ],
        notes=f"ICSE English (01) comprises two 100-mark papers (averaged for the certificate): Paper 1 Language and Paper 2 Literature (class-specific texts).",
        meta_extensions={"cisce_group": "Group I (Compulsory)", "split_paper": "English Paper 1 & Paper 2"},
    )


def build_icse_maths(cls: int):
    year = 2028 if cls == 9 else 2027
    pub = "2026" if cls == 9 else "2025"
    doc = cisce_doc("icse", year, "mathematics", f"ICSE {year} Mathematics (51) Regulations and Syllabuses", pub)
    if cls == 9:
        chapters = [
            ch("1", "Pure Arithmetic", 4, [top("Rational & Irrational Numbers", [
                con("Rational/Irrational Numbers, Surds & Rationalization of Denominators", ["Represent real numbers on number line and prove irrationality of sqrt(2), sqrt(3), sqrt(5)"], key="real"),
            ], page=4)]),
            ch("2", "Commercial Mathematics", 4, [top("Compound Interest", [
                con("Repeated Simple Interest & Compound Interest Formula A = P(1+r/100)^n", ["Compute half-yearly CI, CI-SI difference, growth & depreciation"], prereqs=["real"]),
            ], page=4)]),
            ch("3", "Algebra", 4, [
                top("Expansions & Factorisation", [
                    con("Algebraic Expansions ((a+-b)^2, (a+-b)^3, (a+-b+-c)^2) & Factorisation", ["Factorise a^2-b^2, a^3+-b^3, and quadratics ax^2+bx+c"], key="alg9"),
                ], page=4),
                top("Simultaneous Equations, Indices & Logarithms", [
                    con("Simultaneous Linear Equations (Elimination, Substitution, Cross Multiplication)", ["Formulate and solve linear systems"], prereqs=["alg9"]),
                    con("Laws of Indices (Positive, Fractional, Zero, Negative) & Logarithms", ["Interchange exponential/logarithmic form and apply log laws"], key="log9", prereqs=["alg9"]),
                ], page=5),
            ]),
            ch("4", "Geometry", 5, [
                top("Triangles, Mid-Point & Pythagoras Theorems", [
                    con("Triangle Congruency (SSS, SAS, AAS, RHS) & Triangle Inequalities", ["Apply congruence in proofs and problems"], key="tri9"),
                    con("Mid-Point Theorem, Equal Intercept Theorem & Area Proof of Pythagoras", ["Apply converse theorems and numeric applications"], prereqs=["tri9"]),
                ], page=5),
                top("Rectilinear Figures, Area Theorems & Circles", [
                    con("Parallelogram, Rhombus, Rectangle, Square Properties & Polygon Constructions", ["Construct quadrilaterals and regular hexagon"], prereqs=["tri9"]),
                    con("Area Theorems on Parallelograms & Triangles on Same Base/Parallels", ["Apply equal-area relations"], prereqs=["tri9"]),
                    con("Circle Chord & Arc Properties", ["Apply perpendicular bisector from centre, equal chords, unique circle through 3 points"], prereqs=["tri9"]),
                ], page=6),
            ]),
            ch("5", "Statistics", 7, [top("Frequency Distributions & Graphs", [
                con("Raw/Arrayed/Grouped Data, Class Intervals, Mean, Median & Frequency Polygon", ["Convert discontinuous to continuous intervals"]),
            ], page=7)]),
            ch("6", "Mensuration", 7, [top("2D Perimeter/Area & Cube/Cuboid Solids", [
                con("Triangles (Heron's Formula), Quadrilaterals & Circle Area/Circumference", ["Solve inner/outer circular ring problems"], prereqs=["tri9"]),
                con("Surface Area & Volume of Cube and Cuboid", ["Calculate internal/external dimensions and cost"], prereqs=["tri9"]),
            ], page=7)]),
            ch("7", "Trigonometry", 7, [top("Ratios & Complementary Angles", [
                con("Trigonometric Ratios (0, 30, 45, 60, 90 deg) & Complementary Angle Identities", ["Solve single right-triangle 2D problems"], prereqs=["tri9"]),
            ], page=7)]),
            ch("8", "Coordinate Geometry", 7, [top("Cartesian Plane, Graphs & Distance Formula", [
                con("Plotting Ordered Pairs, Graphical Linear Equations & Distance Formula", ["Solve simultaneous equations graphically"], prereqs=["alg9"]),
            ], page=7)]),
            ch("IA", "Internal Assessment (Assignments)", 8, [top("Minimum Two Mathematics Assignments", [
                con("Mathematical Investigations & Assignments (20 Marks)", ["Evaluated independently by Subject Teacher (10) & External Examiner (10)"], ctype="internal_assessment", page=8),
            ], page=8, ctype="internal_assessment")], marks=20, ctype="internal_assessment",
               weight_notes="10 marks Internal Examiner + 10 marks External Examiner."),
        ]
    else:
        chapters = [
            ch("1", "Commercial Mathematics", 8, [top("GST, Banking & Shares and Dividends", [
                con("Goods and Services Tax (CGST/SGST) & Discounts", ["Compute consumer price including inverse tax cases"], key="com10"),
                con("Recurring Deposit Accounts (Interest & Maturity Value)", ["Use I = P*n(n+1)*r/(2*12*100) and MV = P*n + I"], prereqs=["com10"]),
                con("Shares and Dividends (FV, MV, Income & Return %)", ["Solve share investment problems excluding brokerage"], prereqs=["com10"]),
            ], page=8)]),
            ch("2", "Algebra", 8, [
                top("Inequations, Quadratics, Ratio & Factorisation", [
                    con("Linear Inequations in One Variable (N, W, Z, R) & Number Line", ["Write set notation solutions"], key="alg10"),
                    con("Quadratic Equations: Discriminant, Factorisation, Formula & Word Problems", ["Classify real, equal, and complex roots via b^2-4ac"], prereqs=["alg10"]),
                    con("Ratio & Proportion (Componendo, Dividendo, Alternendo, Invertendo) & Factor/Remainder Theorem", ["Factorise degree-3 polynomials completely"], prereqs=["alg10"]),
                ], page=8),
                top("Matrices, Progressions & Coordinate Geometry", [
                    con("2x2 Matrices: Addition, Subtraction, Scalar & Matrix Multiplication", ["Verify compatibility and identity/null matrices"], prereqs=["alg10"]),
                    con("Arithmetic Progression (AP) & Geometric Progression (GP)", ["Find general terms and sum of n terms"], key="prog10", prereqs=["alg10"]),
                    con("Reflection in Axes/Lines/Origin, Section/Midpoint Formula & Equation of Straight Line", ["Use slope-intercept y=mx+c, two-point form, parallel/perpendicular conditions"], key="cg10", prereqs=["alg10"]),
                ], page=9),
            ]),
            ch("3", "Geometry", 9, [
                top("Similarity, Loci & Circles", [
                    con("Similar Triangles (SSS, SAS, AA), Basic Proportionality & Area Ratio Theorem", ["Apply scale similarity to maps and models"], key="geo10"),
                    con("Loci Theorems & Constructions", ["Construct equidistant and angle-bisector loci"], prereqs=["geo10"]),
                    con("Circles: Angle, Cyclic Quadrilateral, Tangent-Secant & Alternate Segment Theorems", ["Prove and apply circle theorems"], key="cir10", prereqs=["geo10"]),
                    con("Geometric Constructions: Tangents, Circumcircles & Incircles (Triangle & Regular Hexagon)", ["Construct tangents from external point"], ctype="activity", page=10, prereqs=["cir10"]),
                ], page=9),
            ]),
            ch("4", "Mensuration", 10, [top("Cylinder, Cone & Sphere", [
                con("Curved/Total Surface Area & Volume of Right Circular Cylinder, Cone & Sphere", ["Solve melting-recasting and combination problems (frustum excluded)"], prereqs=["geo10"]),
            ], page=10)]),
            ch("5", "Trigonometry", 10, [top("Identities & Heights and Distances", [
                con("Trigonometric Identities (sin^2+cos^2=1, 1+tan^2=sec^2, 1+cot^2=cosec^2)", ["Prove algebraic trigonometric identities"], key="trig10"),
                con("Heights and Distances (Up to Two Right-Angled Triangles)", ["Solve 2D elevation/depression problems using tables"], prereqs=["trig10"]),
            ], page=10)]),
            ch("6", "Statistics", 10, [top("Central Tendency, Histograms & Ogive", [
                con("Mean (Direct, Short-cut, Step-deviation), Median Class, Modal Class", ["Compute measures for grouped/ungrouped data"], key="st10"),
                con("Histograms (Mode Estimation) & Less-Than Ogive (Median, Quartiles, IQR)", ["Plot graphical distributions and derive interquartile range"], prereqs=["st10"]),
            ], page=10)]),
            ch("7", "Probability", 10, [top("Single-Event Probability", [
                con("Random Experiments, Sample Space, Events & Probability of Single Events", ["Compute classical single-event probabilities"], prereqs=["st10"]),
            ], page=10)]),
            ch("IA", "Internal Assessment (Assignments)", 11, [top("Two Mathematics Assignments", [
                con("Mathematics Projects/Assignments (20 Marks)", ["Assessed independently by Subject Teacher (10) & External Examiner (10)"], ctype="internal_assessment", page=12),
            ], page=11, ctype="internal_assessment")], marks=20, ctype="internal_assessment",
               weight_notes="10 marks Internal Examiner + 10 marks External Examiner."),
        ]

    build_cisce_file(
        cls=cls,
        canonical_subject="Mathematics",
        filename="mathematics.json",
        subject_code="51",
        examination="ICSE (Indian Certificate of Secondary Education)",
        app_session=f"ICSE {year}" + (" (Class IX Cohort, AY 2026-27)" if cls == 9 else ""),
        pub_year=pub,
        total_marks=100, theory_marks=80, practical_marks=0, ia_marks=20,
        assessment_components=[
            {"name": "External Theory Paper (3 hours)", "component_type": "theory", "marks": 80, "notes": "Compulsory Section A + choice Section B; logarithmic/trig tables permitted."},
            {"name": "Internal Assessment (Two Assignments)", "component_type": "internal_assessment", "marks": 20, "notes": "10 marks Subject Teacher + 10 marks External Examiner."},
        ],
        passing_criteria="ICSE Group II Mathematics; overall passing threshold 33%.",
        source_docs=[doc],
        subjects_spec=[{
            "slug": "mathematics", "name": "Mathematics", "start_page": 4 if cls == 9 else 8,
            "availability": "elective", "chapters": chapters,
        }],
        meta_extensions={"cisce_group": "Group II"},
    )


def build_icse_science(cls: int):
    year = 2028 if cls == 9 else 2027
    pub = "2026" if cls == 9 else "2025"
    p_doc = cisce_doc("icse", year, "physics", f"ICSE {year} Physics (Science Paper 1) Syllabus", pub)
    c_doc = cisce_doc("icse", year, "chemistry", f"ICSE {year} Chemistry (Science Paper 2) Syllabus", pub)
    b_doc = cisce_doc("icse", year, "biology", f"ICSE {year} Biology (Science Paper 3) Syllabus", pub)

    if cls == 9:
        phy_ch = [
            ch("1", "Measurements and Experimentation", 4, [top("SI Units, Vernier Callipers, Screw Gauge & Simple Pendulum", [
                con("International System of Units, Fundamental/Derived Units & Least Count", ["Use Vernier callipers and screw gauge (zero error included)"], key="p9m"),
                con("Simple Pendulum: Time Period T = 2*pi*sqrt(l/g) & T^2 vs l Graph", ["Identify effective length and seconds pendulum"], prereqs=["p9m"]),
            ], page=4)], discipline="Physics", doc=p_doc),
            ch("2", "Motion in One Dimension", 4, [top("Scalars/Vectors, Motion Graphs & Equations", [
                con("Distance, Displacement, Speed, Velocity, Acceleration & s-t / v-t Graphs", ["Derive v=u+at, S=ut+1/2at^2, v^2=u^2+2aS graphically"], key="p9k", prereqs=["p9m"]),
            ], page=4)], discipline="Physics", doc=p_doc),
            ch("3", "Laws of Motion", 5, [top("Newton's Laws & Universal Gravitation", [
                con("Contact/Non-Contact Forces & Newton's First, Second, Third Laws", ["Relate inertia, linear momentum p=mv, F=ma, action-reaction"], prereqs=["p9k"]),
                con("Gravitation: F=Gm1m2/r^2, Free Fall g & Mass vs Weight", ["Contrast kgf and newton; motion under gravity"], prereqs=["p9k"]),
            ], page=5)], discipline="Physics", doc=p_doc),
            ch("4", "Fluids", 5, [top("Fluid Pressure, Pascal's Law, Buoyancy & Archimedes", [
                con("Fluid Pressure P=hrhog, Atmospheric Pressure & Hydraulic Machines", ["Explain Barometer and Pascal's law"], key="p9fl", prereqs=["p9k"]),
                con("Upthrust, Archimedes' Principle, Relative Density & Floatation", ["Verify laws of floatation"], prereqs=["p9fl"]),
            ], page=5)], discipline="Physics", doc=p_doc),
            ch("5", "Heat and Energy", 6, [top("Heat, Anomalous Expansion & Energy Resources", [
                con("Heat vs Temperature, Thermal Expansion & Hope's Experiment", ["Explain aquatic survival via anomalous expansion of water (0-4 C)"]),
                con("Thermometer Scales, Energy Flow in Ecosystems, Renewable Sources & Global Warming", ["Compare renewable vs non-renewable sources"]),
            ], page=6)], discipline="Physics", doc=p_doc),
            ch("6", "Light", 6, [top("Plane & Spherical Mirrors", [
                con("Laws of Reflection, Plane Mirror Images, Kaleidoscope & Periscope", ["Trace ray diagrams for inclined mirrors"], key="p9l"),
                con("Concave & Convex Mirrors: Focal Length (f=R/2), Ray Diagrams & Magnification", ["Draw principal ray constructions without mirror formula calculations"], prereqs=["p9l"]),
            ], page=6)], discipline="Physics", doc=p_doc),
            ch("7", "Sound", 6, [top("Sound Waves, Speed & Ultrasonics", [
                con("Longitudinal Nature, Frequency-Wavelength-Velocity (v=f*lambda) & Infrasonic/Ultrasonic", ["Contrast sound speed in solids/liquids/gases and light vs sound"], page=7),
            ], page=6)], discipline="Physics", doc=p_doc),
            ch("8", "Electricity and Magnetism", 7, [top("Simple Circuits, Conductors & Electromagnetism", [
                con("Electric Current I=Q/t, Potential Difference, Resistance & Circuit Symbols", ["Distinguish primary vs secondary cells and closed/open circuits"], key="p9e"),
                con("Magnetic Field Lines, Earth's Magnetic Field, Electromagnet vs Bar Magnet & Electric Bell", ["Trace magnetic field around straight conductor/solenoid"], prereqs=["p9e"]),
            ], page=7)], discipline="Physics", doc=p_doc),
            ch("IA", "Internal Assessment of Practical Work (Physics)", 8, [top("Ten Suggested Experiments", [
                con("Measurement (Vernier, Screw Gauge, Volume), Pendulum, Heat Transfer, Optics (Mirrors) & DC Circuits", ["Maintain practical record; 10 Internal + 10 External marks"], ctype="practical", page=8),
            ], page=8, ctype="practical")], marks=20, ctype="practical", discipline="Physics", doc=p_doc,
               weight_notes="10 marks Subject Teacher + 10 marks External Examiner."),
        ]

        chem_ch = [
            ch("1", "The Language of Chemistry", 4, [top("Symbols, Formulae, Valency & Balancing Equations", [
                con("Symbols of Elements, Radicals, Chemical Formulae & Balancing Simple Equations", ["Calculate relative atomic/molecular masses and percentage composition"], key="c9l"),
            ], page=4)], discipline="Chemistry", doc=c_doc),
            ch("2", "Chemical Changes and Reactions", 5, [top("Reaction Types & Energy Changes", [
                con("Direct Combination, Decomposition, Displacement, Double Decomposition & Exothermic/Endothermic", ["Classify thermal/photochemical/electrochemical reactions"], prereqs=["c9l"]),
            ], page=5)], discipline="Chemistry", doc=c_doc),
            ch("3", "Water", 5, [top("Solutions, Solubility, Crystals & Water Hardness", [
                con("Universal Solvent, Solubility Curves, Efflorescent/Deliquescent/Hygroscopic & Drying Agents", ["Differentiate hydrated and anhydrous crystals"], key="c9w", prereqs=["c9l"]),
                con("Soft vs Hard Water (Temporary & Permanent) and Removal Methods", ["Explain boiling and Na2CO3 softening"], prereqs=["c9w"]),
            ], page=5)], discipline="Chemistry", doc=c_doc),
            ch("4", "Atomic Structure and Chemical Bonding", 6, [top("Atomic Models, Bohr Distribution & Bonding", [
                con("Subatomic Particles, Atomic/Mass Number, Isotopes (H, C, Cl) & Octet Rule", ["Draw electronic shells (2n^2) for Z=1 to 20"], key="c9a", prereqs=["c9l"]),
                con("Electrovalent (NaCl, MgCl2, CaO) & Covalent (H2, Cl2, O2, N2, CH4, CCl4) Electron-Dot Structures", ["Contrast ionic and covalent bonds"], prereqs=["c9a"]),
            ], page=6)], discipline="Chemistry", doc=c_doc),
            ch("5", "The Periodic Table", 6, [top("Historical Attempts & Modern Periodic Table", [
                con("Dobereiner's Triads, Newlands' Octaves, Mendeleev & Modern Periodic Law", ["Locate Alkali Metals, Alkaline Earths, Halogens & Noble Gases up to Period 3"], prereqs=["c9a"]),
            ], page=6)], discipline="Chemistry", doc=c_doc),
            ch("6", "Study of the First Element - Hydrogen", 7, [top("Hydrogen Preparation, Properties & Redox", [
                con("Hydrogen Position, Lab/Bosch Preparation, Activity Series & Oxidation-Reduction", ["Study metal reactions with cold water/steam and acids"], prereqs=["c9l", "c9a"]),
            ], page=7)], discipline="Chemistry", doc=c_doc),
            ch("7", "Study of Gas Laws", 7, [top("Gas Behaviour, Boyle's, Charles' & Ideal Gas Equation", [
                con("Boyle's Law, Charles' Law, Absolute Zero (Kelvin Scale) & P1V1/T1 = P2V2/T2", ["Solve gas law numericals at STP"]),
            ], page=7)], discipline="Chemistry", doc=c_doc),
            ch("8", "Atmospheric and Environmental Chemistry", 8, [top("Acid Rain, Global Warming & Ozone Depletion", [
                con("Pollutants, Acid Rain Chemistry, Greenhouse Effect & CFC Ozone Depletion", ["Write equations for SO2/NOx acid formation and O3 breakdown"], prereqs=["c9l"]),
            ], page=8)], discipline="Chemistry", doc=c_doc),
            ch("IA", "Internal Assessment of Practical Work (Chemistry)", 9, [top("Laboratory Observations & Qualitative Tests", [
                con("Action of Heat on Salts, Flame Tests, Water Hardness & Double Displacement Reactions", ["Identify gases (H2, O2, CO2, H2O, SO2, NH3, NO2) and cations"], ctype="practical", page=9),
            ], page=9, ctype="practical")], marks=20, ctype="practical", discipline="Chemistry", doc=c_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

        bio_ch = [
            ch("1", "Basic Biology", 4, [top("Cell Theory, Organelles & Plant/Animal Tissues", [
                con("Prokaryotic vs Eukaryotic Cell, Plant vs Animal Cell Organelles", ["Describe structure and function of organelles"], key="b9c"),
                con("Plant Tissues (Meristematic, Permanent) & Animal Tissues (Epithelial, Connective, Muscular, Nervous)", ["Identify location and physiological role"], prereqs=["b9c"]),
            ], page=4)], discipline="Biology", doc=b_doc),
            ch("2", "Flowering Plants", 5, [top("Flower Structure, Pollination & Fertilisation", [
                con("Bisexual Flower Whorls, Self/Cross Pollination & Double Fertilization", ["Explain triple fusion, fruit, and seed formation"], prereqs=["b9c"]),
            ], page=5)], discipline="Biology", doc=b_doc),
            ch("3", "Plant Physiology", 5, [top("Seed Germination & Plant Respiration", [
                con("Bean (Dicot) vs Maize (Monocot) Seeds & Hypogeal/Epigeal Germination", ["Explain conditions via experiments"]),
                con("Aerobic & Anaerobic Respiration in Plants (Glycolysis, Krebs Outline)", ["Write respiration equations and gaseous exchange experiments"]),
            ], page=5)], discipline="Biology", doc=b_doc),
            ch("4", "Diversity in Animal Kingdom", 5, [top("Classification of Non-Chordates & Chordates", [
                con("Non-Chordates (Porifera to Echinodermata) & Chordates (Pisces to Mammalia)", ["Identify salient diagnostic features"]),
            ], page=5)], discipline="Biology", doc=b_doc),
            ch("5", "Economic Importance of Bacteria and Fungi", 5, [top("Beneficial & Harmful Microbes", [
                con("Bacteria in Medicine/Nitrogen Cycle/Industry & Fungi in Breweries/Bakeries/Mushrooms", ["Contrast useful roles with food spoilage and diseases"]),
            ], page=5)], discipline="Biology", doc=b_doc),
            ch("6", "Human Anatomy and Physiology", 6, [
                top("Nutrition, Teeth & Digestive System", [
                    con("Balanced Diet, Deficiency Diseases, Dentition & Human Alimentary Canal", ["Trace digestive enzymes and absorption"], key="b9h", prereqs=["b9c"]),
                ], page=6),
                top("Skeleton, Skin & Respiratory System", [
                    con("Axial/Appendicular Skeleton & Synovial Joints", ["Identify bone and joint types"]),
                    con("Structure/Functions of Skin (Thermoregulation) & Respiratory Mechanism", ["Explain pulmonary volumes, tissue respiration, hypoxia"]),
                ], page=6),
            ]),
            ch("7", "Health and Hygiene", 7, [top("Hygiene, Pathogens, First Aid & Waste Management", [
                con("Personal/Public Hygiene, Vector Diseases, Immune First Aid & Safe Waste Disposal", ["Study dumping, incineration, composting, scrubbers"]),
            ], page=7)], discipline="Biology", doc=b_doc),
            ch("IA", "Internal Assessment of Practical Work (Biology)", 7, [top("Plant & Animal Laboratory Specimens", [
                con("Onion Peel, Cheek Cells, Hibiscus Dissection, Bean/Maize Germination & Food Tests (Starch, Sugar, Protein, Fat)", ["Identify specimens and organ models"], ctype="practical", page=8),
            ], page=8, ctype="practical")], marks=20, ctype="practical", discipline="Biology", doc=b_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]
    else:
        phy_ch = [
            ch("1", "Force, Work, Power and Energy", 9, [
                top("Moments, Equilibrium & Uniform Circular Motion", [
                    con("Moment of Force, Principle of Moments, Equilibrium & Centre of Gravity", ["Solve numericals on metre-rule balance"], key="p10f"),
                    con("Uniform Circular Motion (Centripetal vs Centrifugal Force)", ["Contrast constant speed vs accelerated circular motion"], prereqs=["p10f"]),
                ], page=9),
                top("Work, Energy, Power, Machines & Conservation of Energy", [
                    con("Work W=F*S*cos(theta), Power, Mechanical Energy (KE=1/2mv^2, PE=mgh) & Conservation Law", ["Derive KE/PE and verify U+K=const for free fall"], prereqs=["p10f"]),
                    con("Simple Machines: Levers (Class I/II/III) & Pulley Systems (MA, VR, Efficiency)", ["Derive eta = MA/VR and human-body lever examples"], prereqs=["p10f"]),
                ], page=9),
            ], discipline="Physics", doc=p_doc),
            ch("2", "Light", 10, [
                top("Refraction, Prism & Total Internal Reflection", [
                    con("Snell's Law, Refractive Index mu=c/V, Lateral Displacement & Prism Deviation", ["Explain real/apparent depth"], key="p10l"),
                    con("Critical Angle & Total Internal Reflection in 60/30-60-90/45-45-90 Prisms", ["Draw prism TIR ray diagrams (90 deg, 180 deg)"], prereqs=["p10l"]),
                ], page=10),
                top("Lenses, Spectrum & Scattering", [
                    con("Convex & Concave Lenses: Ray Diagrams, Lens Formula & Power (Dioptre)", ["Solve numericals using sign convention; magnifying glass diagram"], prereqs=["p10l"]),
                    con("Dispersion, Electromagnetic Spectrum Classification & Rayleigh Scattering (Blue Sky)", ["List UV/IR properties and EM wavelength order"], prereqs=["p10l"]),
                ], page=10),
            ], discipline="Physics", doc=p_doc),
            ch("3", "Sound", 10, [top("Echoes, Vibrations & Sound Characteristics", [
                con("Reflection of Sound, Echoes & SONAR Numericals", ["Compute echo distance and bat/dolphin/medical applications"]),
                con("Natural, Damped, Forced Vibrations & Resonance", ["Distinguish resonance as a special forced vibration"]),
                con("Loudness (dB), Pitch (Frequency) & Quality (Waveform)", ["Contrast subjective vs objective acoustic attributes"]),
            ], page=11)], discipline="Physics", doc=p_doc),
            ch("4", "Electricity and Magnetism", 11, [
                top("Ohm's Law, Circuits, Power & Household Wiring", [
                    con("Ohm's Law V=IR, Specific Resistance, EMF, Internal Resistance & Series/Parallel Resistors", ["Derive series/parallel resistance and solve resistor networks"], key="p10e"),
                    con("Electrical Energy W=VIt, Power P=VI & Commercial kWh Billing", ["Compute household electrical consumption"], prereqs=["p10e"]),
                    con("Household Ring Circuit, Earthing, Fuses/MCB & Three-Pin Plug Colour Coding", ["Trace staircase wiring and safety practices"], prereqs=["p10e"]),
                ], page=11),
                top("Electromagnetism & Electromagnetic Induction", [
                    con("Oersted Experiment, Solenoid, Electromagnet, Fleming's Left-Hand Rule & DC Motor", ["Identify split-ring commutator and energy transfer"], prereqs=["p10e"]),
                    con("Electromagnetic Induction, Fleming's Right-Hand Rule, AC Generator & Transformers", ["Contrast step-up and step-down transformers and AC vs DC"], prereqs=["p10e"]),
                ], page=11),
            ], discipline="Physics", doc=p_doc),
            ch("5", "Heat", 11, [top("Calorimetry & Latent Heat", [
                con("Specific Heat Capacity (C=Q/m*dT), Method of Mixtures & High Specific Heat of Water", ["Solve calorimetry mixture numericals"], key="p10h"),
                con("Change of Phase, Heating Curve for Water & Specific Latent Heat of Fusion", ["Compute fusion latent heat problems"], prereqs=["p10h"]),
            ], page=11)], discipline="Physics", doc=p_doc),
            ch("6", "Modern Physics", 12, [top("Radioactivity & Nuclear Energy", [
                con("Atomic/Mass Number, Alpha/Beta/Gamma Decay Equations & Radioisotopes", ["Apply Z and A conservation in decay equations"]),
                con("Background Radiation, Safety Precautions, Nuclear Fission & Fusion", ["Compare fission and fusion equations"], page=12),
            ], page=12)], discipline="Physics", doc=p_doc),
            ch("IA", "Internal Assessment of Practical Work (Physics)", 13, [top("12 Suggested Practical Experiments (~10 Performed)", [
                con("Meter-Rule Lever, Pulley MA/VR, Glass Slab Refraction, Prism, Convex Lens Focal Length, Calorimetry, Ohm's Law & Ring Main Model", ["10 marks Subject Teacher + 10 marks External Examiner"], ctype="practical", page=13),
            ], page=13, ctype="practical")], marks=20, ctype="practical", discipline="Physics", doc=p_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

        chem_ch = [
            ch("1", "Periodic Properties and Variations of Properties", 8, [top("Periodicity up to Period 4 (Calcium)", [
                con("Trends Across Periods & Groups (Atomic Size, Metallic/Non-Metallic, IE, EA, EN)", ["Explain via nuclear charge and shells (Special ref: Alkali Metals & Halogens)"], key="c10p"),
            ], page=8)], discipline="Chemistry", doc=c_doc),
            ch("2", "Chemical Bonding", 8, [top("Electrovalent, Covalent & Coordinate Bonds", [
                con("Electrovalent (NaCl, MgCl2, CaO) & Covalent (H2, Cl2, O2, N2, CH4, CCl4, HCl, NH3, H2O)", ["Draw electron-dot diagrams and compare properties"], key="c10b", prereqs=["c10p"]),
                con("Coordinate Bonding: Hydronium (H3O+) & Ammonium (NH4+) Ions", ["Explain lone-pair donation via electron-dot structures"], prereqs=["c10b"]),
            ], page=8)], discipline="Chemistry", doc=c_doc),
            ch("3", "Study of Acids, Bases and Salts", 8, [top("Ionisation, pH Scale, Salt Types & Preparation", [
                con("Mineral Acids, Alkalis, Litmus/Methyl Orange/Phenolphthalein & pH Scale", ["Write acid/base dissociation equations"], key="c10a", prereqs=["c10b"]),
                con("Normal/Acid/Basic/Complex Salts, Action of Dilute Acids & Six Salt Preparation Methods", ["Write balanced equations for precipitation, titration, displacement"], prereqs=["c10a"]),
            ], page=9)], discipline="Chemistry", doc=c_doc),
            ch("4", "Analytical Chemistry", 9, [top("Action of NaOH/NH4OH & Amphoteric Metals", [
                con("Precipitation & Solubility of Fe2+, Fe3+, Cu2+, Zn2+, Pb2+, NH4+ Hydroxides", ["Distinguish ions using NaOH and NH4OH excess"], prereqs=["c10a"]),
                con("Amphoteric Nature of Al, Zn, Pb, Their Oxides & Hydroxides with Caustic Alkalis", ["Write equations with NaOH and KOH"], prereqs=["c10a"]),
            ], page=9)], discipline="Chemistry", doc=c_doc),
            ch("5", "Mole Concept and Stoichiometry", 9, [top("Gas Laws, Vapour Density, Empirical Formula & Stoichiometry", [
                con("Gay-Lussac's Law, Avogadro's Law, Atomicity & Molar Volume (22.4 L at STP)", ["Relate molecular mass = 2 * vapour density"], key="c10m"),
                con("Empirical/Molecular Formula & Weight-Volume Chemical Equation Calculations", ["Solve mole, mass, volume, Avogadro number numericals"], prereqs=["c10m"]),
            ], page=10)], discipline="Chemistry", doc=c_doc),
            ch("6", "Electrolysis", 10, [top("Electrolytes, Selective Discharge & Applications", [
                con("Strong/Weak/Non-Electrolytes, Electrode Reactions & Selective Discharge Activity Series", ["Analyze molten PbBr2, acidified water, aqueous CuSO4 (Cu vs Pt electrodes)"], prereqs=["c10b", "c10a"]),
                con("Electroplating (Ni, Ag) & Electro-refining of Copper", ["Specify electrolytes, electrodes, and half-reactions"], prereqs=["c10a"]),
            ], page=10)], discipline="Chemistry", doc=c_doc),
            ch("7", "Metallurgy", 10, [top("Ores, Concentration, Reduction, Aluminium & Alloys", [
                con("Ores of Fe, Al, Zn; Ore Dressing (Froth Flotation, Magnetic), Roasting & Calcination", ["Reduce metal oxides by C/CO/H2 or electrolysis"], key="c10met"),
                con("Extraction of Aluminium: Baeyer's Process & Hall-Heroult Electrolytic Process", ["Identify cryolite role and electrode equations"], prereqs=["c10met"]),
                con("Alloys & Amalgams (Stainless Steel, Duralumin, Magnalium, Brass, Bronze, Solder)", ["State composition and uses"], prereqs=["c10met"]),
            ], page=11)], discipline="Chemistry", doc=c_doc),
            ch("8", "Study of Compounds", 11, [
                top("Hydrogen Chloride & Ammonia", [
                    con("Hydrogen Chloride: Lab Prep, Fountain Experiment, Back-Suction Funnel & Aqua Regia", ["Test HCl gas and hydrochloric acid"], prereqs=["c10a"]),
                    con("Ammonia: Lab Prep, Haber's Process, Fountain Expt, Catalytic Oxidation & CuO/PbO Reduction", ["React NH3 with Cl2 excess/ammonia excess and salt solutions"], prereqs=["c10a"]),
                ], page=11),
                top("Nitric Acid & Sulphuric Acid", [
                    con("Nitric Acid: Lab Prep, Ostwald Process & Oxidising Action (Cu, C, S)", ["Compare dilute/conc HNO3 reactivity"], prereqs=["c10a"]),
                    con("Sulphuric Acid: Contact Process, Dibasic Acid, Dehydrating Agent & Oxidising Agent", ["Explain sugar charring, CuSO4.5H2O dehydration, and non-volatile displacement"], prereqs=["c10a"]),
                ], page=12),
            ], discipline="Chemistry", doc=c_doc),
            ch("9", "Organic Chemistry", 12, [
                top("Catenation, Isomerism, Homologous Series & IUPAC", [
                    con("Tetravalency, Isomerism (Chain, Position), Homologous Series & Simple Functional Group IUPAC Naming", ["Name halo, ene, yne, ol, al, oic, one, ether, ester up to C5"], key="c10o"),
                ], page=12),
                top("Hydrocarbons, Ethanol & Acetic Acid", [
                    con("Alkanes (Methane, Ethane), Alkenes (Ethene) & Alkynes (Ethyne): Prep, Addition/Substitution & Uses", ["Compare saturated vs unsaturated reactions"], prereqs=["c10o"]),
                    con("Ethanol & Acetic Acid: Preparation, Physical/Chemical Properties, Esterification & Uses", ["Include denatured/spurious alcohol and glacial acetic acid"], prereqs=["c10o"]),
                ], page=13),
            ], discipline="Chemistry", doc=c_doc),
            ch("IA", "Internal Assessment of Practical Work (Chemistry)", 13, [top("Qualitative Analysis & Minimum Practical Work", [
                con("Identification of Gases (10 Gases), Ions (Cu2+, Fe2+/3+, Pb2+, Zn2+, NH4+; CO3/Cl/NO3/S/SO3/SO4) & Acid/Alkali Tests", ["Action of heat, NaOH/NH4OH tests, conc. HCl + CuO/MnO2; 20 marks"], ctype="practical", page=14),
            ], page=13, ctype="practical")], marks=20, ctype="practical", discipline="Chemistry", doc=c_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

        bio_ch = [
            ch("1", "Basic Biology", 8, [top("Cell Cycle, Chromosomes & Genetics", [
                con("Cell Cycle (G1, S, G2, Mitosis), Meiosis & Crossing Over", ["Contrast mitotic and meiotic significance"], key="b10c"),
                con("Chromosome Structure (Chromatin, Chromatid, DNA, Centromere)", ["Identify basic macromolecular organization"], prereqs=["b10c"]),
                con("Mendel's Three Laws, Monohybrid/Dihybrid Crosses & X-Linked Diseases", ["Explain haemophilia, colour blindness, and human sex determination"], prereqs=["b10c"]),
            ], page=8)], discipline="Biology", doc=b_doc),
            ch("2", "Plant Physiology", 8, [top("Roots, Transpiration, Photosynthesis & Plant Hormones", [
                con("Imbibition, Diffusion, Osmosis, Root Pressure, Plasmolysis & Ascent of Sap", ["Explain cohesive-adhesive-transpirational pull"], key="b10p", prereqs=["b10c"]),
                con("Transpiration, Ganong's Potometer, K+ Ion Exchange & Guttation", ["Analyze cobalt chloride paper & weight-loss experiments"], prereqs=["b10p"]),
                con("Photosynthesis (Photochemical & Biosynthetic Phases), Chloroplast Structure & Carbon Cycle", ["Test light, CO2, chlorophyll; write balanced equation"], prereqs=["b10p"]),
                con("Plant Growth Regulators (Auxins, Gibberellins, Cytokinins, ABA, Ethylene) & Tropic Movements", ["Classify photo/geo/hydro/thigmo/chemotropism"], prereqs=["b10p"]),
            ], page=8)], discipline="Biology", doc=b_doc),
            ch("3", "Human Anatomy and Physiology", 9, [
                top("Circulatory & Excretory Systems", [
                    con("Heart, Double Circulation, Hepatic Portal System, Blood Clotting, ABO/Rh & Lymph", ["Identify blood vessels of heart, liver, kidney"], key="b10h", prereqs=["b10c"]),
                    con("Urinary System, Nephron Structure, Ultrafiltration & Urine Formation", ["Trace Malpighian capsule and selective reabsorption"], prereqs=["b10h"]),
                ], page=9),
                top("Nervous, Sense Organs, Endocrine & Reproductive Systems", [
                    con("Neuron, Brain Parts, Spinal Cord, Reflex Arc & ANS/PNS", ["Explain eye defects (myopia, hyperopia, astigmatism, cataract) and ear hearing/balance"], prereqs=["b10h"]),
                    con("Endocrine Glands (Adrenal, Pancreas, Thyroid, Pituitary) & TSH Feedback", ["Analyze hypo/hyper secretion disorders"], prereqs=["b10h"]),
                    con("Human Reproductive Organs, Gametes, Menstrual Cycle, Placenta & Twins", ["Explain fertilization, implantation, gestation, parturition"], prereqs=["b10h"]),
                ], page=10),
            ], discipline="Biology", doc=b_doc),
            ch("4", "Population", 11, [top("Demography & Population Control", [
                con("Population Explosion Reasons, Demographic Terms & Surgical Control (Vasectomy/Tubectomy)", ["Evaluate socio-economic consequences of rapid growth"]),
            ], page=11)], discipline="Biology", doc=b_doc),
            ch("5", "Human Evolution", 11, [top("Human Ancestors & Evolutionary Theories", [
                con("Hominin Stages (Australopithecus to Modern Man), Lamarckism & Darwin's Natural Selection", ["Use peppered moth and giraffe neck examples"]),
            ], page=11)], discipline="Biology", doc=b_doc),
            ch("6", "Pollution", 11, [top("Pollutants, Wastes & Control Measures", [
                con("Air, Water, Thermal, Soil, Biomedical, Radiation & Noise Pollution; Biodegradable vs Non-Biodegradable", ["Explain Greenhouse Effect, Acid Rain, Ozone Depletion, Swachh Bharat"], prereqs=["b10p"]),
            ], page=11)], discipline="Biology", doc=b_doc),
            ch("IA", "Internal Assessment of Practical Work (Biology)", 12, [top("Plant Life & Animal Life Observations", [
                con("Mitosis Slides, Diffusion/Osmosis (Thistle Funnel/Potato), Potometer, Photosynthesis (Hydrilla) & Organ Models", ["10 marks Subject Teacher + 10 marks External Examiner"], ctype="practical", page=12),
            ], page=12, ctype="practical")], marks=20, ctype="practical", discipline="Biology", doc=b_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

    build_cisce_file(
        cls=cls,
        canonical_subject="Science",
        filename="science.json",
        subject_code="52",
        examination="ICSE (Indian Certificate of Secondary Education)",
        app_session=f"ICSE {year}" + (" (Class IX Cohort, AY 2026-27)" if cls == 9 else ""),
        pub_year=pub,
        total_marks=300, theory_marks=240, practical_marks=0, ia_marks=60,
        assessment_components=[
            {"name": "Science Paper 1: Physics (80 External + 20 IA)", "component_type": "mixed", "marks": 100, "notes": "2h written paper + 20 practical IA."},
            {"name": "Science Paper 2: Chemistry (80 External + 20 IA)", "component_type": "mixed", "marks": 100, "notes": "2h written paper + 20 practical IA."},
            {"name": "Science Paper 3: Biology (80 External + 20 IA)", "component_type": "mixed", "marks": 100, "notes": "2h written paper + 20 practical IA."},
        ],
        passing_criteria="ICSE Group II Science; average of Papers 1, 2, 3 (out of 100) reported as Science grade.",
        source_docs=[p_doc, c_doc, b_doc],
        subjects_spec=[
            {"slug": "physics", "name": "Science Paper 1: Physics", "code": "52-P1", "availability": "split_disciplines", "doc": p_doc, "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4 if cls == 9 else 9, "chapters": phy_ch, "extensions": {"split_paper": "Science Paper 1: Physics", "cisce_group": "Group II"}},
            {"slug": "chemistry", "name": "Science Paper 2: Chemistry", "code": "52-P2", "availability": "split_disciplines", "doc": c_doc, "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4 if cls == 9 else 8, "chapters": chem_ch, "extensions": {"split_paper": "Science Paper 2: Chemistry", "cisce_group": "Group II"}},
            {"slug": "biology", "name": "Science Paper 3: Biology", "code": "52-P3", "availability": "split_disciplines", "doc": b_doc, "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4 if cls == 9 else 8, "chapters": bio_ch, "extensions": {"split_paper": "Science Paper 3: Biology", "cisce_group": "Group II"}},
        ],
        notes="ICSE Science (52) comprises three separate 100-mark papers (Physics, Chemistry, Biology), averaged out of 100 for ICSE certification.",
        meta_extensions={"cisce_group": "Group II", "split_paper": "Physics, Chemistry, Biology (averaged for HCG/Science Group II rules)"},
    )


def build_icse_sst(cls: int):
    year = 2028 if cls == 9 else 2027
    pub = "2026" if cls == 9 else "2025"
    hc_doc = cisce_doc("icse", year, "history-civics", f"ICSE {year} History & Civics (H.C.G. Paper 1) Syllabus", pub)
    geo_doc = cisce_doc("icse", year, "geography", f"ICSE {year} Geography (H.C.G. Paper 2) Syllabus", pub)

    if cls == 9:
        hc_ch = [
            ch("Civics 1", "Our Constitution", 4, [top("Constitutional Features & DPSP", [
                con("Adoption/Enforcement, Single Citizenship, Adult Franchise, Fundamental Rights & Duties, DPSP & Welfare State", ["Compare Fundamental Rights vs Directive Principles"], key="c9c"),
            ], page=4)], discipline="Political Science", doc=hc_doc),
            ch("Civics 2", "Elections", 4, [top("Election Commission & Election Types", [
                con("Election Commission Composition/Functions, Direct/Indirect, General, Mid-Term & By-Elections", ["Explain democratic electoral processes"], prereqs=["c9c"]),
            ], page=4)], discipline="Political Science", doc=hc_doc),
            ch("Civics 3", "The State Legislatures", 4, [top("Legislative Assembly & Legislative Council", [
                con("Unicameral/Bicameral Legislatures: Term, Composition, Qualifications, Powers & Functions", ["Contrast Vidhan Sabha and Vidhan Parishad"], prereqs=["c9c"]),
            ], page=4)], discipline="Political Science", doc=hc_doc),
            ch("History 1", "The Harappan Civilisation", 5, [top("Urban Planning, Sources, Trade & Decline", [
                con("Great Bath, Citadel, Dockyard, Seals, Granaries & Urban Planning", ["Examine archaeological sources and decline factors"], key="h9h"),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 2", "The Vedic Period", 5, [top("Early & Later Vedic Society and Economy", [
                con("Four Vedas, Epics, Sabha/Samiti, Varna, Four Ashramas & Gurukul Education", ["Compare status of women and economy between Early & Later Vedic age"], prereqs=["h9h"]),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 3", "Jainism and Buddhism", 5, [top("Doctrines, Sources & Rise in 6th Century BCE", [
                con("Angas, Tripitikas, Jatakas; Tri-ratnas vs Four Noble Truths & Eight-Fold Path", ["Compare Jainism and Buddhism"], prereqs=["h9h"]),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 4", "The Mauryan Empire", 5, [top("Administration & Ashoka's Dhamma", [
                con("Arthashastra, Indika, Sanchi Stupa, Mauryan Administration & Ashoka's Dhamma", ["Analyze Kalinga war impact"], prereqs=["h9h"]),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 5", "The Sangam Age", 5, [top("Tamil Literary Sources, Society & Economy", [
                con("Tirukkural, Megaliths, Position of Women, Agriculture & Trade", ["Examine Sangam Age society"], prereqs=["h9h"]),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 6", "The Age of the Guptas", 5, [top("Administration, Science & Culture", [
                con("Fa-hien, Allahabad Pillar Inscription, Nalanda, Aryabhatta, Sushruta & Kalidasa", ["Evaluate Golden Age contributions"], prereqs=["h9h"]),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 7", "Medieval India (Cholas, Delhi Sultanate, Mughals & Composite Culture)", 5, [top("Medieval Dynasties & Bhakti-Sufi Synthesis", [
                con("Cholas (Brihadishwara), Delhi Sultanate (Alauddin Khilji & Muhammad Bin Tughlaq) & Mughals (Babur, Akbar)", ["Analyze Mansabdari, Market reforms, Token currency"]),
                con("Composite Culture: Bhakti, Sufi & Christian Missionary Influences", ["Examine cultural synthesis"], page=6),
            ], page=5)], discipline="History", doc=hc_doc),
            ch("History 8", "The Modern Age in Europe (Renaissance, Reformation, Industrial Revolution)", 6, [top("European Transitions", [
                con("Renaissance (Causes & Art/Science), Reformation (Martin Luther) & Industrial Revolution", ["Contrast Capitalism vs Socialism"], page=6),
            ], page=6)], discipline="History", doc=hc_doc),
            ch("IA", "Internal Assessment (History & Civics Project)", 6, [top("One Syllabus-Related Project/Assignment", [
                con("Historical/Constitutional Case Study Project (20 Marks)", ["10 Internal + 10 External Examiner"], ctype="internal_assessment", page=7),
            ], page=7, ctype="internal_assessment")], marks=20, ctype="internal_assessment", discipline="History", doc=hc_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

        geo_ch = [
            ch("1", "Our World", 4, [top("Earth as Planet, Latitudes-Longitudes & Motions", [
                con("Geographic Grid, GMT, IDL, Time Calculation, Great Circles, Rotation & Revolution", ["Calculate local time and explain Equinoxes/Solstices"], key="g9w"),
            ], page=4)], discipline="Geography", doc=geo_doc),
            ch("2", "Structure of the Earth", 5, [top("Interior, Landforms, Rocks, Volcanoes, Earthquakes & Weathering", [
                con("Crust-Mantle-Core, Fold/Block/Residual Mountains, Plateaus, Plains & Rock Cycle", ["Distinguish rock types and landform formation"], key="g9s", prereqs=["g9w"]),
                con("Volcanoes, Earthquakes & Physical/Chemical/Biological Weathering + River/Wind Landforms", ["Explain meanders, deltas, sand dunes"], prereqs=["g9s"]),
            ], page=5)], discipline="Geography", doc=geo_doc),
            ch("3", "Hydrosphere", 5, [top("Tides & Ocean Currents", [
                con("Tide Patterns & Major Ocean Currents (Gulf Stream, Labrador, Kuroshio, Oyashio)", ["Explain climatic impact of ocean currents"]),
            ], page=5)], discipline="Geography", doc=geo_doc),
            ch("4", "Atmosphere", 5, [top("Structure, Insolation, Pressure, Winds & Humidity", [
                con("Atmospheric Layers, Ozone Depletion, Insolation Factors, Planetary/Periodic/Local Winds & Rainfall", ["Distinguish convectional, orographic, cyclonic precipitation"], page=6),
            ], page=5)], discipline="Geography", doc=geo_doc),
            ch("5", "Pollution", 6, [top("Sources, Effects & Preventive Measures", [
                con("Air, Water, Soil, Radiation & Noise Pollution and Preventive Measures", ["Evaluate vehicle emissions, sewage, plastics, organic farming"]),
            ], page=6)], discipline="Geography", doc=geo_doc),
            ch("6", "Natural Regions of the World", 6, [top("Bioclimatic Regions", [
                con("Equatorial, Tropical Grasslands/Deserts/Monsoon, Mediterranean, Temperate Grasslands, Taiga & Tundra", ["Correlate location, climate, vegetation, and human adaptations"]),
            ], page=6)], discipline="Geography", doc=geo_doc),
            ch("7", "Map Work (World Map)", 6, [top("World Physical & Regional Map Locations", [
                con("Oceans, Seas, Straits, Rivers, Plateaus, Mountains & Natural Regions on World Outline Map", ["Locate and identify key global features"], ctype="activity", page=7),
            ], page=6, ctype="activity")], discipline="Geography", doc=geo_doc),
            ch("IA", "Internal Assessment (Geography Practical/Project)", 7, [top("Record Work / Project Assignments", [
                con("Meteorological Instruments, Globe/Map Grid & Environmental Case Project (20 Marks)", ["10 Internal + 10 External Examiner"], ctype="internal_assessment", page=7),
            ], page=7, ctype="internal_assessment")], marks=20, ctype="internal_assessment", discipline="Geography", doc=geo_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]
    else:
        hc_ch = [
            ch("Civics 1", "The Union Legislature", 6, [top("Parliament: Lok Sabha & Rajya Sabha", [
                con("Federal Setup, Lok Sabha & Rajya Sabha Composition, Procedures, Speaker & Bills", ["Analyze Parliamentary powers and exclusive house powers"], key="c10p"),
            ], page=6)], discipline="Political Science", doc=hc_doc),
            ch("Civics 2", "The Union Executive", 6, [top("President, Vice-President, Prime Minister & Cabinet", [
                con("President's Election, Impeachment & Emergency Powers; Vice-President", ["Analyze Electoral College and national/financial/state emergencies"], prereqs=["c10p"]),
                con("Prime Minister, Council of Ministers vs Cabinet & Collective Responsibility", ["Distinguish Cabinet from Council of Ministers"], prereqs=["c10p"]),
            ], page=6)], discipline="Political Science", doc=hc_doc),
            ch("Civics 3", "The Judiciary", 6, [top("Supreme Court, High Courts & Subordinate Courts", [
                con("Supreme Court & High Courts: Jurisdiction, Judicial Review, Court of Record & Writs", ["Explain independence of judiciary"], key="c10j", prereqs=["c10p"]),
                con("Subordinate Courts (Civil vs Sessions) & Lok Adalats", ["State advantages of Lok Adalats"], prereqs=["c10j"]),
            ], page=6)], discipline="Political Science", doc=hc_doc),
            ch("History 1", "The Indian National Movement (1857 - 1917)", 6, [
                top("1857 Uprising, Rise of Nationalism & INC Formation", [
                    con("First War of Independence (1857) Causes & Queen Victoria's Proclamation", ["Examine administrative and army changes"], key="h10n"),
                    con("Growth of Nationalism, Socio-Religious Reformers, Press & INC Foundation (1885)", ["Study contributions of Roy, Phule, Dayananda, Vivekananda"], prereqs=["h10n"]),
                ], page=6),
                top("Early & Assertive Nationalists, Partition of Bengal & Lucknow Pact", [
                    con("Early Nationalists (Naoroji, Banerjee, Gokhale) vs Assertive Nationalists (Lal-Bal-Pal)", ["Analyze Partition of Bengal & Surat Split 1907"], prereqs=["h10n"]),
                    con("Formation of Muslim League (1906) & Lucknow Pact (1916)", ["Explain significance of Congress-League unity"], prereqs=["h10n"]),
                ], page=7),
            ], discipline="History", doc=hc_doc),
            ch("History 2", "Mass Phase of the National Movement (1915 - 1947)", 7, [
                top("Gandhian Movements & Subhas Chandra Bose", [
                    con("Non-Cooperation, Civil Disobedience (Dandi March, Gandhi-Irwin) & Quit India Movement", ["Examine Rowlatt Act, Jallianwala Bagh, Chauri Chaura, Cripps Mission"], prereqs=["h10n"]),
                    con("Forward Bloc & Indian National Army (Subhas Chandra Bose)", ["Identify objectives and contributions"], prereqs=["h10n"]),
                ], page=7),
                top("Independence and Partition of India", [
                    con("Cabinet Mission Plan, Mountbatten Plan & Indian Independence Act (1947)", ["Summarize main clauses"], prereqs=["h10n"]),
                ], page=7),
            ], discipline="History", doc=hc_doc),
            ch("History 3", "The Contemporary World", 7, [
                top("World Wars & Rise of Dictatorships", [
                    con("First World War: Causes, Treaty of Versailles & League of Nations", ["Analyze European alliances and Sarajevo crisis"], key="h10w"),
                    con("Rise of Fascism (Italy) and Nazism (Germany) & Second World War + Cold War", ["Connect appeasement, Poland invasion, Pearl Harbour, Hiroshima, NATO/Warsaw"], prereqs=["h10w"]),
                ], page=7),
                top("United Nations & Non-Aligned Movement", [
                    con("UN Objectives, General Assembly, Security Council, ICJ, UNICEF/WHO/UNESCO & Human Rights", ["Understand composition and functions"]),
                    con("Non-Aligned Movement (NAM) & Panchsheel", ["Identify NAM architects and Nehru's role"]),
                ], page=7),
            ], discipline="History", doc=hc_doc),
            ch("IA", "Internal Assessment (History & Civics Project)", 7, [top("One Project/Assignment", [
                con("Syllabus-Aligned Research Project (20 Marks)", ["Assessed independently by Subject Teacher (10) & External Examiner (10)"], ctype="internal_assessment", page=8),
            ], page=7, ctype="internal_assessment")], marks=20, ctype="internal_assessment", discipline="History", doc=hc_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

        geo_ch = [
            ch("1", "Interpretation of Topographical Maps", 8, [top("Grid Reference, Contours, Scale & Drainage/Settlements", [
                con("4/6-Figure Grid References, Contours, Scale (RF/Statement/Linear) & Toposheet Features", ["Calculate direct distances and full-grid areas"], ctype="practical", page=8, key="g10m"),
            ], page=8, ctype="practical")], discipline="Geography", doc=geo_doc),
            ch("2", "Map of India", 8, [top("Outline Map of India Marking & Identification", [
                con("Mountains/Plateaus/Plains, Rivers, Water Bodies, Monsoons, Minerals, Soils, Cities & Population", ["Mark 6 and identify 4 map features accurately"], ctype="practical", page=8, prereqs=["g10m"]),
            ], page=8, ctype="practical")], discipline="Geography", doc=geo_doc),
            ch("3", "Climate", 9, [top("Climate of India & Monsoon Mechanism", [
                con("Temperature/Rainfall Factors (Himalayas, Jet Streams, El Nino) & Four Indian Seasons", ["Interpret Indian climate data tables"], key="g10c"),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("4", "Soil Resources", 9, [top("Indian Soils, Erosion & Conservation", [
                con("Alluvial, Black, Red & Laterite Soils; Erosion Causes & Conservation Methods", ["Correlate soil composition with crops"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("5", "Natural Vegetation", 9, [top("Forest Types & Conservation", [
                con("Tropical Evergreen, Deciduous, Desert, Littoral & Mountain Forests; Agroforestry", ["Explain Van Mahotsav and social forestry"], prereqs=["g10c"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("6", "Water Resources", 9, [top("Rainwater Harvesting & Irrigation Methods", [
                con("Surface/Ground Water Conservation, Wells, Tube Wells, Tanks, Canal, Drip & Sprinkler Irrigation", ["Compare traditional and modern irrigation"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("7", "Mineral and Energy Resources", 9, [top("Minerals, Conventional & Non-Conventional Energy", [
                con("Iron Ore, Mn, Cu, Bauxite; Coal, Petroleum, Natural Gas; Bhakra Nangal & Hirakud Hydel Projects", ["Include Solar, Wind, Tidal, Geothermal, Nuclear & Biogas"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("8", "Agriculture", 9, [top("Farming Types, Seasons & Major Crops", [
                con("Green Revolution, Subsistence/Commercial Farming & Kharif/Rabi/Zayad Crops", ["Study rice, wheat, millets, pulses, sugarcane, oilseeds, cotton, jute, tea"], prereqs=["g10c"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("9", "Manufacturing Industries", 9, [top("Agro-Based & Mineral-Based Industries", [
                con("Sugar, Cotton/Silk Textiles; Iron-Steel (Tata Steel, Rourkela, Visakhapatnam), Petrochemicals & Electronics", ["Classify public/private and scale"]),
            ], page=9)], discipline="Geography", doc=geo_doc),
            ch("10", "Transport", 9, [top("Roadways, Railways, Airways & Waterways", [
                con("Expressways, Golden Quadrilateral, NSEW Corridor, Rail, Air & Inland/Coastal Waterways", ["Compare advantages and disadvantages"]),
            ], page=10)], discipline="Geography", doc=geo_doc),
            ch("11", "Waste Management", 10, [top("Impact, Disposal & Three Rs", [
                con("Global Warming, Acid Rain, Eutrophication, Biomagnification & Safe Disposal (Segregation/Dumping/Composting)", ["Apply Reduce, Reuse, Recycle strategies"]),
            ], page=10)], discipline="Geography", doc=geo_doc),
            ch("IA", "Internal Assessment (Geography Project Report)", 10, [top("Local/Regional Geography Field Project", [
                con("Project Report on Land Use, Market Survey, Wildlife, Tourism, Transport or Waste Treatment (20 Marks)", ["Assessed independently by Subject Teacher (10) & External Examiner (10)"], ctype="internal_assessment", page=10),
            ], page=10, ctype="internal_assessment")], marks=20, ctype="internal_assessment", discipline="Geography", doc=geo_doc,
               weight_notes="10 marks Internal + 10 marks External Examiner."),
        ]

    build_cisce_file(
        cls=cls,
        canonical_subject="Social Science",
        filename="social-science.json",
        subject_code="50",
        examination="ICSE (Indian Certificate of Secondary Education)",
        app_session=f"ICSE {year}" + (" (Class IX Cohort, AY 2026-27)" if cls == 9 else ""),
        pub_year=pub,
        total_marks=200, theory_marks=160, practical_marks=0, ia_marks=40,
        assessment_components=[
            {"name": "H.C.G. Paper 1: History & Civics (80 External + 20 IA)", "component_type": "mixed", "marks": 100, "notes": "2h written paper + 20 project IA."},
            {"name": "H.C.G. Paper 2: Geography (80 External + 20 IA)", "component_type": "mixed", "marks": 100, "notes": "2h written paper + 20 project IA."},
        ],
        passing_criteria="ICSE Group I Compulsory subject (H.C.G.); average of Paper 1 & Paper 2 reported on certificate.",
        source_docs=[hc_doc, geo_doc],
        subjects_spec=[
            {"slug": "history-civics", "name": "H.C.G. Paper 1: History & Civics", "code": "50-P1", "availability": "split_disciplines", "doc": hc_doc, "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4 if cls == 9 else 6, "chapters": hc_ch, "extensions": {"split_paper": "H.C.G. Paper 1: History & Civics", "cisce_group": "Group I (Compulsory)"}},
            {"slug": "geography", "name": "H.C.G. Paper 2: Geography", "code": "50-P2", "availability": "split_disciplines", "doc": geo_doc, "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4 if cls == 9 else 8, "chapters": geo_ch, "extensions": {"split_paper": "H.C.G. Paper 2: Geography", "cisce_group": "Group I (Compulsory)"}},
        ],
        notes="ICSE Social Science is conducted as H.C.G. (50): Paper 1 History & Civics and Paper 2 Geography (each 100 marks, averaged out of 100).",
        meta_extensions={"cisce_group": "Group I (Compulsory)", "split_paper": "H.C.G. Paper 1 (History & Civics) & Paper 2 (Geography)"},
    )


def build_isc_english(cls: int):
    year = 2028 if cls == 11 else 2027
    pub = "2026" if cls == 11 else "2025"
    doc = cisce_doc("isc", year, "english", f"ISC {year} English (801) Syllabus", pub)

    p1_chapters = [
        ch("Q1", "Composition Writing (400-450 words)", 4, [top("Extended Essay Writing", [
            con("Narrative, Descriptive, Discursive, Argumentative, Reflective & Short Story Essays", ["Synthesize arguments in 400-450 words"], key="ie1"),
        ], page=4)], marks=20),
        ch("Q2", "Directed Writing & Proposal Writing", 4, [top("Structured Writing Tasks", [
            con("Directed Writing: Article, Book/Film Review, Newspaper Report, Speech, SOP/Personal Profile", ["Amplify given points accurately (300 words)"], prereqs=["ie1"]),
            con("Proposal Writing (Heading, Statement of Purpose/Objectives, List of Measures)", ["Follow ISC formal proposal rubric (150 words)"]),
        ], page=4)], marks=25, weight_notes="15 marks Directed Writing + 10 marks Proposal Writing = 25 marks."),
        ch("Q3", "Short-Answer Grammar Questions", 4, [top("Transformation, Phrasal Verbs & Tenses", [
            con("Sentence Transformation, Phrasal Verbs/Prepositions & Appropriate Verb Forms", ["Preserve sentence meaning accurately"]),
        ], page=4)], marks=15),
        ch("Q4", "Reading Comprehension & Precis Summary", 4, [top("Unseen Prose Analysis & 100-Word Summary", [
            con("Contextual Vocabulary, Inference & 100-Word Grid Summary", ["Summarize specific prose arguments"]),
        ], page=4)], marks=20),
        ch("IA", "Paper II: Project Work (Listening, Speaking & Writing Skills)", 5, [top("Aural, Oral & 500-Word Written Evaluation", [
            con("Listening Comprehension (5m), Oral Presentation (5m) & 500-Word Writing Assignment (10m)", ["In Class XII: Internal Teacher (10) + Visiting Examiner (10)"], ctype="internal_assessment", page=7),
        ], page=6, ctype="internal_assessment")], marks=20, ctype="internal_assessment",
           weight_notes="5m Listening + 5m Speaking + 10m Writing Skills (Visiting Examiner in XII)."),
    ]

    if cls == 11:
        p2_ch = [
            ch("Section I", "Drama: Macbeth - William Shakespeare (Acts I & II)", 9, [top("Shakespearean Tragedy (Acts I-II)", [
                con("Macbeth Acts I & II - Ambition, Supernatural, Soliloquies & Plot Analysis", ["Analyze character and dramatic tension"], key="mac11"),
            ], page=9)]),
            ch("Section II", "PRISM: A Collection of ISC Short Stories (Class XI)", 9, [top("Five Prescribed Short Stories", [
                con("A Living God - Lafcadio Hearn", ["Analyze heroism and sacrifice"]),
                con("Advice to Youth - Mark Twain", ["Examine satirical didacticism"]),
                con("The Paper Menagerie - Ken Liu", ["Explore cultural identity and family memory"]),
                con("The Great Automatic Grammatizator - Roald Dahl", ["Critique mechanization of creativity"]),
                con("Thank You, Ma'am - Langston Hughes", ["Analyze empathy and redemption"]),
            ], page=9)]),
            ch("Section III", "RHAPSODY: A Collection of ISC Poems (Class XI)", 9, [top("Five Prescribed Poems", [
                con("Abhisara: The Tryst - Rabindranath Tagore", ["Explore spiritual detachment and compassion"]),
                con("Why I Like the Hospital - Tony Hoagland", ["Analyze tone, irony, and vulnerability"]),
                con("Sonnet 116 - William Shakespeare", ["Analyze Shakespearean sonnet form and constancy of love"]),
                con("Death of a Naturalist - Seamus Heaney", ["Examine imagery of nature and loss of innocence"]),
                con("Strange Meeting - Wilfred Owen", ["Analyze war realism and pararhyme"]),
            ], page=9)]),
            ch("IA", "Paper II: Project Work (Literature Assignment)", 10, [top("Written Assignment (1000-1500 words)", [
                con("Critical Literary Assignment on Class XI Prescribed Texts (20 Marks)", ["Process 6m + Understanding/Analysis 8m + Presentation 6m"], ctype="internal_assessment", page=10),
            ], page=10, ctype="internal_assessment")], marks=20, ctype="internal_assessment"),
        ]
    else:
        p2_ch = [
            ch("Section I", "Drama: Macbeth - William Shakespeare (Acts III, IV & V)", 9, [top("Shakespearean Tragedy (Acts III-V)", [
                con("Macbeth Acts III-V - Guilt, Tyranny, Sleepwalking, Fall & Moral Order", ["Analyze dramatic climax and tragic resolution"], key="mac12"),
            ], page=9)]),
            ch("Section II", "PRISM: A Collection of ISC Short Stories (Class XII)", 9, [top("Five Prescribed Short Stories", [
                con("Atithi / Guest - Rabindranath Tagore", ["Analyze wandering spirit and rural hospitality"]),
                con("The Cookie Lady - Philip K. Dick", ["Examine speculative tension and isolation"]),
                con("There Will Come Soft Rains - Ray Bradbury", ["Analyze post-apocalyptic irony and automation"]),
                con("Indigo - Satyajit Ray", ["Analyze colonial memory and supernatural suspense"]),
                con("The Medicine Bag - Virginia Driving Hawk Sneve", ["Explore Native American heritage and coming of age"]),
            ], page=9)]),
            ch("Section III", "RHAPSODY: A Collection of ISC Poems (Class XII)", 9, [top("Five Prescribed Poems", [
                con("Telephone Conversation - Wole Soyinka", ["Analyze racial satire and dramatic monologue"]),
                con("Tithonus - Alfred, Lord Tennyson", ["Examine immortality vs mortality in dramatic monologue"]),
                con("Beethoven - Shane Koyczan", ["Analyze performance poetry, rhythm, and resilience"]),
                con("Small Towns and the River - Mamang Dai", ["Analyze animist imagery and mortality"]),
                con("Death be not Proud - John Donne", ["Examine metaphysical conceit and paradox"]),
            ], page=9)]),
            ch("IA", "Paper II: Project Work (Literature Assignment)", 9, [top("Written Assignment (1000-1500 words)", [
                con("Critical Literary Assignment Evaluated by Teacher (10m) & Visiting Examiner (10m)", ["Based solely on Class XII prescribed texts"], ctype="internal_assessment", page=9),
            ], page=9, ctype="internal_assessment")], marks=20, ctype="internal_assessment"),
        ]

    build_cisce_file(
        cls=cls, canonical_subject="English", filename="english.json", subject_code="801",
        examination="ISC (Indian School Certificate)",
        app_session=f"ISC {year}" + (" (Class XI Cohort, AY 2026-27)" if cls == 11 else ""),
        pub_year=pub, total_marks=200, theory_marks=160, practical_marks=0, ia_marks=40,
        assessment_components=[
            {"name": "English Language Paper I (Theory 3h)", "component_type": "theory", "marks": 80, "notes": "20+25+15+20 = 80 marks."},
            {"name": "English Language Paper II (Project Work)", "component_type": "internal_assessment", "marks": 20, "notes": "5 Listening + 5 Speaking + 10 Writing."},
            {"name": "Literature in English Paper I (Theory 3h)", "component_type": "theory", "marks": 80, "notes": "Drama + Prism Prose + Rhapsody Poetry."},
            {"name": "Literature in English Paper II (Project Work)", "component_type": "internal_assessment", "marks": 20, "notes": "1000-1500 word critical literary assignment."},
        ],
        passing_criteria="Compulsory ISC subject (801); pass mark 35%.",
        source_docs=[doc],
        subjects_spec=[
            {"slug": "english-language", "name": "English Language (801)", "code": "801-P1", "availability": "split_disciplines", "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 4, "chapters": p1_chapters, "extensions": {"split_paper": "English Language (801)"}},
            {"slug": "literature-in-english", "name": "Literature in English (801)", "code": "801-P2", "availability": "split_disciplines", "total_marks": 100, "theory_marks": 80, "practical_marks": 0, "ia_marks": 20, "start_page": 8, "chapters": p2_ch, "extensions": {"split_paper": "Literature in English (801)"}},
        ],
        notes="ISC English (801) comprises English Language and Literature in English (100 marks each; averaged on ISC certificate).",
        meta_extensions={"split_paper": "English Language & Literature in English"},
    )


def build_isc_maths(cls: int):
    year = 2028 if cls == 11 else 2027
    pub = "2026" if cls == 11 else "2025"
    doc = cisce_doc("isc", year, "mathematics", f"ISC {year} Mathematics (860) Syllabus", pub)
    if cls == 11:
        chapters = [
            ch("1", "Sets and Functions", 5, [
                top("Sets, Relations & Functions", [
                    con("Sets, Subsets, Power Set, Intervals, Venn Diagrams & Complements", ["Apply De Morgan's and complement laws"], key="m11s"),
                    con("Cartesian Product, Relations, Functions & Standard Graphs", ["Identify domain/range of modulus, signum, greatest integer, exp, log functions"], prereqs=["m11s"]),
                ], page=5),
                top("Trigonometric Functions", [
                    con("Radians (S=r*theta), Unit Circle, Domain/Range, Graphs & Compound/Multiple/Transformation Identities", ["Apply sin(x+-y), cos(x+-y), sin2x/3x, sum-to-product formulae"], prereqs=["m11s"]),
                ], page=5),
            ], marks=18),
            ch("2", "Algebra", 6, [
                top("Complex Numbers & Quadratic Equations", [
                    con("Complex Numbers: Argand Plane, Modulus, Argument, Square Root & Cube Roots of Unity", ["Perform complex arithmetic and polar form"], key="m11c"),
                    con("Quadratic Equations, Nature of Roots, Common Roots, Graphs & Method-of-Intervals Inequalities", ["Solve rational quadratic inequalities"], prereqs=["m11c"]),
                ], page=6),
                top("Permutations, Combinations, Binomial Theorem & Sequences", [
                    con("Permutations (Restricted, Repeated, Circular) & Combinations (nPr, nCr)", ["Solve counting problems"], key="m11p"),
                    con("Binomial Theorem for Positive Integral Index, Pascal's Triangle & General/Middle Term", ["Compute general binomial coefficients"], prereqs=["m11p"]),
                    con("Arithmetic & Geometric Progressions, AM-GM Relation & Special Sums (sum n, n^2, n^3)", ["Sum infinite GP (|r|<1) and difference method"], prereqs=["m11c"]),
                ], page=7),
            ], marks=26),
            ch("3", "Coordinate Geometry", 8, [
                top("Straight Lines & Circles", [
                    con("Shifting Origin, Line Forms, Distance Point-Line, Angle Bisectors & Family of Lines", ["Solve locus problems and orthocentre/incentre"], key="m11l"),
                    con("Circles: Standard, Diameter, General, Parametric Forms & Axis Intercepts", ["Find circle equations and relative positions"], prereqs=["m11l"]),
                ], page=8),
                top("Conic Sections & Intro to 3D Geometry", [
                    con("Parabola, Ellipse & Hyperbola (Standard Equations, Foci, Directrix, Latus Rectum, Eccentricity)", ["Use focal properties SP=ePL and SP+-S'P=2a"], prereqs=["m11l"]),
                    con("3D Coordinates, Distance Formula & Section Formula in Space", ["Extend 2D formulas to R^3"], prereqs=["m11l"]),
                ], page=9),
            ], marks=20),
            ch("4", "Calculus", 10, [top("Limits and Derivatives", [
                con("Existence of Limits (LHL/RHL), Standard Algebraic/Trig/Exp/Log Limits & Indeterminate Forms", ["Evaluate limits rigorously"], key="m11cal"),
                con("Derivative from First Principles, Sum/Product/Quotient Rules & Algebraic/Trig Derivatives", ["Relate derivative to tangent slope"], prereqs=["m11cal"]),
            ], page=10)], marks=8),
            ch("5", "Statistics and Probability", 11, [top("Dispersion & Axiomatic Probability", [
                con("Mean Deviation, Variance, Standard Deviation (Direct/Shortcut/Step-Deviation) & Combined Mean/SD", ["Quantify statistical dispersion"]),
                con("Random Experiments, Sample Space, Axiomatic Probability & Addition Theorem", ["Analyze mutually exclusive and exhaustive events"], prereqs=["m11p"]),
            ], page=11)], marks=8),
            ch("II", "Paper II: Project Work (Two Projects)", 11, [top("Two Mathematical Projects (10 Marks Each)", [
                con("Set/Venn, Trig Graphs, Argand Plane, Quadratic Max/Min, Pascal Triangle, Conics & Probability Trees", ["Format 1m + Content 4m + Findings 2m + Viva 3m per project"], ctype="internal_assessment", page=11),
            ], page=11, ctype="internal_assessment")], marks=20, ctype="internal_assessment"),
        ]
    else:
        chapters = [
            ch("1", "Relations and Functions", 12, [top("Relations, Invertible Functions & Inverse Trigonometry", [
                con("Reflexive, Symmetric, Transitive, Equivalence Relations & One-One/Onto/Composite/Invertible Functions", ["Sketch graphs of inverse functions"], key="m12f"),
                con("Inverse Trigonometric Functions: Principal Value Branch, Domain/Range & Identities", ["Apply 2sin^-1 x, 2cos^-1 x, 2tan^-1 x formulae"], prereqs=["m12f"]),
            ], page=12)], marks=10),
            ch("2", "Algebra", 12, [top("Matrices and Determinants", [
                con("Matrices (up to 3x3): Types, Multiplication, Symmetric/Skew-Symmetric, Adjoint, Inverse & Martin's Rule", ["Solve consistent/inconsistent systems AX=B"], key="m12m"),
                con("Determinants (up to 3x3): Minors, Cofactors, Properties & Triangle Area/Collinearity", ["Evaluate determinant equations"], prereqs=["m12m"]),
            ], page=12)], marks=10),
            ch("3", "Calculus", 13, [
                top("Continuity, Differentiability & Applications of Derivatives", [
                    con("Continuity, Removable Discontinuity, Chain Rule, Implicit/Parametric/Logarithmic & 2nd Order Derivatives", ["Differentiate functions w.r.t. other functions"], key="m12c", prereqs=["m12f"]),
                    con("Tangents/Normals, Rate Measure, Increasing/Decreasing, Maxima/Minima (1st & 2nd Derivative Tests)", ["Solve optimization word problems"], prereqs=["m12c"]),
                ], page=13),
                top("Integrals, Area Under Curve & Differential Equations", [
                    con("Indefinite & Definite Integrals (Substitution, Partial Fractions, By Parts, Special Forms & Properties)", ["Apply even/odd and mirror definite integral properties"], key="m12i", prereqs=["m12c"]),
                    con("Application of Integrals: Area Bounded by Lines, Circles, Parabolas, Ellipses & Modulus/Exp/Log Curves", ["Compute area enclosed between two curves"], prereqs=["m12i"]),
                    con("Differential Equations: Order, Degree, Variable Separable, Homogeneous & Linear (dy/dx + Py = Q)", ["Form and solve 1st order 1st degree ODEs"], prereqs=["m12i"]),
                ], page=14),
            ], marks=35),
            ch("4", "Vector Algebra", 15, [top("Vectors, Dot & Cross Products", [
                con("Position Vector, Section Formula, Scalar (Dot) Product, Projection & Vector (Cross) Product", ["Compute area of triangle/parallelogram and collinearity"], key="m12v"),
            ], page=15)], marks=5),
            ch("5", "Three-Dimensional Geometry", 15, [top("Direction Cosines, Lines & Planes in 3D", [
                con("Direction Cosines/Ratios, Cartesian/Vector Lines, Skew Lines & Shortest Distance", ["Compute point-to-line distance"], prereqs=["m12v"]),
                con("Cartesian & Vector Equations of Planes, Line-Plane Intersection, Angles & Point-to-Plane Distance", ["Convert between normal, one-point, and intercept forms"], prereqs=["m12v"]),
            ], page=15)], marks=6),
            ch("6", "Linear Programming", 16, [top("Graphical Linear Programming (2 Variables)", [
                con("LP Formulation, Constraints, Objective Function & Graphical Bounded/Unbounded Feasible Regions", ["Locate optimal corner-point solutions"], prereqs=["m12m"]),
            ], page=16)], marks=5),
            ch("7", "Probability", 16, [top("Conditional Probability, Bayes' Theorem & Random Variables", [
                con("Conditional Probability, Multiplication Theorem, Independent Events, Total Probability & Bayes' Theorem", ["Compute posterior probabilities"], key="m12p"),
                con("Random Variable, Probability Distribution & Mean", ["Tabulate discrete distributions"], prereqs=["m12p"]),
            ], page=16)], marks=9),
            ch("II", "Paper II: Project Work (Two Projects)", 16, [top("Two Projects Evaluated Internally & by Visiting Examiner", [
                con("Invertible/Trig Graphs, Consistent Linear Systems, Optimization, Bayes, LP Diet/Transport & Bounded Areas", ["10 marks per project (7m teacher/visiting average + 3m Viva)"], ctype="internal_assessment", page=16),
            ], page=16, ctype="internal_assessment")], marks=20, ctype="internal_assessment"),
        ]

    build_cisce_file(
        cls=cls, canonical_subject="Mathematics", filename="mathematics.json", subject_code="860",
        examination="ISC (Indian School Certificate)",
        app_session=f"ISC {year}" + (" (Class XI Cohort, AY 2026-27)" if cls == 11 else ""),
        pub_year=pub, total_marks=100, theory_marks=80, practical_marks=0, ia_marks=20,
        assessment_components=[
            {"name": "Paper I: Theory (3 hours)", "component_type": "theory", "marks": 80, "notes": "Sum of unit marks equals 80."},
            {"name": "Paper II: Project Work (Two Projects)", "component_type": "internal_assessment", "marks": 20, "notes": "Evaluated by Teacher and Visiting Examiner (in Class XII)."},
        ],
        passing_criteria="ISC elective Mathematics (860); pass mark 35%.",
        source_docs=[doc],
        subjects_spec=[{
            "slug": "mathematics", "name": "Mathematics (860)", "start_page": 4 if cls == 11 else 11, "chapters": chapters,
        }],
    )


def build_isc_physics(cls: int):
    year = 2028 if cls == 11 else 2027
    doc = cisce_doc("isc", year, "physics", f"ISC {year} Physics (861) Syllabus", "2026")
    if cls == 11:
        chapters = [
            ch("1", "Physical World and Measurement", 5, [top("SI Units, Significant Figures & Dimensional Analysis", [
                con("SI Base/Derived Units, Significant Figures, Order of Magnitude & Dimensional Analysis", ["Check dimensional homogeneity and convert units"], key="ph11u"),
            ], page=5)], weight_notes="Grouped ISC weightage: 23 marks across Units 1, 2, and 3."),
            ch("2", "Kinematics", 5, [
                top("Motion in a Straight Line", [
                    con("Frames of Reference, Calculus of Motion (dx/dt, integral v dt), Graphs & Free Fall", ["Derive kinematic equations analytically and graphically"], key="ph11k", prereqs=["ph11u"]),
                ], page=5),
                top("Motion in a Plane", [
                    con("Vector Algebra (Unit Vectors, Dot/Cross Products), Relative/Projectile Motion & Uniform Circular Motion", ["Derive projectile trajectory, range, time of flight"], prereqs=["ph11k"]),
                ], page=6),
            ], weight_notes="Grouped ISC weightage: 23 marks across Units 1, 2, and 3."),
            ch("3", "Laws of Motion", 6, [top("Newton's Laws, Momentum, Friction & Circular Dynamics", [
                con("Newton's 3 Laws, Conservation of Linear Momentum, Impulse & Connected Bodies", ["Draw free-body diagrams"], key="ph11l", prereqs=["ph11k"]),
                con("Static/Kinetic/Rolling Friction, Inclined Plane, Banking of Roads & Vertical Circle Motion", ["Solve numericals with angle of repose and centripetal force"], prereqs=["ph11l"]),
            ], page=6)], weight_notes="Grouped ISC weightage: 23 marks across Units 1, 2, and 3."),
            ch("4", "Work, Power and Energy", 7, [top("Work-Energy Theorem, Springs & Collisions", [
                con("Variable-Force Work, Spring PE (1/2 kx^2), Work-Energy Theorem, Conservation & Power P=F.v", ["Compare conservative vs non-conservative forces"], key="ph11w", prereqs=["ph11l"]),
                con("1D & 2D Elastic/Inelastic Collisions", ["Derive final velocities for m1 != m2"], prereqs=["ph11w"]),
            ], page=7)], weight_notes="Grouped ISC weightage: 17 marks across Units 4, 5, and 6."),
            ch("5", "Motion of System of Particles and Rigid Body", 8, [top("COM, Moment of Inertia & Angular Momentum", [
                con("Centre of Mass, Torque, Angular Momentum Conservation & Rotational Kinematics", ["State parallel and perpendicular axes theorems"], prereqs=["ph11l"]),
                con("Moments of Inertia of Ring, Disc, Rod, Cylinders & Spheres", ["Apply I formulae (derivations excluded)"], prereqs=["ph11w"]),
            ], page=8)], weight_notes="Grouped ISC weightage: 17 marks across Units 4, 5, and 6."),
            ch("6", "Gravitation", 8, [top("Kepler's Laws, Potential, Escape Velocity & Satellites", [
                con("Newton's Law, Variation of g (Altitude, Depth, Latitude), Field & Potential Energy", ["Derive g variations and V=-GM/r"], prereqs=["ph11l"]),
                con("Escape Velocity, Orbital Velocity, Geostationary/Polar Satellites & Kepler's Three Laws", ["Prove Kepler's 3rd law for circular orbits"], prereqs=["ph11w"]),
            ], page=8)], weight_notes="Grouped ISC weightage: 17 marks across Units 4, 5, and 6."),
            ch("7", "Properties of Bulk Matter", 9, [top("Elasticity, Fluid Flow, Viscosity & Surface Tension", [
                con("Hooke's Law, Stress-Strain, Young's/Bulk/Shear Moduli, Poisson Ratio & Strain Energy", ["Calculate energy stored in stretched wire"], prereqs=["ph11w"]),
                con("Pascal's Law, Continuity, Bernoulli's Theorem, Viscosity (Stokes/Poiseuille) & Surface Tension", ["Derive terminal velocity and capillary rise"], key="ph11b", prereqs=["ph11l"]),
            ], page=9)], weight_notes="Grouped ISC weightage: 20 marks across Units 7, 8, and 9."),
            ch("8", "Heat and Thermodynamics", 9, [top("Thermal Expansion, Radiation & Laws of Thermodynamics", [
                con("Thermal Conductivity (Searle), Blackbody/Cavity Radiation, Wien's & Stefan-Boltzmann Laws", ["Analyze spectral radiancy curves"], key="ph11t"),
                con("Zeroth, First & Second Laws of Thermodynamics, Isothermal/Adiabatic Work & Carnot Cycle", ["Apply Q=dU+W, Cp-Cv=R, eta=1-T2/T1"], prereqs=["ph11t"]),
            ], page=9)], weight_notes="Grouped ISC weightage: 20 marks across Units 7, 8, and 9."),
            ch("9", "Behaviour of Perfect Gases and Kinetic Theory", 11, [top("Kinetic Pressure, Temperature & Equipartition of Energy", [
                con("p=1/3 rho c^2, c_rms, Kinetic Interpretation of T, Degrees of Freedom, Equipartition & Mean Free Path", ["Compute specific heat ratios via degrees of freedom"], prereqs=["ph11t"]),
            ], page=11)], weight_notes="Grouped ISC weightage: 20 marks across Units 7, 8, and 9."),
            ch("10", "Oscillations and Waves", 11, [
                top("Simple Harmonic Motion", [
                    con("SHM Differential Equation, Energy in SHM, Spring Oscillations & Simple Pendulum", ["Graph U, K, E vs displacement"], prereqs=["ph11k"]),
                ], page=11),
                top("Waves, Superposition & Standing Waves", [
                    con("Progressive Harmonic Wave y=A sin(kx+-wt), Speed of Sound (Laplace Correction) & Beats", ["Compare factors affecting speed of sound"], prereqs=["ph11t"]),
                    con("Standing Waves in Stretched Strings & Open/Closed Organ Pipes (Harmonics)", ["Use sonometer law and node/antinode equations"], prereqs=["ph11k"]),
                ], page=12),
            ], marks=10),
            ch("II", "Paper II: Practical Work, Project Work & Practical File", 12, [
                top("12 Laboratory Experiments + 3 Demonstrations", [
                    con("Vernier, Screw Gauge, Spherometer, Inclined Plane/Friction, Pendulum, Spring, Boyle's Law, Cooling Curve, Resonance Column, Sonometer & Calorimeter", ["15 marks Practical exam (3 hours)"], ctype="practical", page=12),
                ], page=12, ctype="practical"),
                top("Project Work (10m) & Practical File (5m)", [
                    con("Technical Physics Project Report & Annual Practical File", ["10 marks Project + 5 marks Practical File = 15 marks"], ctype="internal_assessment", page=13),
                ], page=13, ctype="internal_assessment"),
            ], marks=30, ctype="mixed", weight_notes="Paper II Practical (15m) + Project Work (10m) + Practical File (5m) = 30 marks."),
        ]
    else:
        chapters = [
            ch("1", "Electrostatics", 16, [top("Coulomb's Law, Gauss's Theorem, Potential & Capacitors", [
                con("Electric Charge, Coulomb's Law, Field Lines, Electric Dipole, Torque & Gauss's Theorem Applications", ["Find E for line, sheet, and spherical shell"], key="ph12es"),
                con("Electrostatic Potential, Potential Energy, Dielectrics & Parallel Plate Capacitors", ["Derive series/parallel C, U=1/2CV^2, C'=e0A/(d-t+t/er)"], prereqs=["ph12es"]),
            ], page=16)], weight_notes="Grouped ISC weightage: 14 marks across Units 1 and 2."),
            ch("2", "Current Electricity", 17, [top("Drift Velocity, Ohm's Law, Kirchhoff & Potentiometer", [
                con("Drift Velocity, Mobility, I=neAv_d, Vector J=sigma E, Cells Grouping & Internal Resistance", ["Analyze temperature dependence of resistivity"], key="ph12ce", prereqs=["ph12es"]),
                con("Kirchhoff's Laws, Wheatstone Bridge, Metre Bridge & Potentiometer Applications", ["Measure EMF ratio and internal resistance"], prereqs=["ph12ce"]),
            ], page=17)], weight_notes="Grouped ISC weightage: 14 marks across Units 1 and 2."),
            ch("3", "Magnetic Effects of Current and Magnetism", 18, [top("Biot-Savart, Ampere's Law, Galvanometer & Magnetic Materials", [
                con("Oersted, Biot-Savart Law, Ampere's Circuital Law, Lorentz Force & Moving Coil Galvanometer", ["Convert galvanometer to ammeter and voltmeter"], key="ph12m", prereqs=["ph12ce"]),
                con("Magnetic Dipole, Dia/Para/Ferromagnetic Susceptibility, Curie's Law, Hysteresis & Electromagnets", ["Compare retentivity and coercivity on B-H loop"], prereqs=["ph12m"]),
            ], page=18)], weight_notes="Grouped ISC weightage: 16 marks across Units 3 and 4."),
            ch("4", "Electromagnetic Induction and Alternating Currents", 20, [top("Faraday/Lenz Laws, Self/Mutual Inductance & AC Circuits", [
                con("Faraday's Laws, Lenz's Law, Motional EMF, Eddy Currents, Self/Mutual Inductance & Transformers", ["Derive solenoid L and coaxial M"], prereqs=["ph12m"]),
                con("AC RMS/Mean Values, Phasors, Series LCR Circuit, Impedance Z, Resonance, Q-Factor & AC Generator", ["Compute wattless current and power factor cos phi"], prereqs=["ph12m"]),
            ], page=20)], weight_notes="Grouped ISC weightage: 16 marks across Units 3 and 4."),
            ch("5", "Electromagnetic Waves", 21, [top("Displacement Current & EM Spectrum", [
                con("Displacement Current, Transverse Nature & EM Spectrum (Radio to Gamma Production/Uses)", ["Order EM regions by frequency and wavelength"], prereqs=["ph12m"]),
            ], page=21)], marks=2),
            ch("6", "Optics", 21, [
                top("Ray Optics & Optical Instruments", [
                    con("Spherical Mirrors, Snell's Law, TIR, Prism Minimum Deviation, Spherical Refraction & Lens Maker Formula", ["Derive lens/mirror formulae and lens-mirror combinations"], key="ph12o"),
                    con("Simple & Compound Microscopes and Astronomical Telescopes (Refracting & Reflecting)", ["Derive magnifying powers at D and infinity"], prereqs=["ph12o"]),
                ], page=21),
                top("Wave Optics (Huygens, Interference & Diffraction)", [
                    con("Huygens' Principle (Reflection/Refraction Proofs), Young's Double Slit Interference & Single-Slit Diffraction", ["Derive fringe width beta=D*lambda/d and central maximum width"], prereqs=["ph12o"]),
                ], page=22),
            ], marks=18),
            ch("7", "Dual Nature of Radiation and Matter", 23, [top("Photoelectric Effect & de Broglie Matter Waves", [
                con("Einstein's Photoelectric Equation, Hertz/Lenard Facts & Stopping Potential Graph", ["Determine Planck's constant h from Vs vs frequency"], key="ph12q", prereqs=["ph12o"]),
                con("de Broglie Wavelength (lambda=h/mv) & Davisson-Germer Electron Diffraction", ["Explain wave-particle duality"], prereqs=["ph12q"]),
            ], page=23)], marks=7),
            ch("8", "Atoms and Nuclei", 23, [top("Bohr Atom, Binding Energy, Fission & Fusion", [
                con("Geiger-Marsden Alpha Scattering, Bohr Model (Radius, Velocity, Energy) & Hydrogen Spectral Series", ["Compute emission lines across Lyman-Pfund series"], key="ph12n", prereqs=["ph12q"]),
                con("Mass Defect, Binding Energy per Nucleon Curve, Fission Reactor & Thermonuclear Fusion", ["Calculate Q-values (~200 MeV fission)"], prereqs=["ph12n"]),
            ], page=23)], marks=6),
            ch("9", "Electronic Devices", 24, [top("Semiconductors, Diodes, Rectifiers & Zener Regulator", [
                con("Energy Bands (Conductors/Insulators/Semiconductors), Intrinsic/Extrinsic p-n Junction & I-V Curve", ["Explain depletion layer and barrier potential"], prereqs=["ph12q"]),
                con("Half/Full Wave Rectifiers, LED, Photodiode, Solar Cell & Zener Diode Voltage Regulator", ["Note bridge rectifier of 4 diodes excluded"], prereqs=["ph12ce"]),
            ], page=24)], marks=7),
            ch("II", "Paper II: Practical Work, Project Work & Practical File", 24, [
                top("12 Required Experiments (Optics & Electricity) + 6 Demonstrations", [
                    con("Convex/Concave Lens & Mirror u-v Graphs, Metre Bridge, Ohm's Law & Potentiometer", ["Practical paper (3h, 15 marks) includes 1 mandatory best-fit graph"], ctype="practical", page=25),
                ], page=25, ctype="practical"),
                top("Project Work (10m) & Practical File (5m)", [
                    con("Theory/Model/Investigatory Project & Practical File Evaluated by Visiting Examiner", ["10 marks Project + 5 marks Practical File = 15 marks"], ctype="internal_assessment", page=26),
                ], page=26, ctype="internal_assessment"),
            ], marks=30, ctype="mixed", weight_notes="Paper II Practical (15m) + Project Work (10m) + Practical File (5m) = 30 marks."),
        ]

    build_cisce_file(
        cls=cls, canonical_subject="Physics", filename="physics.json", subject_code="861",
        examination="ISC (Indian School Certificate)",
        app_session=f"ISC {year}" + (" (Class XI Cohort, AY 2026-27)" if cls == 11 else ""),
        pub_year="2026", total_marks=100, theory_marks=70, practical_marks=15, ia_marks=15,
        assessment_components=[
            {"name": "Paper I: Theory (3 hours)", "component_type": "theory", "marks": 70, "notes": "SI units compulsory; grouped weightages sum to 70."},
            {"name": "Paper II: Practical Examination (3 hours)", "component_type": "practical", "marks": 15, "notes": "Experiments and graph analysis."},
            {"name": "Project Work", "component_type": "internal_assessment", "marks": 10, "notes": "Assessed by Visiting Examiner in Class XII."},
            {"name": "Practical File", "component_type": "internal_assessment", "marks": 5, "notes": "Annual lab record."},
        ],
        passing_criteria="ISC elective Physics (861); pass mark 35%.",
        source_docs=[doc],
        subjects_spec=[{
            "slug": "physics", "name": "Physics (861)", "start_page": 4 if cls == 11 else 15, "chapters": chapters,
        }],
    )


def build_isc_chemistry(cls: int):
    year = 2028 if cls == 11 else 2027
    pub = "2026" if cls == 11 else "2025"
    doc = cisce_doc("isc", year, "chemistry", f"ISC {year} Chemistry (862) Syllabus", pub)
    if cls == 11:
        chapters = [
            ch("1", "Some Basic Concepts of Chemistry", 5, [top("Mole Concept, Stoichiometry & Volumetric Equivalents", [
                con("Significant Figures, Laws of Chemical Combination, Mole Concept, Empirical Formula & Limiting Reagent", ["Solve mass/volume stoichiometry and normality/molarity equations"], key="c11b"),
            ], page=5)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("2", "Structure of Atom", 5, [top("Atomic Models & Quantum Mechanical Model", [
                con("Rutherford, Bohr Model (Hydrogen Spectra), de Broglie, Heisenberg & Schrodinger Orbitals", ["Apply Aufbau, Pauli, Hund's rule and (n+l) rule"], key="c11a", prereqs=["c11b"]),
            ], page=6)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("3", "Classification of Elements and Periodicity in Properties", 6, [top("Periodic Law & Trends (s, p, d, f Blocks)", [
                con("Mendeleev vs Modern Law, IUPAC Z>100, Atomic/Ionic Radii, IE, EGE, EN & Diagonal Relationship", ["Explain periodicity via screening and nuclear charge"], key="c11p", prereqs=["c11a"]),
            ], page=6)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("4", "Chemical Bonding and Molecular Structure", 7, [top("Ionic, Covalent, VSEPR, Hybridisation & MOT", [
                con("Born-Haber Cycle, Fajan's Rules, VSEPR, Hybridisation (sp, sp2, sp3, d-orbitals), Resonance & H-Bonding", ["Draw Lewis structures and formal charges"], prereqs=["c11p"]),
                con("Molecular Orbital Theory (H2 to Ne2): Bond Order & Paramagnetism of O2", ["Compare relative stabilities of O2/N2 ions"], prereqs=["c11a"]),
            ], page=7)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("5", "Chemical Thermodynamics", 8, [top("First, Second & Third Laws, Enthalpy & Gibbs Free Energy", [
                con("First Law, Enthalpies (Formation, Combustion, Bond, Hess's Law) & Cp-Cv=R", ["Calculate reversible vs irreversible work and Hess cycles"], prereqs=["c11b"]),
                con("Second Law, Entropy, Gibbs Free Energy (dG) & Third Law", ["Predict reaction spontaneity from dG and equilibrium constant"], prereqs=["c11b"]),
            ], page=8)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("6", "Equilibrium", 9, [
                top("Chemical Equilibrium & Le Chatelier's Principle", [
                    con("Law of Mass Action, Kp = Kc(RT)^dn & Le Chatelier Applications (Haber, Contact)", ["Analyze T, P, catalyst, inert gas shifts"], prereqs=["c11b"]),
                ], page=9),
                top("Ionic Equilibrium (pH, Buffers & Solubility Product)", [
                    con("Ostwald's Dilution Law, Arrhenius/Bronsted/Lewis Acids-Bases, pH, Buffers (Henderson) & Ksp", ["Solve pH, common ion effect, salt hydrolysis & Group II-IV qualitative Ksp problems"], prereqs=["c11b"]),
                ], page=10),
            ], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 41 marks across Units 1-6."),
            ch("7", "Redox Reactions", 10, [top("Oxidation Number & Balancing Redox Equations", [
                con("Oxidation States, Electron Transfer & Balancing via Oxidation Number / Ion-Electron Methods", ["Balance redox equations in acidic and basic media"], prereqs=["c11p"]),
            ], page=10)], marks=6, discipline="Inorganic Chemistry", weight_notes="Listed under Inorganic Chemistry (6 marks) in ISC 2028."),
            ch("8", "Organic Chemistry - Some Basic Principles and Techniques", 10, [top("IUPAC, Isomerism, Lassaigne's Test & Reaction Mechanisms", [
                con("Classification, IUPAC Nomenclature, Structural/Geometrical/Optical Isomerism", ["Identify chiral centres, racemic mixtures, meso forms"], key="c11o", prereqs=["c11a"]),
                con("Qualitative (Lassaigne) & Quantitative (Liebig, Kjeldahl, Carius) Analysis", ["Compute empirical elemental percentages"], prereqs=["c11o"]),
                con("Electronic Effects (Inductive, Electromeric, Resonance, Hyperconjugation) & SN1/SN2/E1/E2 Mechanisms", ["Compare stability of free radicals, carbocations, carbanions"], prereqs=["c11o"]),
            ], page=11)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 23 marks across Units 8-9."),
            ch("9", "Hydrocarbons", 11, [top("Alkanes, Alkenes, Alkynes & Aromatic Hydrocarbons", [
                con("Alkanes (Conformations, Wurtz, Free-Radical Halogenation), Alkenes (Markownikoff/Saytzeff/Ozonolysis) & Alkynes", ["Distinguish alkanes, alkenes, alkynes chemically"], prereqs=["c11o"]),
                con("Benzene: Resonance, Aromaticity & Electrophilic Substitution (Halogenation, Nitration, Sulphonation, Friedel-Crafts)", ["Predict o-/p-/m- directive influence"], prereqs=["c11o"]),
            ], page=11)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 23 marks across Units 8-9."),
            ch("II", "Paper II: Practical Work, Project Work & Practical File", 13, [
                top("Titrations, Qualitative Analysis, Preparations & Chromatography", [
                    con("Acid-Base Titration, Single Salt Qualitative Analysis (12 Anions, 13 Cations), Potash Alum/Mohr Salt Prep & Paper Chromatography", ["15 marks Practical exam (3 hours)"], ctype="practical", page=13),
                ], page=13, ctype="practical"),
                top("Project Work (10m) & Practical File (5m)", [
                    con("Chemistry Investigative Project & Practical File Record", ["10 marks Project + 5 marks File = 15 marks"], ctype="internal_assessment", page=14),
                ], page=14, ctype="internal_assessment"),
            ], marks=30, ctype="mixed", weight_notes="Paper II Practical (15m) + Project Work (10m) + Practical File (5m) = 30 marks."),
        ]
    else:
        chapters = [
            ch("1", "Solutions", 15, [top("Concentration, Laws & Colligative Properties", [
                con("Concentration Terms, Henry's Law, Raoult's Law (Ideal/Non-Ideal Solutions) & Azeotropes", ["Draw positive/negative deviation curves"], key="c12s"),
                con("Colligative Properties (RLVP, dTf, dTb, Osmotic Pressure), Reverse Osmosis & van't Hoff Factor", ["Calculate abnormal molar mass and degree of dissociation/association"], prereqs=["c12s"]),
            ], page=15)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 25 marks across Units 1-3."),
            ch("2", "Electrochemistry", 15, [top("Cells, Nernst Equation, Conductance, Faraday & Batteries", [
                con("Galvanic Cells, SHE, Electrochemical Series, Nernst Equation & Gibbs Energy (dG=-nFE)", ["Predict reaction feasibility and equilibrium constant"], key="c12e"),
                con("Specific/Equivalent/Molar Conductivity, Kohlrausch's Law & Faraday's Laws of Electrolysis", ["Distinguish strong vs weak electrolyte dilution graphs"], prereqs=["c12e"]),
                con("Primary/Secondary Cells (Leclanche, Mercury, Lead Storage), Fuel Cells & Corrosion", ["Explain electrochemical corrosion mechanism"], prereqs=["c12e"]),
            ], page=15)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 25 marks across Units 1-3."),
            ch("3", "Chemical Kinetics", 16, [top("Rate Law, Order/Molecularity, Half-Life & Arrhenius", [
                con("Average/Instantaneous Rate, Rate Law, Integrated Equations & Half-Life (Zero & First Order)", ["Derive first-order rate constant and half-life"], prereqs=["c12s"]),
                con("Molecularity vs Order, Collision Theory, Activation Energy & Arrhenius Equation (k = A e^-Ea/RT)", ["Extract Ea from ln k vs 1/T slope"], prereqs=["c12s"]),
            ], page=16)], discipline="Physical Chemistry", weight_notes="Physical Chemistry grouped weightage: 25 marks across Units 1-3."),
            ch("4", "d- and f-Block Elements", 17, [top("Transition Metals, KMnO4, K2Cr2O7 & Lanthanoids/Actinoids", [
                con("3d/4d/5d Trends (Oxidation States, Colour, Magnetic Moment, Alloys), KMnO4 & K2Cr2O7", ["Explain chromate-dichromate pH interconversion and oxidising reactions"], key="c12d"),
                con("Lanthanoids (Lanthanoid Contraction) & Actinoids", ["Compare oxidation states and reactivity"], prereqs=["c12d"]),
            ], page=17)], discipline="Inorganic Chemistry", weight_notes="Inorganic Chemistry grouped weightage: 14 marks across Units 4-5."),
            ch("5", "Coordination Compounds", 17, [top("Ligands, IUPAC, Isomerism, VBT & Crystal Field Theory", [
                con("Werner's Theory, Ligands, Coordination Number, IUPAC Nomenclature & Structural/Stereoisomerism", ["Contrast double salts and complex compounds"], prereqs=["c12d"]),
                con("Valence Bond Theory (Hybridisation, Spin/Geometry) & Crystal Field Theory (Octahedral/Tetrahedral Splitting)", ["Explain colour, magnetism, and biological/extraction applications"], prereqs=["c12d"]),
            ], page=18)], discipline="Inorganic Chemistry", weight_notes="Inorganic Chemistry grouped weightage: 14 marks across Units 4-5."),
            ch("6", "Haloalkanes and Haloarenes", 18, [top("Nomenclature, Reactions, SN1/SN2 & Polyhalogens", [
                con("Haloalkanes: C-X Bond, Preparation (Finkelstein/Swarts), SN1/SN2 Mechanisms & Saytzeff Elimination", ["Explain optical rotation and Grignard prep"], key="c12o"),
                con("Haloarenes (Sandmeyer/Gattermann), Electrophilic/Nucleophilic Substitution & DDT/Freons/CHCl3/CHI3", ["Examine environmental effects of polyhalogens"], prereqs=["c12o"]),
            ], page=18)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 31 marks across Units 6-10."),
            ch("7", "Alcohols, Phenols and Ethers", 19, [top("Preparations, Properties, Lucas Test & Mechanisms", [
                con("Alcohols: Classification, Hydration, Hydroboration-Oxidation, Fermentation, Dehydration Mechanism & Lucas Test", ["Distinguish 1/2/3 deg alcohols"], prereqs=["c12o"]),
                con("Phenols (Dow/Cumene Prep, Acidity, Kolbe, Reimer-Tiemann, FeCl3 Test) & Ethers (Williamson Synthesis)", ["Explain anisole electrophilic substitution"], prereqs=["c12o"]),
            ], page=19)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 31 marks across Units 6-10."),
            ch("8", "Aldehydes, Ketones and Carboxylic Acids", 20, [top("Carbonyl Compounds & Carboxylic Acids", [
                con("Aldehydes/Ketones: Rosenmund/Stephen Prep, Nucleophilic Addition, Aldol, Cannizzaro, Clemmensen & Iodoform", ["Include Benzaldehyde (Perkin, Benzoin, Etard) and chemical tests"], prereqs=["c12o"]),
                con("Carboxylic Acids: Preparation, Substituent Effects on Acidity, HVZ Reaction & Benzoic Acid Derivatives", ["Distinguish formic, acetic, and benzoic acids"], prereqs=["c12o"]),
            ], page=20)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 31 marks across Units 6-10."),
            ch("9", "Organic Compounds Containing Nitrogen", 21, [top("Amines, Aniline, Cyanides & Diazonium Salts", [
                con("Aliphatic Amines & Aniline: Gabriel Phthalimide, Hofmann Degradation, Basicity Order, Carbylamine & Hinsberg Test", ["Compare basic strength in gas vs aqueous phase"], prereqs=["c12o"]),
                con("Cyanides, Isocyanides & Benzene Diazonium Salts (Sandmeyer, Gattermann, Balz-Schiemann, Coupling)", ["Synthesize azo dyes and substituted arenes"], prereqs=["c12o"]),
            ], page=21)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 31 marks across Units 6-10."),
            ch("10", "Biomolecules", 21, [top("Carbohydrates, Proteins, Vitamins & Nucleic Acids", [
                con("Monosaccharides (Glucose/Fructose Cyclic/Open Structures), Disaccharides (Sucrose/Maltose/Lactose) & Polysaccharides", ["Contrast reducing vs non-reducing sugars"], prereqs=["c12o"]),
                con("Amino Acids (Zwitter Ion), Protein Structure (1-4 deg, Denaturation), Vitamins (A,B,C,D,E,K) & DNA/RNA", ["Compare DNA and RNA composition"], prereqs=["c12o"]),
            ], page=22)], discipline="Organic Chemistry", weight_notes="Organic Chemistry grouped weightage: 31 marks across Units 6-10."),
            ch("II", "Paper II: Practical Work, Project Work & Practical File", 22, [
                top("Redox Titration, Kinetics, Organic Tests, Electrochemistry & Qualitative Analysis", [
                    con("KMnO4 vs Mohr Salt/Oxalic Acid Titration, Rate of Reaction, Functional Groups, Carbs/Proteins, pH, Voltaic Cell & Single Salt Analysis", ["3h Practical exam (15m) with Formal Group III/H2S/Na2CO3 extract protocol"], ctype="practical", page=22),
                ], page=22, ctype="practical"),
                top("Project Work (10m) & Practical File (5m)", [
                    con("Investigative Chemistry Project & Lab Record Evaluated by Visiting Examiner", ["10 marks Project + 5 marks Practical File = 15 marks"], ctype="internal_assessment", page=24),
                ], page=24, ctype="internal_assessment"),
            ], marks=30, ctype="mixed", weight_notes="Paper II Practical (15m) + Project Work (10m) + Practical File (5m) = 30 marks."),
        ]

    build_cisce_file(
        cls=cls, canonical_subject="Chemistry", filename="chemistry.json", subject_code="862",
        examination="ISC (Indian School Certificate)",
        app_session=f"ISC {year}" + (" (Class XI Cohort, AY 2026-27)" if cls == 11 else ""),
        pub_year=pub, total_marks=100, theory_marks=70, practical_marks=15, ia_marks=15,
        assessment_components=[
            {"name": "Paper I: Theory (3 hours)", "component_type": "theory", "marks": 70, "notes": "Physical + Inorganic + Organic branch weightages sum to 70."},
            {"name": "Paper II: Practical Examination (3 hours)", "component_type": "practical", "marks": 15, "notes": "Volumetric + Rate/Organic/pH + Salt Analysis."},
            {"name": "Project Work", "component_type": "internal_assessment", "marks": 10, "notes": "Evaluated by Teacher and Visiting Examiner (in Class XII)."},
            {"name": "Practical File", "component_type": "internal_assessment", "marks": 5, "notes": "Maintained through the academic year."},
        ],
        passing_criteria="ISC elective Chemistry (862); pass mark 35%.",
        source_docs=[doc],
        subjects_spec=[{
            "slug": "chemistry", "name": "Chemistry (862)", "start_page": 4 if cls == 11 else 14, "chapters": chapters,
        }],
    )


def build_isc_cs(cls: int):
    year = 2028 if cls == 11 else 2027
    pub = "2026" if cls == 11 else "2025"
    doc = cisce_doc("isc", year, "computer-science", f"ISC {year} Computer Science (868) Syllabus", pub)
    if cls == 11:
        chapters = [
            ch("1", "System of Numeration", 6, [top("Number Systems & Conversions", [
                con("Binary, Octal, Decimal, Hexadecimal Bases & Inter-Conversions (Fractional Included)", ["Perform base arithmetic accurately"], key="cs11n"),
            ], page=6)], discipline="Computer Hardware", weight_notes="Section A Hardware: 25 marks across Units 1-3."),
            ch("2", "Encodings", 6, [top("Sign-Magnitude, 1's/2's Complement & Character Codes", [
                con("Signed Representation, BCD, ASCII, ISCII & Unicode (UTF-8)", ["Compute 2's complement subtraction"], prereqs=["cs11n"]),
            ], page=6)], discipline="Computer Hardware", weight_notes="Section A Hardware: 25 marks across Units 1-3."),
            ch("3", "Propositional Logic, Hardware Implementation & Arithmetic Operations", 6, [top("Logic Connectives, Truth Tables, Gates & Binary Adders", [
                con("Propositional Variables, Connectives (~, ^, v, =>, <=>), Tautology/Contradiction & Equivalence Laws", ["Verify logical equivalences via truth tables"], key="cs11l"),
                con("Logic Gates (NOT, AND, OR, NAND, NOR, XOR, XNOR), Half Adder, Full Adder & Full-Adder Binary Addition", ["Implement binary arithmetic circuits"], prereqs=["cs11n", "cs11l"]),
            ], page=6)], discipline="Computer Hardware", weight_notes="Section A Hardware: 25 marks across Units 1-3."),
            ch("4", "Introduction to Object Oriented Programming using Java", 7, [top("OOP Principles & Java Ecosystem", [
                con("Objects, Classes, Encapsulation, Inheritance, Polymorphism, Abstraction & Java Compilation (Bytecode/JVM)", ["Compare procedural vs object-oriented design"], key="cs11j"),
            ], page=7)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("5", "Objects", 7, [top("Objects, Constructors & Attributes/Behaviour", [
                con("Class Instantiation, Default/Parameterized Constructors & Modeling Real-World Entities", ["Implement classes with constructors"], prereqs=["cs11j"]),
            ], page=7)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("6", "Primitive Values, Wrapper Classes, Types and Casting", 7, [top("Java Primitives, Wrappers & Coercion", [
                con("byte, short, int, long, float, double, boolean, char; Wrapper Classes & Explicit/Implicit Casting", ["Convert between primitives and wrapper objects"], prereqs=["cs11j"]),
            ], page=7)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("7", "Variables and Expressions", 8, [top("Constants, Operators & Precedence", [
                con("Named Constants (final), Arithmetic/Logical/Bitwise Operators, Associativity & Assignment", ["Evaluate complex Java expressions"], prereqs=["cs11j"]),
            ], page=8)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("8", "Statements and Scope", 8, [top("Control Flow & Block Scope", [
                con("if/else/switch/ternary, for/while/do-while Loops, break/continue & Variable Visibility", ["Trace nested loops and variable lifetime"], prereqs=["cs11j"]),
            ], page=8)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("9", "Methods and Constructors", 8, [top("Method Overloading, Static Members & 'this' Operator", [
                con("Formal vs Actual Parameters (Pass by Value vs Reference), static Methods & Constructors", ["Design algorithmic methods"], prereqs=["cs11j"]),
            ], page=8)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("10", "Arrays and Strings", 8, [top("1D/2D Arrays, Searching, Sorting & String Library", [
                con("1D/2D Arrays, Linear/Binary Search, Bubble/Selection/Insertion Sort & String Methods", ["Process matrices and string manipulations"], prereqs=["cs11j"]),
            ], page=8)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("11", "Basic Input/Output and Text File Handling", 8, [top("Scanner, StringTokenizer & Character Streams", [
                con("Scanner, StringTokenizer Delimiters, IO Exceptions & FileReader/FileWriter Text Files", ["Create, read, write, append, and search text files"], prereqs=["cs11j"]),
            ], page=8)], discipline="Java Programming", weight_notes="Section B Java: 30 marks across Units 4-11."),
            ch("12", "Introduction to Python", 9, [top("Python Fundamentals, Types, Operators & Control Flow", [
                con("Python Character Set, Tokens, Mutable/Immutable Types (int, float, complex, str, list, tuple, dict, None), Operators & if/for/while", ["Write interactive and script-mode Python programs"], prereqs=["cs11j"]),
            ], page=9)], discipline="Python & Computing Ethics", weight_notes="Section C Python & Ethical Issues: 15 marks across Units 12-13."),
            ch("13", "Trends in Computing and Ethical Issues", 9, [top("AI, IoT, VR/AR, Cyber Security & Open Source", [
                con("AI, IoT, VR/AR, Cyber Security (Phishing, Spam, Privacy, Digital Arrest), IP, Copyright/Patents & FSF/GPL/BSD Licensing", ["Debate social and ethical impacts of computing"]),
            ], page=9)], discipline="Python & Computing Ethics", weight_notes="Section C Python & Ethical Issues: 15 marks across Units 12-13."),
            ch("II", "Paper II: Practical Work (Java + Python + Project)", 10, [top("Terminal Programming Exam & Continuous Lab Assignments", [
                con("3h Java Lab Exam (15m: Planning 90m + Execution 90m), 20 Lab Assignments (15 Java + 5 Python: 10m) & Project (5m)", ["Evaluated internally by school in Class XI"], ctype="practical", page=10),
            ], page=10, ctype="practical")], marks=30, ctype="practical", weight_notes="15m Terminal Java Execution + 10m Lab Assignments + 5m Project = 30 marks."),
        ]
    else:
        chapters = [
            ch("1", "Boolean Algebra", 10, [top("Propositional Logic & Boolean Simplification", [
                con("Well-Formed Formulae, Truth Tables, Equivalence Laws, Converse/Inverse/Contrapositive & Modus Ponens", ["Prove validity and satisfiability"], key="cs12b"),
                con("Boolean Postulates, De Morgan's Laws, Minterms/Maxterms, Canonical SOP/POS & 4-Variable Karnaugh Maps", ["Minimize logic functions via K-maps"], prereqs=["cs12b"]),
            ], page=10)], discipline="Section A: Hardware"),
            ch("2", "Computer Hardware", 10, [top("Logic Gates & Combinational Circuits", [
                con("Elementary Gates, NAND/NOR Universal Gate Realisation, Half/Full Adders, Encoders, Decoders & Multiplexers", ["Design switching circuits from Boolean expressions"], prereqs=["cs12b"]),
            ], page=10)], discipline="Section A: Hardware"),
            ch("3", "Implementation of Algorithms to Solve Problems", 10, [top("Algorithmic Lab Practice", [
                con("Algorithm Design, Correctness Verification, Implementation & Debugging in Java", ["Practice concurrent lab assignments"], ctype="practical", page=10),
            ], page=10)], discipline="Section B: Java"),
            ch("4", "Programming in Java (Review of Class XI)", 11, [top("Review & Higher-Order Java Problem Solving", [
                con("Consolidated Java Problem Solving Using Classes and Data Structures", ["Synthesize earlier Java constructs"], key="cs12j"),
            ], page=11)], discipline="Section B: Java"),
            ch("5", "Objects", 11, [top("Objects, Constructors & Scanner/StringTokenizer I/O", [
                con("Real-World Object Modeling, Constructors, JDK Scanner & StringTokenizer", ["Handle token streams and input exceptions"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("6", "Primitive Values, Wrapper Classes, Types and Casting", 11, [top("Primitives, Wrappers & Type Conversion", [
                con("Primitive Data Types, Wrapper Classes & User-Defined vs Automatic Casting", ["Apply coercion safely"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("7", "Variables and Expressions", 11, [top("Constants, Operators & Precedence", [
                con("final Constants, Operators, Associativity, Precedence & Assignment", ["Evaluate complex expressions"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("8", "Statements and Scope", 11, [top("Branching, Looping & Scope", [
                con("Conditional/Iterative Constructs & Lexical Variable Scope", ["Control program flow cleanly"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("9", "Methods", 11, [top("Abstraction, Static & 'this' Keyword", [
                con("Method Abstractions, Primitive vs Object Arguments, static Members & this Operator", ["Solve algebraic/numerical problems via methods"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("10", "Arrays and Strings", 11, [top("Address Calculation, Sorting & StringBuffer", [
                con("1D/2D Arrays (Row-Major & Column-Major Address Formulas), Bubble/Selection/Insertion Sort & String/StringBuffer", ["Implement linear/matrix/string algorithms"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("11", "Recursion", 11, [top("Base Case & Recursive Decomposition", [
                con("Recursive Methods (Factorial, GCD, Binary Search, Base Conversions & Tower of Hanoi)", ["Contrast recursive elegance vs iteration"], prereqs=["cs12j"]),
            ], page=11)], discipline="Section B: Java"),
            ch("12", "Inheritance, Interfaces and Polymorphism", 12, [top("OOP Reuse & Dynamic Binding", [
                con("Single Inheritance, Method Overriding, Abstract Classes, Object Class, protected Visibility & Dynamic Binding", ["Model specialization hierarchies"], prereqs=["cs12j"]),
                con("Java Interfaces vs Abstract Method Contracts", ["Implement multiple-behaviour interfaces"], prereqs=["cs12j"]),
            ], page=12)], discipline="Section C: Data Structures & OOP"),
            ch("13", "Data Structures", 12, [top("Linear & Hierarchical ADTs", [
                con("Stack, Queue, Circular Queue, Dequeue & Infix-to-Prefix/Postfix Conversion", ["Implement linear ADTs via classes and Java interfaces"], prereqs=["cs12j"]),
                con("Singly Linked List (Insert, Delete, Reverse) & Binary Trees (Pre/In/Post-Order Traversals)", ["Compute tree height, depth, level, size, degree"], prereqs=["cs12j"]),
            ], page=12)], discipline="Section C: Data Structures & OOP"),
            ch("14", "Complexity and Big O Notation", 12, [top("Asymptotic Analysis", [
                con("Best/Average/Worst Cases, Dominant Term & Big-O Analysis of Searching and Sorting Algorithms", ["Analyze input-size scaling"], prereqs=["cs12j"]),
            ], page=12)], discipline="Section C: Data Structures & OOP"),
            ch("II", "Paper II: Practical (30 Marks)", 12, [top("Planning Session (90m) + Java Execution Session (90m)", [
                con("Minimum 25 Annual Java Assignments (15m: 10 Internal + 5 Visiting Examiner) & Terminal Java Problem (15m)", ["Algorithm 3m + Code/Doc 7m + Hard Copy 2m + Output 3m"], ctype="practical", page=12),
            ], page=12, ctype="practical")], marks=30, ctype="practical", weight_notes="15m Continuous Lab File (10 Internal + 5 Visiting Examiner) + 15m Terminal Java Execution."),
        ]

    comps = (
        [
            {"name": "Paper I Theory - Section A (Hardware)", "component_type": "theory", "marks": 25, "notes": "Numeration, encodings, propositional logic, adders."},
            {"name": "Paper I Theory - Section B (Java OOP & Files)", "component_type": "theory", "marks": 30, "notes": "Java 5+ classes, arrays, strings, file handling."},
            {"name": "Paper I Theory - Section C (Python & Ethics)", "component_type": "theory", "marks": 15, "notes": "Python basics + AI/IoT/Cyber Security/Licensing."},
            {"name": "Paper II Practical (3h)", "component_type": "practical", "marks": 30, "notes": "15m Terminal Java Exam + 10m Assignments (15 Java, 5 Python) + 5m Project."},
        ] if cls == 11 else [
            {"name": "Paper I Theory (Sections A, B, C - 3h)", "component_type": "theory", "marks": 70, "notes": "Section A compulsory; Section B & C algorithmic Java/Data Structures."},
            {"name": "Paper II Practical (3h) & Continuous Work File", "component_type": "practical", "marks": 30, "notes": "15m Continuous File (10 Internal + 5 Visiting) + 15m Terminal Java Exam."},
        ]
    )

    build_cisce_file(
        cls=cls, canonical_subject="Computer Science", filename="computer-science.json", subject_code="868",
        examination="ISC (Indian School Certificate)",
        app_session=f"ISC {year}" + (" (Class XI Cohort, AY 2026-27)" if cls == 11 else ""),
        pub_year=pub, total_marks=100, theory_marks=70, practical_marks=30, ia_marks=0,
        assessment_components=comps,
        passing_criteria="ISC elective Computer Science (868); pass mark 35%.",
        source_docs=[doc],
        subjects_spec=[{
            "slug": "computer-science", "name": "Computer Science (868)", "start_page": 6 if cls == 11 else 10, "chapters": chapters,
            "extensions": {"programming_language": "Java (JDK 6+) & Python 3.13+" if cls == 11 else "Java (JDK 6+, BlueJ recommended)"},
        }],
        meta_extensions={"programming_language": "Java & Python" if cls == 11 else "Java"},
    )


def build_all():
    for cls in (9, 10):
        build_icse_english(cls)
        build_icse_maths(cls)
        build_icse_science(cls)
        build_icse_sst(cls)
    for cls in (11, 12):
        build_isc_english(cls)
        build_isc_maths(cls)
        build_isc_physics(cls)
        build_isc_chemistry(cls)
        build_isc_cs(cls)
    print("Generated 18 CISCE Secondary/Senior Secondary files.")


if __name__ == "__main__":
    build_all()
