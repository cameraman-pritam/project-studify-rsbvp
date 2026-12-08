#!/usr/bin/env python3
"""
Builds canonical Project Studify syllabus JSON files for CBSE Classes 9-12
from official CBSE 2026-27 curriculum PDFs.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common_builder import IdRegistry, make_src_doc, make_src_ref, make_weightage, save_syllabus

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def build_sec_file(
    cls: int,
    canonical_subject: str,
    subject_name: str,
    filename: str,
    subject_code: str | None,
    examination: str,
    total_marks: int,
    theory_marks: int | None,
    practical_marks: int | None,
    ia_marks: int | None,
    assessment_components: list[dict],
    source_docs: list[dict],
    chapters_spec: list[dict],
    notes: str | None = None,
    meta_extensions: dict | None = None,
    subj_extensions: dict | None = None,
    publication_year: str = "2026",
) -> dict:
    reg = IdRegistry()
    subj_slug = filename.replace(".json", "")
    syllabus_id = f"cbse-class{cls:02d}-{subj_slug}-2026-27"
    reg.used.add(syllabus_id)

    subj_id = reg.alloc(f"cbse-class{cls:02d}", subj_slug)
    subj_refs = [make_src_ref(source_docs[0], 1, "Course Structure & Syllabus", "direct")]
    if len(source_docs) > 1:
        for d in source_docs[1:]:
            subj_refs.append(make_src_ref(d, None, "Supporting Prescribed Document", "direct"))

    concept_key_to_id: dict[str, str] = {}
    chapters = []

    for ch in chapters_spec:
        ch_id = reg.alloc(subj_id, ch["name"])
        ch_doc = ch.get("doc", source_docs[0])
        ch_refs = [
            make_src_ref(
                ch_doc,
                ch.get("page"),
                ch.get("section", ch["name"]),
                ch.get("extraction_type", "direct"),
            )
        ]
        topics = []
        for top in ch["topics"]:
            top_id = reg.alloc(ch_id, top["name"])
            top_doc = top.get("doc", ch_doc)
            top_refs = [
                make_src_ref(
                    top_doc,
                    top.get("page", ch.get("page")),
                    top.get("section", ch.get("section", ch["name"])),
                    top.get("extraction_type", "direct"),
                )
            ]
            concepts = []
            for con in top["concepts"]:
                con_id = reg.alloc(top_id, con["name"])
                if "key" in con:
                    concept_key_to_id[con["key"]] = con_id
                prereqs = [
                    concept_key_to_id[k]
                    for k in con.get("prereq_keys", [])
                    if k in concept_key_to_id and concept_key_to_id[k] != con_id
                ]
                con_obj = {
                    "id": con_id,
                    "name": con["name"],
                    "component_type": con.get("component_type", top.get("component_type", ch.get("component_type", "theory"))),
                    "prerequisites": prereqs,
                    "learning_objectives": con.get("objectives", []),
                    "source_references": [
                        make_src_ref(
                            con.get("doc", top_doc),
                            con.get("page", top.get("page", ch.get("page"))),
                            con.get("section", top.get("section", ch.get("section", ch["name"]))),
                            con.get("extraction_type", "derived_from_official_text"),
                        )
                    ],
                }
                if con.get("keywords"):
                    con_obj["keywords"] = con["keywords"]
                if con.get("extensions"):
                    con_obj["extensions"] = con["extensions"]
                concepts.append(con_obj)

            top_obj = {
                "id": top_id,
                "name": top["name"],
                "component_type": top.get("component_type", ch.get("component_type", "theory")),
                "source_references": top_refs,
                "concepts": concepts,
            }
            if top.get("description"):
                top_obj["description"] = top["description"]
            if top.get("extensions"):
                top_obj["extensions"] = top["extensions"]
            topics.append(top_obj)

        imp = None
        if ch.get("marks") is not None or ch.get("periods") is not None:
            imp = make_weightage(
                ch.get("marks"),
                ch.get("total_exam_marks", theory_marks),
                status=ch.get("weightage_status", "officially_verified"),
                notes=ch.get("weightage_notes"),
                periods=ch.get("periods"),
                source_references=ch_refs,
            )

        ch_obj = {
            "id": ch_id,
            "name": ch["name"],
            "chapter_number": ch.get("chapter_number"),
            "component_type": ch.get("component_type", "theory"),
            "discipline": ch.get("discipline"),
            "description": ch.get("description"),
            "importance": imp,
            "source_references": ch_refs,
            "topics": topics,
        }
        if ch.get("extensions"):
            ch_obj["extensions"] = ch["extensions"]
        chapters.append(ch_obj)

    subj_obj = {
        "id": subj_id,
        "name": subject_name,
        "canonical_subject": canonical_subject,
        "subject_code": subject_code,
        "availability": "compulsory" if cls in (9, 10) or canonical_subject == "English" else "elective",
        "total_marks": total_marks,
        "theory_marks": theory_marks,
        "practical_marks": practical_marks,
        "internal_assessment_marks": ia_marks,
        "importance": None,
        "source_references": subj_refs,
        "chapters": chapters,
    }
    if subj_extensions:
        subj_obj["extensions"] = subj_extensions

    m_ext = {"ncf_stage": "Secondary Stage"}
    if meta_extensions:
        m_ext.update(meta_extensions)

    data = {
        "schema_version": "1.0.0",
        "metadata": {
            "syllabus_id": syllabus_id,
            "board": "CBSE",
            "board_full_name": "Central Board of Secondary Education",
            "board_family": "CBSE",
            "curriculum_authority": "CBSE",
            "class": cls,
            "academic_year": "2026-27",
            "applicable_examination_session": "2026-27" if cls in (9, 11) else "2027",
            "publication_year": publication_year,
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
                "passing_criteria": "33% aggregate/component criteria as per CBSE Secondary/Senior Secondary Examination Bye-Laws.",
                "notes": None,
            },
            "retrieval_date": "2026-12-07",
            "source_documents": source_docs,
            "notes": notes,
            "extensions": m_ext,
        },
        "subjects": [subj_obj],
    }
    out_path = os.path.join(ROOT, "CBSE", f"class-{cls:02d}", filename)
    save_syllabus(out_path, data)
    return data


def ch_block(
    num: str | None,
    name: str,
    page: int,
    topics: list[dict],
    marks: float | None = None,
    periods: int | None = None,
    comp_type: str = "theory",
    discipline: str | None = None,
    doc: dict | None = None,
    extensions: dict | None = None,
    description: str | None = None,
    total_exam_marks: float | None = None,
) -> dict:
    d = {
        "chapter_number": num,
        "name": name,
        "page": page,
        "section": name,
        "topics": topics,
        "marks": marks,
        "periods": periods,
        "component_type": comp_type,
        "discipline": discipline,
        "description": description,
    }
    if total_exam_marks is not None:
        d["total_exam_marks"] = total_exam_marks
    if doc is not None:
        d["doc"] = doc
    if extensions is not None:
        d["extensions"] = extensions
    return d


def top_block(
    name: str,
    concepts: list[tuple],
    page: int | None = None,
    comp_type: str = "theory",
    doc: dict | None = None,
    extensions: dict | None = None,
) -> dict:
    c_list = []
    for item in concepts:
        if len(item) == 2:
            cname, objs = item
            key, pkeys, ctype = None, [], comp_type
        elif len(item) == 3:
            cname, objs, ctype = item
            key, pkeys = None, []
        elif len(item) == 4:
            cname, key, pkeys, objs = item
            ctype = comp_type
        else:
            cname, key, pkeys, objs, ctype = item
        c = {
            "name": cname,
            "objectives": objs,
            "component_type": ctype,
        }
        if key:
            c["key"] = key
        if pkeys:
            c["prereq_keys"] = pkeys
        if doc is not None:
            c["doc"] = doc
        c_list.append(c)
    d = {
        "name": name,
        "component_type": comp_type,
        "concepts": c_list,
    }
    if page is not None:
        d["page"] = page
    if doc is not None:
        d["doc"] = doc
    if extensions is not None:
        d["extensions"] = extensions
    return d


# ==============================================================================
# CLASS 9
# ==============================================================================
def build_class_09():
    # --- English Class 9 ---
    d_eng9 = make_src_doc(
        "cbse-class09-english-2026-27",
        "CBSE Secondary Curriculum — English Class IX (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/English_LL_SecP1IX_2026-27.pdf",
        "syllabus/sources/CBSE/class-09-english-ll-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    d_kaveri = make_src_doc(
        "ncert-class09-english-kaveri-2026-27",
        "Kaveri — Textbook of English for Grade 9 (NCERT)",
        "https://ncert.nic.in/textbook/pdf/iebe1ps.pdf",
        "syllabus/sources/CBSE/ncert-class09-english-kaveri-prelims.pdf",
        "2026-27", "NCERT / CBSE", "official_textbook", "2026",
    )
    kaveri_units = [
        ("Unit 1: How I Taught My Grandmother to Read / Bharat Our Land", "How I Taught My Grandmother to Read", "Bharat Our Land"),
        ("Unit 2: The Pot Maker / Gifts of Grace", "The Pot Maker", "Gifts of Grace: Honouring Our Vocations"),
        ("Unit 3: Winds of Change / Canvas of Soil", "Winds of Change", "Canvas of Soil"),
        ("Unit 4: Vitamin-M / I Cannot Remember My Mother", "Vitamin-M", "I Cannot Remember My Mother"),
        ("Unit 5: The World of Limitless Possibilities / Nine Gold Medals", "The World of Limitless Possibilities", "Nine Gold Medals"),
        ("Unit 6: Twin Melodies / A Friend Found in Music", "Twin Melodies", "A Friend Found in Music"),
        ("Unit 7: Carrier of Words / Words", "Carrier of Words", "Words"),
        ("Unit 8: Follow That Dream / Believe in Yourself", "Follow That Dream", "Believe in Yourself"),
    ]
    lit_topics = []
    for uname, prose, poem in kaveri_units:
        lit_topics.append(top_block(uname, [
            (f"Prose/Drama/Article: {prose}", ["Read, comprehend, and critically analyse theme, character, and context."]),
            (f"Poetry: {poem}", ["Interpret poetic imagery, literary devices, tone, and central idea."]),
        ], page=17, comp_type="literature", doc=d_kaveri))

    build_sec_file(
        9, "English", "English Language (Kaveri — R1 & R2)", "english.json", None,
        "Secondary Stage Phase I Annual Examination (Class IX)",
        100, 80, None, 20,
        [
            {"name": "Section A: Reading Skills", "component_type": "reading", "marks": 20},
            {"name": "Section B: Grammar (10) & Writing Skills (20)", "component_type": "writing", "marks": 30},
            {"name": "Section C: Language through Literature", "component_type": "literature", "marks": 30},
            {"name": "Internal Assessment (Periodic Tests 5, Multiple Assessment 5, Portfolio 5, Subject Enrichment ALS/IKS 5)", "component_type": "internal_assessment", "marks": 20},
        ],
        [d_eng9, d_kaveri],
        [
            ch_block("Section A", "Reading Skills", 12, [
                top_block("Unseen Passages Comprehension", [
                    ("Descriptive / Discursive / Literary Unseen Passage (400-450 words)", ["Identify main ideas, infer meanings, evaluate author's tone and vocabulary."]),
                    ("Case-Based Factual Passage with Visual/Statistical Inputs (200-250 words)", ["Interpret charts/tables, distinguish facts vs opinions, and draw conclusions."]),
                ], comp_type="reading"),
            ], marks=20, comp_type="reading", discipline="Reading"),
            ch_block("Section B", "Writing Skills and Grammar", 13, [
                top_block("Grammar and Structures", [
                    ("Sequence of Tenses", "e9_tense", [], ["Use sequence of tenses accurately across contexts."]),
                    ("Modal Auxiliaries", None, ["e9_tense"], ["Express ability, obligation, permission, possibility, and advice."]),
                    ("Reported Speech (Statements, Questions, Commands, Requests)", None, ["e9_tense"], ["Transform direct speech into reported speech in extended texts."]),
                    ("Conditional Clauses (Type 1)", None, ["e9_tense"], ["Construct Type 1 conditional sentences for real possibilities."]),
                    ("Subject-Verb Concord and Determiners", None, [], ["Apply subject-verb agreement and determiners precisely."]),
                    ("Clauses (Noun Clause and Relative Clause)", None, ["e9_tense"], ["Combine and construct complex sentences using noun and relative clauses."]),
                    ("Editing/Omitting, Sentence Rearrangement, and Transformation", None, ["e9_tense"], ["Apply grammar rules in editing, gap-filling, and transformation tasks."]),
                ], comp_type="grammar"),
                top_block("Writing Skills", [
                    ("Short Writing: Notice, Informal Invitation, and Poster (up to 50 words)", ["Draft concise notices, invitations, and posters for real-life situations."]),
                    ("Formal Correspondence: Letter to the Editor and Formal Email (120-150 words)", ["Present structured viewpoints and suggestions in formal correspondence."]),
                    ("Factual Description, Speech, and Magazine Article (120-150 words)", ["Compose factual descriptions, speeches, and articles from verbal/visual cues."]),
                    ("Descriptive and Narrative Essay (150-250 words)", ["Write well-structured descriptive and narrative essays with coherence."]),
                ], comp_type="writing"),
            ], marks=30, comp_type="mixed", discipline="Writing & Grammar"),
            ch_block("Section C", "Language through Literature (Kaveri)", 12, lit_topics, marks=30, comp_type="literature", discipline="Literature"),
            ch_block("Section D", "Internal Assessment & Oral Skills (Listening & Speaking)", 14, [
                top_block("ALS, Portfolio, and Subject Enrichment", [
                    ("Assessment of Listening and Speaking Skills (ALS / Art / IKS / Tech Integrated)", None, [], ["Demonstrate oral fluency, active listening, debate, and presentation skills."], "internal_assessment"),
                    ("Periodic Pen-and-Paper Tests, Multiple Assessment, and Portfolio", None, [], ["Maintain reflective writing samples, quizzes, and classwork portfolios."], "internal_assessment"),
                ], comp_type="internal_assessment"),
            ], marks=None, comp_type="internal_assessment", discipline="Internal Assessment"),
        ],
        notes="Class IX 2026-27 English follows the NCF-SE 2023 R1/R2 common framework and prescribes NCERT 'Kaveri' textbook. Section-wise marks (20+30+30=80) apply to the written exam; Internal Assessment (20 marks) is separate.",
        meta_extensions={"ncert_textbooks": ["Kaveri: Textbook of English for Grade 9 (NCERT)"]},
    )

    # --- Mathematics Class 9 ---
    d_m9 = make_src_doc(
        "cbse-class09-mathematics-2026-27",
        "CBSE Secondary Curriculum — Mathematics Class IX (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1IX_2026-27.pdf",
        "syllabus/sources/CBSE/class-09-mathematics-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        9, "Mathematics", "Mathematics (Class IX NCF-SE 2023)", "mathematics.json", None,
        "Secondary Stage Phase I Annual Examination (Class IX)",
        100, 80, None, 20,
        [
            {"name": "Annual Written Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Pen-Paper Test & Multiple Assessment (5+5)", "component_type": "internal_assessment", "marks": 10},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
            {"name": "Lab Practical (NCERT Lab Manual activities)", "component_type": "practical", "marks": 5},
        ],
        [d_m9],
        [
            ch_block("Unit I", "Number System", 4, [
                top_block("Number System", [
                    ("Rational Numbers, Number Line Representation, and Density", "m9_rat", [], ["Represent rational numbers on number line and prove density."]),
                    ("Decimal Representation of Rational Numbers", None, ["m9_rat"], ["Generate terminating and non-terminating recurring decimal expansions."]),
                    ("Irrational Numbers and Proofs of Irrationality of sqrt(2) and sqrt(3)", None, ["m9_rat"], ["Prove irrationality of sqrt(2) and sqrt(3) by contradiction."]),
                    ("The Square Root Spiral", None, ["m9_rat"], ["Construct geometric square root spiral."]),
                ], page=4),
            ], marks=7, periods=12, discipline="Number System"),
            ch_block("Unit II", "Algebra", 5, [
                top_block("Introduction to Polynomials", [
                    ("Algebraic Expressions, Definition, and Degree of a Polynomial", "m9_poly", [], ["Identify degree, terms, and coefficients of polynomials."]),
                    ("Linear Polynomials, Linear Patterns, Growth and Decay", "m9_linp", ["m9_poly"], ["Model linear growth and decay using linear expressions."]),
                    ("Visualising Linear Relationships: Slope and y-Intercept (y = ax + b)", None, ["m9_linp"], ["Graph linear equations and identify slope and y-intercept."]),
                ], page=5),
                top_block("Sequences and Progressions", [
                    ("Explicit and Recursive Rules of Sequences", "m9_seq", [], ["Determine explicit and recursive rules for number sequences."]),
                    ("Arithmetic Progressions (AP): nth Term and Sum of First n Natural Numbers", None, ["m9_seq"], ["Compute nth term of AP and visualise AP graphically."]),
                    ("Geometric Progressions (GP), Fractals, and Tower of Hanoi", None, ["m9_seq"], ["Identify GPs, find nth term, analyse fractals, and solve Tower of Hanoi."]),
                ], page=5),
                top_block("Exploring Algebraic Identities", [
                    ("Algebraic Identities and Geometric Models", "m9_id", ["m9_poly"], ["Visualise and apply algebraic identities geometrically."]),
                    ("Factorisation of Quadratic Expressions (Algebra Tiles & Algebraic) and Rational Simplification", None, ["m9_id"], ["Factorise quadratics and simplify rational expressions."]),
                ], page=6),
                top_block("Linear Equations in Two Variables", [
                    ("Linear Equations in Two Variables and Slope-Intercept Form", None, ["m9_linp"], ["Represent linear equations graphically and in slope-intercept form."]),
                    ("Pair of Linear Equations: Graphical Method, Consistency/Inconsistency, Substitution, and Elimination", None, ["m9_linp"], ["Solve pairs of linear equations graphically and algebraically."]),
                ], page=6),
            ], marks=20, periods=66, discipline="Algebra"),
            ch_block("Unit III", "Coordinate Geometry", 7, [
                top_block("Coordinate Geometry", [
                    ("2-D Cartesian Coordinate System", "m9_coord", ["m9_rat"], ["Plot and locate points in the 2-D Cartesian plane."]),
                    ("Distance Formula and Midpoint Formula in 2-D Plane", None, ["m9_coord"], ["Compute distances, midpoints, collinearity, and right-angle checks."]),
                ], page=7),
            ], marks=4, periods=6, discipline="Coordinate Geometry"),
            ch_block("Unit IV", "Geometry", 7, [
                top_block("Introduction to Euclid's Geometry: Axioms and Postulates", [
                    ("History of Geometry and Baudhayana's Sulbasutras Square Construction", None, [], ["Describe ancient geometric traditions and Sulbasutra square construction."]),
                    ("Euclid's Definitions, Axioms, and Five Postulates", "m9_euc", [], ["Understand axiomatic proofs and Euclid's five postulates."]),
                ], page=7),
                top_block("Lines and Angles", [
                    ("Rays, Angle Types, Linear Pair Theorem, and Vertically Opposite Angles", "m9_ang", ["m9_euc"], ["Apply linear pair theorem and prove vertically opposite angles equal."]),
                    ("Parallel Lines, Transversals, and Triangle Angle Constraints", None, ["m9_ang"], ["Prove parallel line angle theorems and transitivity of parallelism."]),
                ], page=7),
                top_block("Triangles: Congruence Theorems", [
                    ("Triangle Rigidity, Propositions and Converses", None, ["m9_ang"], ["Distinguish propositions and false converses via counterexamples."]),
                    ("Congruence Criteria (SAS, SSS, ASA, AAS, RHS) and Isosceles Triangle Theorems", "m9_tri", ["m9_ang"], ["Prove triangle congruence and why SSA fails in general."]),
                ], page=8),
                top_block("4-gons (Quadrilaterals)", [
                    ("Properties and Characterisations of Parallelograms", None, ["m9_tri"], ["Prove parallelogram properties and central symmetry."]),
                    ("Midpoint Theorem, Converse, and Concurrency of Medians (2:1)", None, ["m9_tri"], ["Prove midpoint theorem and median concurrency in ratio 2:1."]),
                ], page=9),
                top_block("Circles", [
                    ("Circle Terminology, Circumcircle, and Chord Theorems", "m9_circ", ["m9_tri"], ["Prove equal chords, perpendicular bisector, and distance-from-centre theorems."]),
                    ("Angles Subtended by Arcs and Cyclic Quadrilaterals", None, ["m9_circ"], ["Prove central angle theorem, angle in semicircle = 90 deg, and cyclic quadrilateral property."]),
                ], page=9),
            ], marks=25, periods=69, discipline="Geometry"),
            ch_block("Unit V", "Mensuration", 10, [
                top_block("Area and Perimeter", [
                    ("Perimeter of Shapes, Pi (Irrationality & History), and Arc Length", None, ["m9_circ", "m9_rat"], ["Compute circumference and arc length; understand historical approximations of pi."]),
                    ("Area of Rectangles, Parallelograms, Triangles, Heron's & Brahmagupta's Formulas", None, ["m9_tri"], ["Compute areas using Heron's formula, Brahmagupta's cyclic 4-gon formula, and Sulbasutra squaring."]),
                    ("Area of Circle and Sector", None, ["m9_circ"], ["Compute areas of circles, sectors, and segments."]),
                ], page=10),
                top_block("Surface Area and Volume", [
                    ("Surface Areas and Volumes of Cuboids, Cubes, Cylinders, Pyramids, Cones, and Spheres", None, ["m9_circ"], ["Calculate surface areas and volumes of 3-D solids including spheres, hemispheres, and cones."]),
                ], page=11),
            ], marks=14, periods=27, discipline="Mensuration"),
            ch_block("Unit VI", "Statistics and Probability", 12, [
                top_block("Statistics", [
                    ("Graphical Representation (Stacked Bar Graphs) and Measures of Central Tendency", None, [], ["Organise data, interpret stacked bar graphs, and compute weighted averages, mean, median, mode."]),
                ], page=12),
                top_block("Introduction to Probability", [
                    ("Randomness, Probability Scale, and Empirical Probability", "m9_prob", [], ["Estimate empirical probability from experiments and data."]),
                    ("Theoretical Probability, Sample Space, Tree Diagrams, and Tables", None, ["m9_prob"], ["Compute theoretical probabilities using sample spaces, tables, and tree diagrams."]),
                ], page=12),
            ], marks=10, periods=24, discipline="Statistics and Probability"),
            ch_block("Internal Assessment", "Mathematics Laboratory Practicals and Activities", 13, [
                top_block("Lab Practicals and Portfolio", [
                    ("Prescribed Mathematics Laboratory Activities (5 Marks)", None, [], ["Perform prescribed secondary-stage math lab activities from NCERT manual."], "practical"),
                ], page=13, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        notes="CBSE also offers an optional 'Mathematics at Advanced Level (Class IX, 2026-27)' (MathsAd_SecP1_2026-27.pdf) alongside this mandatory common syllabus.",
        meta_extensions={"optional_advanced_track_available": True, "optional_advanced_source": "syllabus/sources/CBSE/class-09-mathematics-adv-2026-27.pdf"},
    )

    # --- Science Class 9 ---
    d_s9 = make_src_doc(
        "cbse-class09-science-2026-27",
        "CBSE Secondary Curriculum — Science Code 086 Class IX (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Science_SecP1IX_2026-27_RM.pdf",
        "syllabus/sources/CBSE/class-09-science-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        9, "Science", "Science", "science.json", "086",
        "Secondary Stage Phase I Annual Examination (Class IX)",
        100, 80, None, 20,
        [
            {"name": "Annual Written Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Periodic Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Multiple Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
            {"name": "Subject Enrichment (Practical Work)", "component_type": "practical", "marks": 5},
        ],
        [d_s9],
        [
            ch_block("Unit I", "World of Living", 4, [
                top_block("Cell (12 Periods)", [
                    ("Discovery of Cell, Plant/Animal, Prokaryotic/Eukaryotic Cells", "s9_cell", [], ["Differentiate plant/animal and prokaryotic/eukaryotic cells."]),
                    ("Cell Organelles and Membrane Permeability (Diffusion & Osmosis)", None, ["s9_cell"], ["Explain organelle functions, semi-permeability, osmosis, and mitosis/meiosis overview."]),
                ], page=4),
                top_block("Tissues (13 Periods)", [
                    ("Plant Tissues: Meristematic and Permanent (Simple & Complex)", None, ["s9_cell"], ["Differentiate meristematic, parenchyma, collenchyma, sclerenchyma, xylem, and phloem."]),
                    ("Animal Tissues and Elementary Musculoskeletal System", None, ["s9_cell"], ["Classify epithelial, connective, muscular, and nervous tissues and care of musculoskeletal system."]),
                ], page=5),
                top_block("Reproduction (13 Periods)", [
                    ("Asexual Reproduction and Sexual Reproduction in Flowering Plants", None, ["s9_cell"], ["Compare asexual modes, pollination, fertilisation, and seed dispersal."]),
                    ("Human Reproductive Systems, Gametes, Menstrual Cycle, and Reproductive Health", None, ["s9_cell"], ["Describe human reproductive systems, fertilisation, and birth control importance."]),
                ], page=6),
                top_block("Diversity (12 Periods)", [
                    ("Five Kingdom Classification, Major Plant/Animal Divisions, Binomial Nomenclature, Viruses", None, ["s9_cell"], ["Classify organisms into five kingdoms and apply binomial nomenclature."]),
                ], page=7),
            ], marks=27, periods=50, discipline="Biology"),
            ch_block("Unit II", "Matter - Its Nature and Behaviour", 8, [
                top_block("Exploring Mixtures and their Separation (12 Periods)", [
                    ("Homogeneous/Heterogeneous Mixtures, Solutions, Suspensions, Colloids, Concentration", "s9_mix", [], ["Classify mixtures and compute mass/mass, mass/volume, volume/volume percentages."]),
                    ("Separation Techniques: Crystallisation, Distillation, Paper Chromatography, Sublimation, Centrifugation, Coagulation", None, ["s9_mix"], ["Demonstrate and explain physical separation principles."]),
                ], page=8),
                top_block("Structure of an Atom (14 Periods)", [
                    ("Subatomic Particles and Atomic Models (Thomson, Rutherford, Bohr)", "s9_atom", [], ["Compare Thomson, Rutherford, and Bohr models and electron shell distributions (up to 18 elements)."]),
                    ("Valency, Atomic Number, Mass Number, Isotopes, and Isobars", None, ["s9_atom"], ["Compute protons/neutrons/electrons and classify isotopes and isobars."]),
                ], page=9),
                top_block("Atoms and Molecules (14 Periods)", [
                    ("Laws of Chemical Combination and Dalton's Atomic Theory", None, ["s9_atom"], ["Apply laws of conservation of mass and constant proportions."]),
                    ("Molecules, Ions, Chemical Formulae, Molecular Mass, and Formula Unit Mass", None, ["s9_atom"], ["Write chemical formulae using valency and compute molecular/formula unit masses."]),
                ], page=11),
            ], marks=25, periods=40, discipline="Chemistry"),
            ch_block("Unit III", "Motion, Force, Work and Sound", 14, [
                top_block("Motion (13 Periods)", [
                    ("Displacement, Velocity, Acceleration, and Position/Velocity-Time Graphs", "s9_mot", [], ["Plot and interpret position-time and velocity-time graphs."]),
                    ("Graphical Derivation of Kinematic Equations and Uniform Circular Motion", None, ["s9_mot"], ["Derive kinematic equations graphically and compute uniform circular motion speed."]),
                ], page=14),
                top_block("Force and Laws of Motion (13 Periods)", [
                    ("Balanced/Unbalanced Forces, Friction, and Newton's Three Laws of Motion", None, ["s9_mot"], ["Explain inertia, F=ma, action-reaction, and everyday applications."]),
                ], page=15),
                top_block("Work, Energy and Simple Machines (13 Periods)", [
                    ("Work Done, Kinetic & Potential Energy, Work-Energy Theorem, Conservation of Energy, Power", None, ["s9_mot"], ["Derive KE/PE expressions and apply energy conservation."]),
                    ("Simple Machines and Mechanical Advantage (Pulley, Inclined Plane, Lever)", None, ["s9_mot"], ["Calculate mechanical advantage of simple machines."]),
                ], page=16),
                top_block("Sound (11 Periods)", [
                    ("Production, Longitudinal Wave Propagation, Wave Characteristics, and Speed of Sound", "s9_snd", [], ["Relate wavelength, frequency, time period, amplitude, and wave speed."]),
                    ("Human Perception (Pitch, Loudness) and Reflection (Echo, Reverberation, Echolocation)", None, ["s9_snd"], ["Apply reflection of sound to echoes, reverberation, and echolocation."]),
                ], page=17),
            ], marks=23, periods=50, discipline="Physics"),
            ch_block("Unit IV", "Earth as a System", 13, [
                top_block("Earth as a System: Energy, Matter & Life (12 Periods)", [
                    ("Interconnected Spheres, Solar Radiation, Differential Heating, and Winds", None, [], ["Explain Earth's spheres, electromagnetic radiation, and differential heating driving winds."]),
                    ("Biogeochemical Cycles (Water, Carbon, Nitrogen, Oxygen) and Human Impact", None, [], ["Trace matter and energy cycling across abiotic and biotic systems."]),
                ], page=13),
            ], marks=5, periods=12, discipline="Earth Science"),
            ch_block("Practicals", "Prescribed Laboratory Experiments (13 Experiments)", 19, [
                top_block("Chemistry, Biology, and Physics Practicals", [
                    ("Chemistry Practicals: Solutions/Suspensions/Colloids (Exp 1), Mixture Separation (Exp 2), Conservation of Mass (Exp 3)", None, ["s9_mix"], ["Perform laboratory verification of mixture properties, separation, and mass conservation."], "practical"),
                    ("Biology Practicals: Onion/Cheek Cell Mounts (Exp 4), Plant/Animal Tissues (Exp 5), Yeast/Hydra/Mold (Exp 6), Flower Parts (Exp 7), Specimens (Exp 8)", None, ["s9_cell"], ["Prepare microscope mounts and identify specimens."], "practical"),
                    ("Physics Practicals: Energy Conservation Pendulum (Exp 9), Pulse Speed on String/Slinky (Exp 10), Lever MA (Exp 11), Newton's 2nd Law (Exp 12), Motion Graphs on Inclined Plane (Exp 13)", None, ["s9_mot"], ["Conduct quantitative physics mechanics and wave experiments."], "practical"),
                ], page=19, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        notes="CBSE also offers an optional 'Science at Advanced Level (Class IX, 2026-27)' (ScienceAd_SecP1_2026-27.pdf) alongside this common syllabus.",
        meta_extensions={"optional_advanced_track_available": True, "optional_advanced_source": "syllabus/sources/CBSE/class-09-science-adv-2026-27.pdf"},
    )

    # --- Social Science Class 9 ---
    d_ss9 = make_src_doc(
        "cbse-class09-social-science-2026-27",
        "CBSE Secondary Curriculum — Social Science Code 087 Class IX (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/SocialScience_SecP1IX_2026-27.pdf",
        "syllabus/sources/CBSE/class-09-social-science-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    p1_themes = [
        ("Theme 1: Understanding Social Science", 8, 4, "General", ["Meaning, scope, and relevance of Social Science from an Indian perspective"]),
        ("Theme 2: Shaping of the Earth's Surface", 8, 8, "Geography", ["Plate tectonics, Earth's interior, weathering, erosion, agents of gradation, and landforms/disasters (earthquakes, landslides, GLOF)"]),
        ("Theme 3: Atmosphere and Climate", 8, 7, "Geography", ["Atmospheric layers, weather/climate elements, Indian monsoons, climate change, floods, carbon footprint"]),
        ("Theme 4: Early Humans and Beginning of Civilisation", 9, 9, "History", ["Palaeolithic, Mesolithic, Neolithic revolutions, Harappan, Mesopotamian, Egyptian, and Chinese civilisations"]),
        ("Theme 5: State and Society (upto 1000 CE)", 9, 9, "History", ["Vedic Age polity/society, early empire administration, educational heritage, guilds, and trade routes"]),
        ("Theme 6: Democracy", 10, 9, "Political Science", ["Meaning/types of democracy, roots in India, challenges, parliamentary vs presidential systems"]),
        ("Theme 7: Elections", 10, 9, "Political Science", ["Electoral systems, Delimitation Commission, Election Commission of India, Representation of People Acts, Party System, Anti-Defection Law"]),
        ("Theme 8: Building Blocks in Economics", 10, 7, "Economics", ["Scarcity, opportunity cost, three central economic problems, market vs centrally planned vs mixed systems, welfare economy"]),
        ("Theme 9: The Price Puzzle: What Drives the Market", 11, 8, "Economics", ["Laws of demand and supply, equilibrium, price ceilings, market failures (externalities, info asymmetry, public goods)"]),
    ]
    p2_themes = [
        ("Theme 1: Oceans and Life", 11, 7, "Geography", ["Ocean relief, waves/tides/currents, marine resources, cyclones/tsunamis early warning, international maritime rules"]),
        ("Theme 2: Life on Earth", 12, 7, "Geography", ["World biomes, biosphere reserves in India, forest/wildlife conservation, ecotourism, forest fire prevention"]),
        ("Theme 3: Resistance and Resilience (1000 CE - 1700 CE)", 12, 9, "History", ["Sovereignty and alliances, art and architecture, Bhakti tradition, forts and fortifications, Indian economy"]),
        ("Theme 4: India and the World-I (1900 BCE - 1200 CE)", 12, 8, "History", ["Trade with Mesopotamia, Greece, Rome, China, SE Asia; cultural connections and Indian Knowledge Systems"]),
        ("Theme 5: Authority", 13, 10, "Political Science", ["Roots of authority in Kautilya and Shukraniti (danda, nyaya, bala), constitutional justice/security, citizen role"]),
        ("Theme 6: From Ideas to Startups", 13, 8, "Economics", ["Entrepreneurship, creative destruction, India's startup ecosystem, Make in India, MSMEs, business plans, basic accounting"]),
        ("Theme 7: Smart Ways to Manage Your Finances", 14, 6, "Economics", ["Personal financial management, inflation, simple vs compound interest, budgeting, savings/investments, insurance, income tax"]),
    ]
    ss9_chapters = []
    for idx, (tname, pg, hrs, disc, bullets) in enumerate(p1_themes, 1):
        ss9_chapters.append(ch_block(f"Part 1 - Theme {idx}", tname, pg, [
            top_block(tname.split(": ", 1)[1], [(b, [f"Master concepts and competencies for {tname}."]) for b in bullets], page=pg)
        ], marks=None, periods=hrs, discipline=disc))
    for idx, (tname, pg, hrs, disc, bullets) in enumerate(p2_themes, 1):
        ss9_chapters.append(ch_block(f"Part 2 - Theme {idx}", tname, pg, [
            top_block(tname.split(": ", 1)[1], [(b, [f"Master concepts and competencies for {tname}."]) for b in bullets], page=pg)
        ], marks=None, periods=hrs, discipline=disc))
    ss9_chapters.append(ch_block("Internal Assessment", "Internal Assessment & Interdisciplinary Project", 14, [
        top_block("Periodic, Multiple, Subject Enrichment & Portfolio", [
            ("Periodic Pen-Paper Test (5), Multiple Assessment & IDP (5), Subject Enrichment Project (5), Portfolio (5)", None, [], ["Complete field reports, interdisciplinary projects, and portfolios."], "internal_assessment")
        ], page=14, comp_type="internal_assessment")
    ], marks=None, comp_type="internal_assessment", discipline="Internal Assessment"))

    build_sec_file(
        9, "Social Science", "Social Science", "social-science.json", "087",
        "Secondary Stage Phase I Annual Examination (Class IX)",
        100, 80, None, 20,
        [
            {"name": "Annual Written Theory Examination", "component_type": "theory", "marks": 80, "notes": "Theme-wise mark split pending CBSE course structure circular (p.14)."},
            {"name": "Periodic Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Multiple Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Subject Enrichment Activity (Interdisciplinary Project)", "component_type": "project", "marks": 5},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
        ],
        [d_ss9],
        ss9_chapters,
        notes="Class IX 2026-27 Social Science follows the NCF-SE 2023 Part 1 & Part 2 thematic syllabus; instructional hours are converted to curriculum_emphasis.periods while theme-wise exam marks are null per PDF p.14 ('Course Structure will be provided shortly').",
        meta_extensions={"ncert_textbooks": ["Social Science - Part 1 (NCERT)", "Social Science - Part 2 (NCERT)"]},
    )


# ==============================================================================
# CLASS 10
# ==============================================================================
def build_class_10():
    # --- English Class 10 ---
    d_eng10 = make_src_doc(
        "cbse-class10-english-ll-2026-27",
        "CBSE Secondary Curriculum — English Language and Literature Code 184 Class X (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/English_LL_SecP1_2026-27.pdf",
        "syllabus/sources/CBSE/class-10-english-ll-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    ff_prose = [
        "A Letter to God", "Nelson Mandela - Long Walk to Freedom", "Stories About Flying",
        "From the Diary of Anne Frank", "Glimpses of India", "Mijbil the Otter",
        "Madam Rides the Bus", "The Sermon at Benares", "The Proposal (Play)",
    ]
    ff_poems = [
        "Dust of Snow", "Fire and Ice", "A Tiger in the Zoo", "How to Tell Wild Animals",
        "The Ball Poem", "Amanda!", "The Trees", "Fog",
        "The Tale of Custard the Dragon", "For Anne Gregory",
    ]
    fp_stories = [
        "A Triumph of Surgery", "The Thief's Story", "The Midnight Visitor",
        "A Question of Trust", "Footprints Without Feet", "The Making of a Scientist",
        "The Necklace", "Bholi", "The Book that Saved the Earth",
    ]
    build_sec_file(
        10, "English", "English Language and Literature", "english.json", "184",
        "All India Secondary School Examination (AISSE)",
        100, 80, None, 20,
        [
            {"name": "Section A: Reading Skills", "component_type": "reading", "marks": 20},
            {"name": "Section B: Writing Skills (10) & Grammar (10)", "component_type": "writing", "marks": 20},
            {"name": "Section C: Language through Literature", "component_type": "literature", "marks": 40},
            {"name": "Internal Assessment (incl. ALS 5 marks)", "component_type": "internal_assessment", "marks": 20},
        ],
        [d_eng10],
        [
            ch_block("Section A", "Reading Skills", 2, [
                top_block("Unseen Reading Comprehension", [
                    ("Discursive Passage (400-450 words, 10 marks)", ["Analyse, infer, interpret, and evaluate vocabulary in discursive texts."]),
                    ("Case-Based Factual Passage with Visual Inputs (200-250 words, 10 marks)", ["Interpret statistical data, charts, and factual cues."]),
                ], comp_type="reading"),
            ], marks=20, comp_type="reading", discipline="Reading"),
            ch_block("Section B", "Writing Skills and Grammar", 2, [
                top_block("Grammar (10 Marks)", [
                    ("Determiners, Tenses, Modals, and Subject-Verb Concord", "e10_gram", [], ["Apply accurate grammatical forms in gap filling and editing tasks."]),
                    ("Reported Speech (Commands, Requests, Statements, Questions)", None, ["e10_gram"], ["Transform direct and indirect speech accurately in context."]),
                ], page=2, comp_type="grammar"),
                top_block("Writing Skills (10 Marks)", [
                    ("Formal Letter Based on Given Situation (100-120 words, 5 marks)", ["Compose formal letters with appropriate format, tone, and clarity."]),
                    ("Analytical Paragraph on Map/Chart/Graph/Cue (100-120 words, 5 marks)", ["Synthesise and interpret quantitative or visual cues into an analytical paragraph."]),
                ], page=3, comp_type="writing"),
            ], marks=20, comp_type="mixed", discipline="Writing & Grammar"),
            ch_block("Section C", "Language through Literature", 4, [
                top_block("First Flight — Prose (9 Chapters)", [(t, [f"Analyse theme, plot, character, and literary expression in '{t}'."]) for t in ff_prose], page=4, comp_type="literature"),
                top_block("First Flight — Poems (10 Poems)", [(t, [f"Interpret central theme, poetic devices, and imagery in '{t}'."]) for t in ff_poems], page=4, comp_type="literature"),
                top_block("Footprints Without Feet — Supplementary Reader (9 Chapters)", [(t, [f"Evaluate plot, character sketches, and extrapolative themes in '{t}'."]) for t in fp_stories], page=4, comp_type="literature"),
                top_block("Words and Expressions - II Workbook (Units 1-4 and 7-11)", [("Integrated Grammar, Reading & Writing Practice (Units 1-4, 7-11)", ["Reinforce comprehension, vocabulary, and writing tasks aligned with First Flight."])], page=4, comp_type="activity"),
            ], marks=40, comp_type="literature", discipline="Literature"),
            ch_block("Internal Assessment", "Assessment of Listening and Speaking Skills (ALS) & Portfolio", 5, [
                top_block("Listening, Speaking, Art-Integrated Projects & Periodic Assessment", [
                    ("Assessment of Listening and Speaking Skills (ALS - 5 marks)", None, [], ["Demonstrate interactive competence, fluency, pronunciation, and grammar/vocabulary in speaking & listening."], "internal_assessment"),
                ], page=7, comp_type="internal_assessment"),
            ], marks=None, comp_type="internal_assessment", discipline="Internal Assessment"),
        ],
        notes="CBSE also offers English Communicative (Code 101) as an alternative English course in Class X (class-10-english-comm-2026-27.pdf).",
        meta_extensions={
            "ncert_textbooks": ["First Flight (NCERT)", "Footprints Without Feet (NCERT)", "Words and Expressions - II (NCERT)"],
            "alternative_course": {"name": "English Communicative", "subject_code": "101", "source_path": "syllabus/sources/CBSE/class-10-english-comm-2026-27.pdf"},
        },
    )

    # --- Mathematics Class 10 ---
    d_m10 = make_src_doc(
        "cbse-class10-mathematics-2026-27",
        "CBSE Secondary Curriculum — Mathematics Standard (041) & Basic (241) Class X (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf",
        "syllabus/sources/CBSE/class-10-mathematics-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        10, "Mathematics", "Mathematics (Standard 041 / Basic 241)", "mathematics.json", "041 / 241",
        "All India Secondary School Examination (AISSE)",
        100, 80, None, 20,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Pen Paper Test & Multiple Assessment (5+5)", "component_type": "internal_assessment", "marks": 10},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
            {"name": "Lab Practical", "component_type": "practical", "marks": 5},
        ],
        [d_m10],
        [
            ch_block("Unit I", "Number Systems", 3, [
                top_block("Real Numbers", [
                    ("Fundamental Theorem of Arithmetic", "m10_fta", [], ["Apply prime factorisation uniqueness to HCF/LCM and real-life contexts."]),
                    ("Proofs of Irrationality of sqrt(2), sqrt(3), sqrt(5)", None, ["m10_fta"], ["Prove irrationality of radicals algebraically."]),
                ], page=3),
            ], marks=6, discipline="Number Systems"),
            ch_block("Unit II", "Algebra", 3, [
                top_block("Polynomials", [
                    ("Zeros of a Polynomial (Graphical & Algebraic)", "m10_poly", [], ["Relate graph x-intercepts to zeros of polynomials."]),
                    ("Relationship Between Zeros and Coefficients of Quadratic Polynomials", None, ["m10_poly"], ["Verify sum and product of zeros formulas."]),
                ], page=3),
                top_block("Pair of Linear Equations in Two Variables", [
                    ("Graphical Method and Algebraic Conditions for Consistency/Inconsistency", "m10_lin2", [], ["Determine unique, infinite, or no solution using a1/a2, b1/b2, c1/c2."]),
                    ("Algebraic Solution by Substitution and Elimination; Situational Problems", None, ["m10_lin2"], ["Solve linear systems and model contextual problems."]),
                ], page=4),
                top_block("Quadratic Equations", [
                    ("Standard Form ax^2 + bx + c = 0 and Solution by Factorisation & Quadratic Formula", "m10_quad", ["m10_poly"], ["Find real roots of quadratic equations."]),
                    ("Discriminant and Nature of Roots; Situational Problems", None, ["m10_quad"], ["Use b^2 - 4ac to classify real/equal/no real roots."]),
                ], page=4),
                top_block("Arithmetic Progressions", [
                    ("Motivation, nth Term, and Sum of First n Terms of an AP", None, [], ["Derive a_n and S_n and solve daily-life problems."]),
                ], page=4),
            ], marks=20, discipline="Algebra"),
            ch_block("Unit III", "Coordinate Geometry", 5, [
                top_block("Coordinate Geometry", [
                    ("Distance Formula", "m10_dist", [], ["Compute distance between two points in Cartesian plane."]),
                    ("Section Formula (Internal Division)", None, ["m10_dist"], ["Find coordinates dividing a segment in ratio m:n internally."]),
                ], page=5),
            ], marks=6, discipline="Coordinate Geometry"),
            ch_block("Unit IV", "Geometry", 5, [
                top_block("Triangles", [
                    ("Basic Proportionality Theorem (Thales' Theorem) and Converse", "m10_sim", [], ["Prove BPT and apply its converse."]),
                    ("Criteria for Similarity of Triangles (AAA, SSS, SAS)", None, ["m10_sim"], ["Prove similarity of triangles and solve geometric riders."]),
                ], page=5),
                top_block("Circles", [
                    ("Tangent Perpendicular to Radius at Point of Contact (Proof)", "m10_tan", [], ["Prove radius-tangent perpendicularity theorem."]),
                    ("Equal Lengths of Tangents from an External Point (Proof)", None, ["m10_tan"], ["Prove and apply two-tangent theorem."]),
                ], page=6),
            ], marks=15, discipline="Geometry"),
            ch_block("Unit V", "Trigonometry", 6, [
                top_block("Introduction to Trigonometry", [
                    ("Trigonometric Ratios of an Acute Angle & Standard Angles (0, 30, 45, 60, 90 deg)", "m10_trig", ["m10_sim"], ["Define and evaluate sin, cos, tan, cosec, sec, cot."]),
                ], page=6),
                top_block("Trigonometric Identities", [
                    ("Proof and Applications of sin^2(A) + cos^2(A) = 1", "m10_tid", ["m10_trig"], ["Prove and simplify trigonometric identities."]),
                ], page=6),
                top_block("Heights and Distances", [
                    ("Angle of Elevation and Depression (30, 45, 60 deg; up to 2 Right Triangles)", None, ["m10_trig"], ["Solve real-world heights and distances problems."]),
                ], page=6),
            ], marks=12, discipline="Trigonometry"),
            ch_block("Unit VI", "Mensuration", 7, [
                top_block("Areas Related to Circles", [
                    ("Area and Perimeter of Sectors and Segments (Central Angles 60, 90, 120 deg)", None, ["m10_tan"], ["Compute sector and segment areas."]),
                ], page=7),
                top_block("Surface Areas and Volumes", [
                    ("Surface Areas and Volumes of Combinations of Cubes, Cuboids, Spheres, Hemispheres, Cylinders, Cones", None, [], ["Evaluate surface areas and volumes of combined 3-D solids."]),
                ], page=7),
            ], marks=10, discipline="Mensuration"),
            ch_block("Unit VII", "Statistics and Probability", 7, [
                top_block("Statistics", [
                    ("Mean (Direct, Assumed Mean, Step Deviation), Median, and Mode of Grouped Data", None, [], ["Compute central tendency measures for grouped frequency distributions."]),
                ], page=7),
                top_block("Probability", [
                    ("Classical Definition of Probability and Simple Event Problems", None, [], ["Determine probabilities of simple everyday events."]),
                ], page=7),
            ], marks=11, discipline="Statistics and Probability"),
            ch_block("Internal Assessment", "Mathematics Lab Practicals & Portfolio", 8, [
                top_block("Lab Activities", [
                    ("Secondary Stage NCERT Mathematics Lab Manual Activities (5 marks)", None, [], ["Perform prescribed practical math activities."], "practical"),
                ], page=8, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={
            "ncert_textbooks": ["Mathematics - Textbook for Class X (NCERT)"],
            "course_variants": {
                "standard_041": {"remembering_understanding": 43, "applying": 19, "analysing_evaluating_creating": 18},
                "basic_241": {"remembering_understanding": 60, "applying": 12, "analysing_evaluating_creating": 8},
            },
        },
    )

    # --- Science Class 10 ---
    d_s10 = make_src_doc(
        "cbse-class10-science-2026-27",
        "CBSE Secondary Curriculum — Science Code 086 Class X (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Science_SecP1_2026-27.pdf",
        "syllabus/sources/CBSE/class-10-science-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        10, "Science", "Science", "science.json", "086",
        "All India Secondary School Examination (AISSE)",
        100, 80, None, 20,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Periodic Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Multiple Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
            {"name": "Subject Enrichment (Practical Work)", "component_type": "practical", "marks": 5},
        ],
        [d_s10],
        [
            ch_block("Unit I", "Chemical Substances - Nature and Behaviour", 4, [
                top_block("Chemical Reactions and Equations", [
                    ("Balanced Chemical Equations and Reaction Types (Combination, Decomposition, Displacement, Double Displacement, Precipitation, Redox, Endo/Exothermic)", "s10_rxn", [], ["Write balanced equations and classify chemical reaction types."]),
                ], page=4),
                top_block("Periodic Classification of Elements (Formative Assessment Only)", [
                    ("Dobereiner's Triads, Newlands' Law, Mendeleev's & Modern Periodic Table, Periodic Trends", None, [], ["Reinforce atomic periodicity understanding (assessed formatively only, excluded from year-end Board exam per p.4 & p.6)."]),
                ], page=4, extensions={"assessment_scope": "formative_only_excluded_from_board_exam"}),
                top_block("Acids, Bases and Salts", [
                    ("H+ / OH- Definitions, Indicators, Neutralisation, and pH Scale", "s10_acid", ["s10_rxn"], ["Explain pH importance in daily life and acid-base reactions."]),
                    ("Preparation & Uses: NaOH, Bleaching Powder, Baking Soda, Washing Soda, Plaster of Paris", None, ["s10_acid"], ["Describe industrial preparation and uses of common salts."]),
                ], page=4),
                top_block("Metals and Non-metals", [
                    ("Properties, Reactivity Series, Ionic Compounds, Basic Metallurgy, Corrosion & Prevention", None, ["s10_rxn"], ["Apply reactivity series to extraction and corrosion prevention."]),
                ], page=5),
                top_block("Carbon and its Compounds", [
                    ("Covalent Bonding, Versatile Nature of Carbon, Homologous Series, IUPAC Nomenclature", "s10_carb", [], ["Name saturated/unsaturated hydrocarbons and functional groups (halogen, alcohol, ketone, aldehyde)."]),
                    ("Chemical Properties (Combustion, Oxidation, Addition, Substitution), Ethanol, Ethanoic Acid, Soaps & Detergents", None, ["s10_carb"], ["Explain organic reactions and cleansing action of soaps vs detergents."]),
                ], page=5),
            ], marks=25, discipline="Chemistry"),
            ch_block("Unit II", "World of Living", 5, [
                top_block("Life Processes", [
                    ("Nutrition, Respiration, Transport, and Excretion in Plants and Animals", "s10_life", [], ["Explain autotrophic/heterotrophic nutrition, cellular respiration, human heart/xylem-phloem transport, and nephron excretion."]),
                ], page=5),
                top_block("Control and Co-ordination in Animals and Plants", [
                    ("Tropic Movements, Plant Hormones, Human Nervous System, Reflex Action, and Animal Hormones", None, ["s10_life"], ["Explain neural reflex arcs and endocrine regulation."]),
                ], page=5),
                top_block("Reproduction", [
                    ("Asexual and Sexual Reproduction in Plants and Animals; Reproductive Health & Family Planning", None, ["s10_life"], ["Compare asexual/sexual reproduction and explain safe sex/contraception."]),
                ], page=5),
                top_block("Heredity (and Evolution — Formative Only)", [
                    ("Heredity, Mendel's Laws of Inheritance, and Sex Determination", None, ["s10_life"], ["Solve monohybrid/dihybrid crosses and explain human sex determination."]),
                    ("Evolution: Acquired vs Inherited Traits, Speciation, Fossils, Human Evolution (Formative Only)", None, [], ["Assessed formatively only; excluded from year-end Board exam per p.5 & p.6."]),
                ], page=5),
            ], marks=25, discipline="Biology"),
            ch_block("Unit III", "Natural Phenomena", 5, [
                top_block("Light — Reflection and Refraction", [
                    ("Spherical Mirrors, Image Formation, Mirror Formula, and Magnification", "s10_opt", [], ["Draw ray diagrams and solve mirror formula numericals (derivation not required)."]),
                    ("Refraction, Refractive Index, Spherical Lenses, Lens Formula, Magnification, Power of a Lens", None, ["s10_opt"], ["Apply Snell's law, lens formula, and dioptre power."]),
                ], page=5),
                top_block("The Human Eye and the Colourful World", [
                    ("Human Eye, Defects of Vision (Myopia, Hypermetropia, Presbyopia) & Corrections", None, ["s10_opt"], ["Explain accommodation and corrective lenses."]),
                    ("Prism Refraction, Dispersion, and Scattering of Light", None, ["s10_opt"], ["Explain rainbow dispersion and atmospheric scattering (excluding sunrise/sunset colour)."]),
                ], page=6),
            ], marks=12, discipline="Physics"),
            ch_block("Unit IV", "Effects of Current", 6, [
                top_block("Electricity", [
                    ("Electric Current, Potential Difference, Ohm's Law, Resistance, Resistivity", "s10_elec", [], ["Apply Ohm's law and factors affecting resistance."]),
                    ("Series and Parallel Resistor Combinations, Heating Effect (Joule's Law), Electric Power", None, ["s10_elec"], ["Solve circuit combinations and compute power P = VI = I^2R = V^2/R."]),
                ], page=6),
                top_block("Magnetic Effects of Electric Current", [
                    ("Magnetic Field Lines, Straight/Coil/Solenoid Fields, Force on Conductor, Fleming's Left Hand Rule", None, ["s10_elec"], ["Predict magnetic field patterns and force direction."]),
                    ("AC vs DC, Frequency of AC, Domestic Electric Circuits", None, ["s10_elec"], ["Compare AC/DC and explain earth wire, fuse, and domestic wiring safety."]),
                    ("Electric Motor, Electromagnetic Induction, Electric Generator (Formative Only)", None, ["s10_elec"], ["Assessed formatively only; excluded from year-end Board exam per p.6."]),
                ], page=6),
            ], marks=13, discipline="Physics"),
            ch_block("Unit V", "Natural Resources", 6, [
                top_block("Our Environment", [
                    ("Ecosystems, Food Chains/Webs, Ozone Depletion, Waste Management, Biodegradable vs Non-biodegradable", None, [], ["Analyse trophic energy flow and environmental mitigation."]),
                ], page=6),
            ], marks=5, discipline="Environmental Science"),
            ch_block("Practicals", "Prescribed Laboratory Experiments (14 Experiments)", 7, [
                top_block("Chemistry, Physics, and Biology Practicals", [
                    ("Chemistry Practicals: pH & Acid/Base Reactions (Exp 1), Reaction Types (Exp 2), Reactivity Series (Exp 3), Acetic Acid (Exp 8), Soap in Soft/Hard Water (Exp 9)", None, ["s10_acid"], ["Conduct chemical tests and classify reactions."], "practical"),
                    ("Physics Practicals: Ohm's Law V-I Graph (Exp 4), Series/Parallel Resistance (Exp 5), Focal Length Concave Mirror & Convex Lens (Exp 10), Glass Slab Refraction (Exp 11), Glass Prism Ray Trace (Exp 13)", None, ["s10_elec", "s10_opt"], ["Measure electrical and optical parameters accurately."], "practical"),
                    ("Biology Practicals: Stomata Leaf Peel (Exp 6), CO2 in Respiration (Exp 7), Binary Fission Amoeba & Budding Yeast/Hydra (Exp 12), Dicot Seed Embryo (Exp 14)", None, ["s10_life"], ["Observe biological slides and physiological processes."], "practical"),
                ], page=7, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"ncert_textbooks": ["Science - Textbook for Class X (NCERT)", "Laboratory Manual - Science - Class X (NCERT)"]},
    )

    # --- Social Science Class 10 ---
    d_ss10 = make_src_doc(
        "cbse-class10-social-science-2026-27",
        "CBSE Secondary Curriculum — Social Science Code 087 Class X (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/SocialScience_SecP1X_2026-27.pdf",
        "syllabus/sources/CBSE/class-10-social-science-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        10, "Social Science", "Social Science", "social-science.json", "087",
        "All India Secondary School Examination (AISSE)",
        100, 80, None, 20,
        [
            {"name": "Board Theory Examination (History 20, Geography 20, Pol Sci 20, Economics 20)", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Periodic Assessment", "component_type": "internal_assessment", "marks": 5},
            {"name": "Multiple Assessment (incl. Interdisciplinary Project)", "component_type": "internal_assessment", "marks": 5},
            {"name": "Subject Enrichment Activity (Project Work)", "component_type": "project", "marks": 5},
            {"name": "Portfolio", "component_type": "internal_assessment", "marks": 5},
        ],
        [d_ss10],
        [
            ch_block("History", "India and the Contemporary World - II", 1, [
                top_block("Ch 1: The Rise of Nationalism in Europe", [("French Revolution, Nation-States, Unification of Germany & Italy, Visualising the Nation", ["Analyse evolution of European nationalism and WWI causes."])], page=2),
                top_block("Ch 2: Nationalism in India", [
                    ("WWI Impact, Khilafat & Non-Cooperation, Civil Disobedience, Sense of Collective Belonging", "ss10_nat", [], ["Evaluate Gandhian movements and nationalist mobilisation."]),
                    ("History Map Work: Congress Sessions (Calcutta 1920, Nagpur 1920, Madras 1927), Satyagrahas, Jallianwala Bagh, Dandi", None, ["ss10_nat"], ["Locate major Indian National Movement sites on political map."], "map_work"),
                ], page=3),
                top_block("Ch 3: The Making of a Global World", [("Subtopics 1 to 1.3 (Pre-Modern World to Conquest, Disease & Trade — Board Exam) & Subtopics 2-4.4 (IDP)", ["Trace pre-modern global trade and modern globalisation."])], page=3),
                top_block("Ch 4: The Age of Industrialisation (Periodic Assessment Only)", [("Pre- and Post-Industrialisation in Britain and Colonial India", ["Analyse proto-industrialisation and Indian weavers/factories (Periodic Assessment only)."])], page=3),
                top_block("Ch 5: Print Culture and the Modern World", [("Evolution of Print from East Asia to Europe & India; Print Revolution", ["Compare manuscript and print cultures and their socio-political impact."])], page=3),
            ], marks=20, discipline="History"),
            ch_block("Geography", "Contemporary India - II", 1, [
                top_block("Ch 1: Resources and Development", [("Resource Planning, Land Utilisation, Soil Types & Conservation", ["Classify Indian soil types and sustainable land planning."])], page=4),
                top_block("Ch 2: Forest and Wildlife Resources", [("Biodiversity Conservation, Project Tiger, Community Conservation", ["Examine forest/wildlife conservation under sustainable development."])], page=4),
                top_block("Ch 3: Water Resources", [("Water Scarcity, Multipurpose River Projects, Rainwater Harvesting & Map Dams", ["Locate major dams (Salal, Bhakra Nangal, Tehri, Rana Pratap, Sardar Sarovar, Hirakud, Nagarjun Sagar, Tungabhadra)."])], page=4),
                top_block("Ch 4: Agriculture", [("Types of Farming, Cropping Patterns (Rabi, Kharif, Zaid), Major Crops & Reforms", ["Identify major producing states of rice, wheat, sugarcane, tea, coffee, rubber, cotton, jute."])], page=4),
                top_block("Ch 5: Minerals and Energy Resources", [("Mode of Occurrence, Ferrous/Non-Ferrous Minerals, Conventional/Non-Conventional Energy & Map Mines/Power Plants", ["Locate iron ore mines, coal mines, oil fields, thermal and nuclear power plants."])], page=4),
                top_block("Ch 6: Manufacturing Industries", [("Classification, Industrial Location, Agro/Mineral Industries, Pollution Control & Map Centres", ["Locate cotton textile, iron & steel plants, and software technology parks."])], page=4),
                top_block("Ch 7: Lifelines of National Economy (Map Work + IDP)", [("Major Sea Ports and International Airports Map Pointing + Interdisciplinary Project", ["Locate 10 major sea ports and 6 international airports; theory covered via IDP."], "map_work")], page=5, comp_type="map_work"),
            ], marks=20, discipline="Geography"),
            ch_block("Political Science", "Democratic Politics - II", 2, [
                top_block("Ch 1: Power-sharing", [("Belgium & Sri Lanka Models, Forms of Power-Sharing in Democracy", ["Compare power-sharing arrangements and democratic stability."])], page=5),
                top_block("Ch 2: Federalism", [("Federal Features, Three-Tier Indian Federalism, Decentralisation (1992)", ["Analyse linguistic states, centre-state relations, and local self-government."])], page=5),
                top_block("Ch 3: Gender, Religion and Caste", [("Social Divisions, Women's Representation, Secularism, Caste in Politics", ["Examine healthy vs unhealthy political expressions of social diversity."])], page=5),
                top_block("Ch 4: Political Parties", [("Functions, National & State Parties, Challenges, and Party Reforms", ["Explain party systems and democratic reforms."])], page=5),
                top_block("Ch 5: Outcomes of Democracy", [("Accountability, Economic Growth, Inequality Reduction, Dignity & Freedom", ["Evaluate democratic performance against real-world outcomes."])], page=5),
            ], marks=20, discipline="Political Science"),
            ch_block("Economics", "Understanding Economic Development", 2, [
                top_block("Ch 1: Development", [("Developmental Goals, Per Capita Income, HDI, and Sustainability", ["Compare nations/states using income and human development indicators."])], page=6),
                top_block("Ch 2: Sectors of the Indian Economy", [("Primary/Secondary/Tertiary, Organised vs Unorganised, Public vs Private Sectors", ["Analyse GDP share, employment shifts, and MGNREGA."])], page=6),
                top_block("Ch 3: Money and Credit", [("Money as Medium of Exchange, Formal vs Informal Credit, Self-Help Groups (SHGs)", ["Evaluate formal credit access and SHG empowerment."])], page=6),
                top_block("Ch 4: Globalisation and the Indian Economy", [("What is Globalisation & Enabling Factors (Board Exam) + MNCs/WTO/Fair Globalisation (IDP)", ["Explain drivers of globalisation and evaluate MNCs/WTO via IDP."])], page=6),
                top_block("Ch 5: Consumer Rights (Project Work)", [("Consumer Awareness, COPRA, and Project on Consumer Rights / Social Issues / Sustainable Development", ["Complete mandatory CBSE Class X Social Science project work."], "project")], page=7, comp_type="project"),
            ], marks=20, discipline="Economics"),
        ],
        meta_extensions={"ncert_textbooks": ["India and the Contemporary World-II", "Contemporary India-II", "Democratic Politics-II", "Understanding Economic Development"]},
    )


# ==============================================================================
# CLASS 11 & 12
# ==============================================================================
def build_class_11_12():
    d_eng1112 = make_src_doc(
        "cbse-class11-12-english-core-2026-27",
        "CBSE Senior Secondary Curriculum — English Core Code 301 Classes XI-XII (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/English_core_SecP2_2026-27.pdf",
        "syllabus/sources/CBSE/class-11-12-english-core-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2025",
    )
    # --- Class 11 English ---
    hb11_prose = ["The Portrait of a Lady", "We're Not Afraid to Die... if We Can Be Together", "Discovering Tut: The Saga Continues", "The Adventure", "Silk Road"]
    hb11_poems = ["A Photograph", "The Laburnum Top", "The Voice of the Rain", "Childhood", "Father to Son"]
    snap11 = ["The Summer of the Beautiful White Horse", "The Address", "Mother's Day (Play)", "Birth", "The Tale of Melon City"]
    build_sec_file(
        11, "English", "English Core", "english.json", "301",
        "Senior Secondary Stage Annual Examination (Class XI)",
        100, 80, None, 20,
        [
            {"name": "Section A: Reading Skills", "component_type": "reading", "marks": 26},
            {"name": "Section B: Grammar (7) & Creative Writing Skills (16)", "component_type": "writing", "marks": 23},
            {"name": "Section C: Literature (Hornbill & Snapshots)", "component_type": "literature", "marks": 31},
            {"name": "Internal Assessment: Listening (5), Speaking (5), Project Work + Viva (10)", "component_type": "internal_assessment", "marks": 20},
        ],
        [d_eng1112],
        [
            ch_block("Section A", "Reading Skills", 6, [
                top_block("Unseen Passages & Note Making", [
                    ("Factual/Descriptive/Literary Passage (10 marks) & Case-Based Passage (8 marks)", ["Comprehend, interpret, infer, and evaluate vocabulary across 600-750 words."]),
                    ("Note Making (5 marks) & Summarisation up to 50 words (3 marks)", ["Structure notes with title, numbering/indenting, key/glossary, and concise summary."]),
                ], page=6, comp_type="reading"),
            ], marks=26, comp_type="reading", discipline="Reading"),
            ch_block("Section B", "Grammar and Creative Writing Skills", 6, [
                top_block("Grammar (7 Marks)", [
                    ("Gap Filling (Tenses, Clauses) and Re-ordering / Transformation of Sentences", ["Apply tense sequence, clauses, modals, and passive/stylistic transformations."]),
                ], page=6, comp_type="grammar"),
                top_block("Creative Writing Skills (16 Marks)", [
                    ("Classified Advertisements (up to 50 words, 3 marks)", ["Draft classified ads with proper format and brevity."]),
                    ("Poster Design (up to 50 words, 3 marks)", ["Create visually structured awareness/event posters."]),
                    ("Speech Writing (120-150 words, 5 marks)", ["Write coherent speeches on contemporary topics."]),
                    ("Debate Writing (120-150 words, 5 marks)", ["Construct persuasive arguments for/against a motion."]),
                ], page=6, comp_type="writing"),
            ], marks=23, comp_type="mixed", discipline="Writing & Grammar"),
            ch_block("Section C", "Literature Text Book and Supplementary Reading Text", 7, [
                top_block("Hornbill — Prose", [(t, [f"Analyse theme, character, and narrative technique in '{t}'."]) for t in hb11_prose], page=8, comp_type="literature"),
                top_block("Hornbill — Poems", [(t, [f"Interpret imagery, poetic devices, and central idea of '{t}'."]) for t in hb11_poems], page=8, comp_type="literature"),
                top_block("Snapshots — Supplementary Reader", [(t, [f"Evaluate plot, irony, and theme in '{t}'."]) for t in snap11], page=8, comp_type="literature"),
            ], marks=31, comp_type="literature", discipline="Literature"),
            ch_block("Internal Assessment", "Assessment of Listening, Speaking (ALS) & Project Work", 8, [
                top_block("ALS & Research Project", [
                    ("Listening Skills (5), Speaking Skills (5), and ALS Project Report + Viva (10)", None, [], ["Execute interview/documentary/theatre project (800-1000 words) and viva."], "internal_assessment"),
                ], page=14, comp_type="internal_assessment"),
            ], marks=None, comp_type="internal_assessment", discipline="Internal Assessment"),
        ],
        meta_extensions={"ncert_textbooks": ["Hornbill (NCERT)", "Snapshots (NCERT)"], "alternative_course": {"name": "English Elective", "subject_code": "001", "source_path": "syllabus/sources/CBSE/class-11-12-english-elective-2026-27.pdf"}},
        publication_year="2025",
    )

    # --- Class 12 English ---
    flam_prose = ["The Last Lesson", "Lost Spring", "Deep Water", "The Rattrap", "Indigo", "Poets and Pancakes", "The Interview", "Going Places"]
    flam_poems = ["My Mother at Sixty-Six", "Keeping Quiet", "A Thing of Beauty", "A Roadside Stand", "Aunt Jennifer's Tigers"]
    vistas12 = ["The Third Level", "The Tiger King", "Journey to the End of the Earth", "The Enemy", "On the Face of It", "Memories of Childhood (The Cutting of My Long Hair; We Too are Human Beings)"]
    build_sec_file(
        12, "English", "English Core", "english.json", "301",
        "All India Senior School Certificate Examination (AISSCE)",
        100, 80, None, 20,
        [
            {"name": "Section A: Reading Skills", "component_type": "reading", "marks": 22},
            {"name": "Section B: Creative Writing Skills", "component_type": "writing", "marks": 18},
            {"name": "Section C: Literature (Flamingo & Vistas)", "component_type": "literature", "marks": 40},
            {"name": "Internal Assessment: Listening (5), Speaking (5), Project Work + Viva (10)", "component_type": "internal_assessment", "marks": 20},
        ],
        [d_eng1112],
        [
            ch_block("Section A", "Reading Skills", 10, [
                top_block("Unseen Passages Comprehension (700-750 words total)", [
                    ("Factual/Descriptive/Literary Unseen Passage (12 marks)", ["Analyse, infer, and evaluate vocabulary via context."]),
                    ("Case-Based Factual Passage with Visual/Statistical Inputs (10 marks)", ["Synthesise statistical and visual inputs."]),
                ], page=10, comp_type="reading"),
            ], marks=22, comp_type="reading", discipline="Reading"),
            ch_block("Section B", "Creative Writing Skills", 10, [
                top_block("Short & Long Writing Tasks", [
                    ("Notice Writing (up to 50 words, 4 marks)", ["Draft formal institutional notices."]),
                    ("Formal and Informal Invitations & Replies (up to 50 words, 4 marks)", ["Compose formal/informal invitations and acceptance/regret replies."]),
                    ("Formal Letters: Job Application with Bio-data/Resume & Letter to the Editor (120-150 words, 5 marks)", ["Write structured job applications and editorial letters."]),
                    ("Article and Report Writing (120-150 words, 5 marks)", ["Write analytical articles and formal event/investigative reports."]),
                ], page=10, comp_type="writing"),
            ], marks=18, comp_type="writing", discipline="Writing"),
            ch_block("Section C", "Literature Text Book and Supplementary Reading Text", 11, [
                top_block("Flamingo — Prose", [(t, [f"Critically evaluate themes, character arcs, and prose style in '{t}'."]) for t in flam_prose], page=12, comp_type="literature"),
                top_block("Flamingo — Poems", [(t, [f"Analyse symbolism, imagery, tone, and poetic devices in '{t}'."]) for t in flam_poems], page=12, comp_type="literature"),
                top_block("Vistas — Supplementary Reader", [(t, [f"Synthesise plot, character psychology, and social themes in '{t}'."]) for t in vistas12], page=12, comp_type="literature"),
            ], marks=40, comp_type="literature", discipline="Literature"),
            ch_block("Internal Assessment", "Assessment of Listening, Speaking (ALS) & Project Work", 12, [
                top_block("ALS & Research Project", [
                    ("Listening Skills (5), Speaking Skills (5), and ALS Project Report + Viva (10)", None, [], ["Execute 800-1000 word research/interview/theatrical project and viva."], "internal_assessment"),
                ], page=14, comp_type="internal_assessment"),
            ], marks=None, comp_type="internal_assessment", discipline="Internal Assessment"),
        ],
        meta_extensions={"ncert_textbooks": ["Flamingo (NCERT)", "Vistas (NCERT)"], "alternative_course": {"name": "English Elective", "subject_code": "001", "source_path": "syllabus/sources/CBSE/class-11-12-english-elective-2026-27.pdf"}},
        publication_year="2025",
    )

    # --- Mathematics Class 11 & 12 ---
    d_m1112 = make_src_doc(
        "cbse-class11-12-mathematics-2026-27",
        "CBSE Senior Secondary Curriculum — Mathematics Code 041 Classes XI-XII (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Maths_SecP2_2026-27.pdf",
        "syllabus/sources/CBSE/class-11-12-mathematics-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        11, "Mathematics", "Mathematics", "mathematics.json", "041",
        "Senior Secondary Stage Annual Examination (Class XI)",
        100, 80, None, 20,
        [
            {"name": "Annual Written Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Periodic Tests (Best 2 of 3)", "component_type": "internal_assessment", "marks": 10},
            {"name": "Mathematics Activities (10 NCERT Lab Manual activities + Year-end test + Viva)", "component_type": "practical", "marks": 10},
        ],
        [d_m1112],
        [
            ch_block("Unit I", "Sets and Functions", 2, [
                top_block("Sets", [("Sets, Subsets, Intervals, Venn Diagrams, Union, Intersection, Difference, Complement", "m11_set", [], ["Perform set operations and apply De Morgan/complement properties."])], page=2),
                top_block("Relations & Functions", [("Ordered Pairs, Cartesian Product, Domain/Codomain/Range, Real-Valued Functions & Graphs", "m11_rel", ["m11_set"], ["Graph identity, constant, polynomial, rational, modulus, signum, exponential, logarithmic, and GIF functions."])], page=2),
                top_block("Trigonometric Functions", [("Radians & Degrees, Unit Circle Definitions, Signs, Graphs, Compound/Multiple Angle Identities", "m11_trig", ["m11_rel"], ["Prove and apply sum/difference and 2x/3x trigonometric identities."])], page=2),
            ], marks=23, discipline="Sets and Functions"),
            ch_block("Unit II", "Algebra", 3, [
                top_block("Complex Numbers and Quadratic Equations", [("Algebraic Properties of Complex Numbers and Argand Plane", None, [], ["Operate on complex numbers and represent them on Argand plane."])], page=3),
                top_block("Linear Inequalities", [("Algebraic Solutions of Linear Inequalities in One Variable and Number Line Graphs", None, [], ["Solve one-variable linear inequalities."])], page=3),
                top_block("Permutations and Combinations", [("Fundamental Principle of Counting, Factorial n, nPr, nCr Derivations & Applications", None, [], ["Solve counting problems using permutations and combinations."])], page=3),
                top_block("Binomial Theorem", [("Statement, Proof for Positive Integral Indices, Pascal's Triangle", None, [], ["Expand binomials using Binomial Theorem."])], page=3),
                top_block("Sequence and Series", [("Geometric Progression (GP), General Term, Sum of n & Infinite Terms, AM, GM, AM>=GM", None, [], ["Compute finite/infinite GP sums and relate AM and GM."])], page=3),
            ], marks=25, discipline="Algebra"),
            ch_block("Unit III", "Coordinate Geometry", 3, [
                top_block("Straight Lines", [("Slope, Angle Between Two Lines, Forms of Line Equations, Distance of Point from Line", "m11_line", [], ["Derive and apply point-slope, two-point, slope-intercept, and intercept forms."])], page=3),
                top_block("Conic Sections", [("Circle, Parabola, Ellipse, Hyperbola, Degenerate Cases, Standard Equations", None, ["m11_line"], ["Analyse standard equations and properties of conics."])], page=4),
                top_block("Introduction to Three-Dimensional Geometry", [("3D Coordinate Axes, Octants, Distance Between Two Points", None, ["m11_line"], ["Compute distances in 3D space."])], page=4),
            ], marks=12, discipline="Coordinate Geometry"),
            ch_block("Unit IV", "Calculus", 4, [
                top_block("Limits and Derivatives", [
                    ("Intuitive Idea of Limit and Limits of Polynomial, Rational, Trig, Exp, Log Functions", "m11_lim", ["m11_trig"], ["Evaluate limits of algebraic and transcendental functions."]),
                    ("Derivative as Rate of Change & Slope of Tangent; Sum/Product/Quotient Rules", None, ["m11_lim"], ["Differentiate polynomial and trigonometric functions from first principles and rules."]),
                ], page=4),
            ], marks=8, discipline="Calculus"),
            ch_block("Unit V", "Statistics and Probability", 4, [
                top_block("Statistics", [("Measures of Dispersion: Range, Mean Deviation, Variance, Standard Deviation", None, [], ["Compute variance and SD for ungrouped and grouped data."])], page=4),
                top_block("Probability", [("Axiomatic Set-Theoretic Probability, Mutually Exclusive & Exhaustive Events, P(not/and/or)", None, ["m11_set"], ["Apply set-theoretic probability axioms."])], page=4),
            ], marks=12, discipline="Statistics and Probability"),
            ch_block("Formative-Only NCF Bridge Topics & Lab Activities", "Non-Summative Enrichment Topics & 10 Lab Activities", 6, [
                top_block("Formative-Only Topics (Excluded from Year-End Exam, p.6)", [
                    ("Practical Set Operations, Composition of Functions, General Trig Solutions, Mathematical Induction, Polar Complex Numbers, 2D Inequalities, Special Sums, 3D Section Formula, Chain Rule", None, [], ["Reinforce conceptual continuity without adding summative exam load."]),
                ], page=6, extensions={"assessment_scope": "formative_only"}),
                top_block("Mathematics Activities (10 Marks Internal Assessment)", [
                    ("Any 10 Activities from NCERT Mathematics Lab Manual + Year-End Activity Test & Viva", None, [], ["Maintain activity record (5m), perform test activity (3m), and viva (2m)."], "practical"),
                ], page=12, comp_type="practical"),
            ], marks=None, comp_type="mixed", discipline="Activities & Formative"),
        ],
        meta_extensions={"ncert_textbooks": ["Mathematics Textbook for Class XI (NCERT)", "Mathematics Laboratory Manual Secondary/Senior Secondary (NCERT)"]},
    )

    build_sec_file(
        12, "Mathematics", "Mathematics", "mathematics.json", "041",
        "All India Senior School Certificate Examination (AISSCE)",
        100, 80, None, 20,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 80, "duration_minutes": 180},
            {"name": "Periodic Tests (Best 2 of 3)", "component_type": "internal_assessment", "marks": 10},
            {"name": "Mathematics Activities (10 NCERT Lab Manual activities + Year-end test + Viva)", "component_type": "practical", "marks": 10},
        ],
        [d_m1112],
        [
            ch_block("Unit I", "Relations and Functions", 7, [
                top_block("Relations and Functions", [("Reflexive, Symmetric, Transitive, Equivalence Relations; One-One and Onto Functions", "m12_rel", [], ["Verify equivalence relations and bijectivity."])], page=7),
                top_block("Inverse Trigonometric Functions", [("Definition, Domain, Range, Principal Value Branch, and Graphs", "m12_inv", ["m12_rel"], ["Evaluate principal values and sketch inverse trig graphs."])], page=7),
            ], marks=8, discipline="Relations and Functions"),
            ch_block("Unit II", "Algebra", 7, [
                top_block("Matrices", [("Types, Transpose, Symmetric/Skew-Symmetric, Addition, Multiplication, Non-Commutativity, Invertible Matrices", "m12_mat", [], ["Perform matrix algebra and prove uniqueness of matrix inverse."])], page=7),
                top_block("Determinants", [("Determinant up to 3x3, Minors, Cofactors, Area of Triangle, Adjoint, Inverse, Solving Linear Systems", None, ["m12_mat"], ["Solve linear systems X = A^-1 B and test consistency."])], page=7),
            ], marks=10, discipline="Algebra"),
            ch_block("Unit III", "Calculus", 8, [
                top_block("Continuity and Differentiability", [("Continuity, Chain Rule, Inverse Trig/Implicit/Logarithmic/Parametric Differentiation, Second-Order Derivatives", "m12_diff", ["m12_inv"], ["Differentiate composite, implicit, parametric, and inverse trig functions."])], page=8),
                top_block("Applications of Derivatives", [("Rate of Change, Increasing/Decreasing Functions, Maxima & Minima (First & Second Derivative Tests)", None, ["m12_diff"], ["Solve optimisation and monotonicity problems."])], page=8),
                top_block("Integrals", [("Indefinite Integrals (Substitution, Partial Fractions, Parts, Standard Forms) & Definite Integrals (FTC & Properties)", "m12_int", ["m12_diff"], ["Evaluate indefinite and definite integrals using standard techniques and properties."])], page=8),
                top_block("Application of the Integrals", [("Area Under Simple Curves (Lines, Circles, Parabolas, Ellipses in Standard Form)", None, ["m12_int"], ["Compute bounded planar areas using definite integration."])], page=8),
                top_block("Differential Equations", [("Order & Degree, General/Particular Solutions, Variable Separable, Homogeneous & Linear ODEs", None, ["m12_int"], ["Solve first-order differential equations."])], page=8),
            ], marks=35, discipline="Calculus"),
            ch_block("Unit IV", "Vectors and Three-Dimensional Geometry", 9, [
                top_block("Vectors", [("Scalars/Vectors, Direction Cosines/Ratios, Addition, Scalar & Vector Products", "m12_vec", [], ["Apply dot and cross products geometrically and algebraically."])], page=9),
                top_block("Three-Dimensional Geometry", [("Direction Cosines/Ratios of Line, Vector & Cartesian Line Equations, Skew Lines, Shortest Distance, Angle", None, ["m12_vec"], ["Compute angle and shortest distance between 3D lines."])], page=9),
            ], marks=14, discipline="Vectors and 3D Geometry"),
            ch_block("Unit V", "Linear Programming", 9, [
                top_block("Linear Programming Problem (LPP)", [("Constraints, Objective Function, Graphical Method, Bounded/Unbounded Feasible Regions, Optimal Solutions", None, [], ["Solve two-variable LPPs up to three non-trivial constraints."])], page=9),
            ], marks=5, discipline="Linear Programming"),
            ch_block("Unit VI", "Probability", 9, [
                top_block("Probability", [("Conditional Probability, Multiplication Theorem, Independent Events, Total Probability, Bayes' Theorem", None, [], ["Compute posterior probabilities using Bayes' theorem."])], page=9),
            ], marks=8, discipline="Probability"),
            ch_block("Internal Assessment", "Mathematics Activities (10 Lab Manual Activities)", 12, [
                top_block("Activity Record, Year-End Test & Viva", [
                    ("10 Activities from NCERT Class XII Mathematics Lab Manual (10 marks)", None, [], ["Complete lab activities, record book, practical test, and viva."], "practical"),
                ], page=12, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"ncert_textbooks": ["Mathematics Part I & II for Class XII (NCERT)"]},
    )

    # --- Physics Class 11 & 12 ---
    d_phy1112 = make_src_doc(
        "cbse-class11-12-physics-2026-27",
        "CBSE Senior Secondary Curriculum — Physics Code 042 Classes XI-XII (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Physics_SecP2_2026-27.pdf",
        "syllabus/sources/CBSE/class-11-12-physics-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2025",
    )
    build_sec_file(
        11, "Physics", "Physics", "physics.json", "042",
        "Senior Secondary Stage Annual Examination (Class XI)",
        100, 70, 30, None,
        [
            {"name": "Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Practical: Two Experiments (7+7) + Record (5) + Activity (3) + Project (3) + Viva (5)", "component_type": "practical", "marks": 30, "duration_minutes": 180},
        ],
        [d_phy1112],
        [
            ch_block("Unit I", "Physical World and Measurement", 3, [
                top_block("Ch 1: Units and Measurements", [("SI Units, Significant Figures, Uncertainty, Dimensional Analysis & Applications", "p11_unit", [], ["Apply dimensional analysis and significant figure rules."])], page=3),
            ], marks=None, discipline="Units & Measurement", extensions={"unit_group_weightage": {"units": ["Unit I", "Unit II", "Unit III"], "combined_marks": 23}}),
            ch_block("Unit II", "Kinematics", 3, [
                top_block("Ch 2: Motion in a Straight Line", [("Frame of Reference, Calculus Treatment of Motion, v-t and x-t Graphs, Kinematic Equations", "p11_kin1", ["p11_unit"], ["Analyse 1D motion graphically and with calculus."])], page=3),
                top_block("Ch 3: Motion in a Plane", [("Vectors, Dot & Cross Product, Projectile Motion, Uniform Circular Motion", "p11_kin2", ["p11_kin1"], ["Solve 2D vector, projectile, and circular motion problems."])], page=3),
            ], marks=None, discipline="Mechanics", extensions={"unit_group_weightage": {"units": ["Unit I", "Unit II", "Unit III"], "combined_marks": 23}}),
            ch_block("Unit III", "Laws of Motion", 3, [
                top_block("Ch 4: Laws of Motion", [("Newton's Laws, Impulse, Conservation of Momentum, Equilibrium, Friction, Banked Circular Road", "p11_lom", ["p11_kin2"], ["Analyse free-body diagrams, friction, and circular dynamics."])], page=3),
            ], marks=None, discipline="Mechanics", extensions={"unit_group_weightage": {"units": ["Unit I", "Unit II", "Unit III"], "combined_marks": 23}}),
            ch_block("Unit IV", "Work, Energy and Power", 4, [
                top_block("Ch 5: Work, Energy and Power", [("Work by Constant/Variable Force, Work-Energy Theorem, Spring PE, Conservative Forces, Vertical Circle, Collisions", "p11_wep", ["p11_lom"], ["Apply energy conservation and 1D/2D elastic & inelastic collisions."])], page=4),
            ], marks=None, discipline="Mechanics", extensions={"unit_group_weightage": {"units": ["Unit IV", "Unit V", "Unit VI"], "combined_marks": 17}}),
            ch_block("Unit V", "Motion of System of Particles and Rigid Body", 4, [
                top_block("Ch 6: System of Particles and Rotational Motion", [("Centre of Mass, Torque, Angular Momentum Conservation, Rigid Body Equilibrium, Moment of Inertia, Radius of Gyration", None, ["p11_wep"], ["Compare linear and rotational dynamics and apply angular momentum conservation."])], page=4),
            ], marks=None, discipline="Mechanics", extensions={"unit_group_weightage": {"units": ["Unit IV", "Unit V", "Unit VI"], "combined_marks": 17}}),
            ch_block("Unit VI", "Gravitation", 4, [
                top_block("Ch 7: Gravitation", [("Kepler's Laws, Universal Law of Gravitation, Variation of g, Gravitational Potential Energy, Escape & Orbital Velocity", None, ["p11_wep"], ["Derive variation of g, escape speed, and satellite orbital energy."])], page=4),
            ], marks=None, discipline="Gravitation", extensions={"unit_group_weightage": {"units": ["Unit IV", "Unit V", "Unit VI"], "combined_marks": 17}}),
            ch_block("Unit VII", "Properties of Bulk Matter", 4, [
                top_block("Ch 8: Mechanical Properties of Solids", [("Stress-Strain, Hooke's Law, Young's/Bulk/Shear Moduli, Poisson's Ratio, Elastic Energy", None, ["p11_lom"], ["Analyse elastic moduli and stress-strain curves."])], page=4),
                top_block("Ch 9: Mechanical Properties of Fluids", [("Pascal's Law, Viscosity, Stokes' Law, Terminal Velocity, Bernoulli's Theorem, Surface Tension & Capillarity", None, ["p11_wep"], ["Apply Bernoulli's theorem, viscosity, and surface tension equations."])], page=5),
                top_block("Ch 10: Thermal Properties of Matter", [("Thermal Expansion, Specific Heat, Calorimetry, Latent Heat, Conduction, Convection, Radiation, Wien's & Stefan's Laws", None, [], ["Solve calorimetry and heat transfer problems."])], page=5),
            ], marks=None, discipline="Bulk Matter & Thermal", extensions={"unit_group_weightage": {"units": ["Unit VII", "Unit VIII", "Unit IX"], "combined_marks": 20}}),
            ch_block("Unit VIII", "Thermodynamics", 5, [
                top_block("Ch 11: Thermodynamics", [("Zeroth, First, and Second Laws; Isothermal, Adiabatic, Reversible, Irreversible, and Cyclic Processes", "p11_thermo", [], ["Apply First Law dQ = dU + dW and distinguish thermodynamic processes."])], page=5),
            ], marks=None, discipline="Thermodynamics", extensions={"unit_group_weightage": {"units": ["Unit VII", "Unit VIII", "Unit IX"], "combined_marks": 20}}),
            ch_block("Unit IX", "Behaviour of Perfect Gases and Kinetic Theory of Gases", 5, [
                top_block("Ch 12: Kinetic Theory", [("Ideal Gas Equation, KTG Assumptions, Pressure, RMS Speed, Degrees of Freedom, Equipartition of Energy, Mean Free Path", None, ["p11_thermo"], ["Relate temperature to molecular kinetic energy and specific heats."])], page=5),
            ], marks=None, discipline="Kinetic Theory", extensions={"unit_group_weightage": {"units": ["Unit VII", "Unit VIII", "Unit IX"], "combined_marks": 20}}),
            ch_block("Unit X", "Oscillations and Waves", 6, [
                top_block("Ch 13: Oscillations", [("Periodic Motion, SHM Equations, Phase, Spring Oscillations, Energy in SHM, Simple Pendulum Time Period", None, ["p11_wep"], ["Derive SHM energy and simple pendulum period."])], page=6),
                top_block("Ch 14: Waves", [("Transverse & Longitudinal Waves, Progressive Wave Relation, Superposition, Standing Waves in Strings & Organ Pipes, Beats", None, [], ["Analyse standing wave harmonics and beat frequencies."])], page=6),
            ], marks=10, discipline="Waves & Oscillations"),
            ch_block("Practicals", "Class XI Physics Practicals, Activities & Project (30 Marks)", 7, [
                top_block("Section A & B Experiments (8+ Experiments) and Activities (6+ Activities)", [
                    ("Section A Experiments (10 listed: Vernier Callipers, Screw Gauge, Spherometer, Beam Balance, Parallelogram Law, Simple Pendulum, Friction, Inclined Plane)", None, ["p11_unit"], ["Perform at least 4 Section A mechanics & measurement experiments."], "practical"),
                    ("Section B Experiments (10 listed: Young's Modulus, Helical Spring, Boyle's Law, Capillary Rise, Viscosity, Cooling Curve, Specific Heat, Sonometer, Resonance Tube)", None, [], ["Perform at least 4 Section B properties of matter, heat & sound experiments."], "practical"),
                    ("Activities (Section A: 7 listed; Section B: 7 listed) & Investigatory Project", None, [], ["Perform at least 3 activities from each section and submit investigatory project report."], "project"),
                ], page=7, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        notes="CBSE Class XI Physics assigns marks to unit blocks: Units I-III (23), Units IV-VI (17), Units VII-IX (20), Unit X (10) = 70 theory marks.",
        meta_extensions={"ncert_textbooks": ["Physics Part I & II for Class XI (NCERT)", "Laboratory Manual of Physics Class XI (NCERT)"]},
        publication_year="2025",
    )

    build_sec_file(
        12, "Physics", "Physics", "physics.json", "042",
        "All India Senior School Certificate Examination (AISSCE)",
        100, 70, 30, None,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Practical: Two Experiments (7+7) + Record (5) + Activity (3) + Project (3) + Viva (5)", "component_type": "practical", "marks": 30, "duration_minutes": 180},
        ],
        [d_phy1112],
        [
            ch_block("Unit I", "Electrostatics", 13, [
                top_block("Ch 1: Electric Charges and Fields", [("Coulomb's Law, Superposition, Electric Field & Lines, Dipole & Torque, Electric Flux, Gauss's Theorem & Applications", "p12_elec", [], ["Apply Gauss's law to infinite wire, plane sheet, and spherical shell."])], page=13),
                top_block("Ch 2: Electrostatic Potential and Capacitance", [("Potential, Equipotential Surfaces, Potential Energy, Dielectrics, Parallel Plate Capacitor, Series/Parallel Capacitors, Stored Energy", None, ["p12_elec"], ["Compute capacitance and stored electrostatic energy."])], page=13),
            ], marks=None, discipline="Electromagnetism", extensions={"unit_group_weightage": {"units": ["Unit I", "Unit II"], "combined_marks": 16}}),
            ch_block("Unit II", "Current Electricity", 13, [
                top_block("Ch 3: Current Electricity", [("Drift Velocity, Mobility, Ohm's Law, V-I Characteristics, Resistivity, Cell EMF & Internal Resistance, Kirchhoff's Rules, Wheatstone Bridge", "p12_curr", ["p12_elec"], ["Analyse DC circuits using Kirchhoff's rules and Wheatstone bridge."])], page=13),
            ], marks=None, discipline="Electromagnetism", extensions={"unit_group_weightage": {"units": ["Unit I", "Unit II"], "combined_marks": 16}}),
            ch_block("Unit III", "Magnetic Effects of Current and Magnetism", 13, [
                top_block("Ch 4: Moving Charges and Magnetism", [("Oersted, Biot-Savart Law, Ampere's Circuital Law, Lorentz Force, Force Between Parallel Conductors, Moving Coil Galvanometer", "p12_mag", ["p12_curr"], ["Calculate magnetic fields and convert galvanometer to ammeter/voltmeter."])], page=13),
                top_block("Ch 5: Magnetism and Matter", [("Bar Magnet as Equivalent Solenoid, Magnetic Dipole Field/Torque (Qualitative), Para-, Dia-, Ferromagnetic Materials", None, ["p12_mag"], ["Classify magnetic materials and temperature dependence."])], page=14),
            ], marks=None, discipline="Electromagnetism", extensions={"unit_group_weightage": {"units": ["Unit III", "Unit IV"], "combined_marks": 17}}),
            ch_block("Unit IV", "Electromagnetic Induction and Alternating Currents", 14, [
                top_block("Ch 6: Electromagnetic Induction", [("Faraday's Laws, Induced EMF, Lenz's Law, Self and Mutual Induction", "p12_emi", ["p12_mag"], ["Apply Faraday-Lenz law and compute self/mutual inductance."])], page=14),
                top_block("Ch 7: Alternating Current", [("Peak & RMS AC, Reactance, Impedance, LCR Series Phasors, Resonance, Power Factor, AC Generator, Transformer", None, ["p12_emi"], ["Analyse LCR resonance circuits and transformers."])], page=14),
            ], marks=None, discipline="Electromagnetism", extensions={"unit_group_weightage": {"units": ["Unit III", "Unit IV"], "combined_marks": 17}}),
            ch_block("Unit V", "Electromagnetic Waves", 14, [
                top_block("Ch 8: Electromagnetic Waves", [("Displacement Current, Characteristics & Transverse Nature of EM Waves, Electromagnetic Spectrum & Uses", "p12_emw", ["p12_emi"], ["Describe properties and applications of the electromagnetic spectrum."])], page=14),
            ], marks=None, discipline="Optics & EM Waves", extensions={"unit_group_weightage": {"units": ["Unit V", "Unit VI"], "combined_marks": 18}}),
            ch_block("Unit VI", "Optics", 15, [
                top_block("Ch 9: Ray Optics and Optical Instruments", [("Spherical Mirrors, Total Internal Reflection, Optical Fibres, Lens Maker's Formula, Prism, Microscopes & Telescopes", None, [], ["Apply mirror/lens equations and compute magnifying power of optical instruments."])], page=15),
                top_block("Ch 10: Wave Optics", [("Wavefront, Huygens' Principle, Young's Double Slit Interference, Fringe Width, Single-Slit Diffraction (Qualitative)", None, ["p12_emw"], ["Explain interference and diffraction using wave optics."])], page=15),
            ], marks=None, discipline="Optics & EM Waves", extensions={"unit_group_weightage": {"units": ["Unit V", "Unit VI"], "combined_marks": 18}}),
            ch_block("Unit VII", "Dual Nature of Radiation and Matter", 15, [
                top_block("Ch 11: Dual Nature of Radiation and Matter", [("Photoelectric Effect, Einstein's Photoelectric Equation, Matter Waves, de Broglie Relation", "p12_dual", [], ["Analyse photoelectric thresholds and calculate de Broglie wavelengths."])], page=15),
            ], marks=None, discipline="Modern Physics", extensions={"unit_group_weightage": {"units": ["Unit VII", "Unit VIII"], "combined_marks": 12}}),
            ch_block("Unit VIII", "Atoms and Nuclei", 15, [
                top_block("Ch 12: Atoms", [("Rutherford Scattering, Bohr Model of Hydrogen (Radius, Velocity, Energy), Hydrogen Line Spectra", None, ["p12_dual"], ["Calculate Bohr orbit radii and spectral transitions."])], page=15),
                top_block("Ch 13: Nuclei", [("Nuclear Composition & Size, Nuclear Force, Mass-Energy Relation, Mass Defect, Binding Energy per Nucleon, Fission & Fusion", None, ["p12_dual"], ["Explain nuclear stability via binding energy curve and nuclear reactions."])], page=15),
            ], marks=None, discipline="Modern Physics", extensions={"unit_group_weightage": {"units": ["Unit VII", "Unit VIII"], "combined_marks": 12}}),
            ch_block("Unit IX", "Electronic Devices", 16, [
                top_block("Ch 14: Semiconductor Electronics: Materials, Devices and Simple Circuits", [("Energy Bands (Conductors/Semiconductors/Insulators), Intrinsic & Extrinsic (p/n-type), p-n Junction Diode, Forward/Reverse I-V, Rectifier", None, [], ["Explain semiconductor doping and diode rectification."])], page=16),
            ], marks=7, discipline="Electronics"),
            ch_block("Practicals", "Class XII Physics Practicals, Activities & Investigatory Project (30 Marks)", 17, [
                top_block("Section A & B Experiments (8+ Experiments), Activities (6+) & Project", [
                    ("Section A Experiments (6 listed: Resistivity V-I Graph, Metre Bridge Resistance & Series/Parallel, Galvanometer Half-Deflection & Conversion, AC Mains Frequency with Sonometer)", None, ["p12_curr"], ["Perform at least 4 Section A electrical experiments."], "practical"),
                    ("Section B Experiments (9 listed: Concave Mirror u-v, Convex Mirror, Convex Lens, Concave Lens, Prism Minimum Deviation, Glass Slab Travelling Microscope, Liquid Refractive Index, p-n Diode I-V)", None, [], ["Perform at least 4 Section B optics & semiconductor experiments."], "practical"),
                    ("Activities (Section A: 6 listed; Section B: 7 listed) & 8 Suggested Investigatory Projects", None, [], ["Complete at least 3 activities per section and one investigatory project."], "project"),
                ], page=17, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        notes="CBSE Class XII Physics assigns marks to unit blocks: Units I-II (16), Units III-IV (17), Units V-VI (18), Units VII-VIII (12), Unit IX (7) = 70 theory marks.",
        meta_extensions={"ncert_textbooks": ["Physics Part I & II for Class XII (NCERT)", "Laboratory Manual of Physics Class XII (NCERT)"]},
        publication_year="2025",
    )

    # --- Chemistry Class 11 & 12 ---
    d_chem1112 = make_src_doc(
        "cbse-class11-12-chemistry-2026-27",
        "CBSE Senior Secondary Curriculum — Chemistry Code 043 Classes XI-XII (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Chemistry_SecP2_2026-27.pdf",
        "syllabus/sources/CBSE/class-11-12-chemistry-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        11, "Chemistry", "Chemistry", "chemistry.json", "043",
        "Senior Secondary Stage Annual Examination (Class XI)",
        100, 70, 30, None,
        [
            {"name": "Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Practical: Volumetric (8), Salt Analysis (8), Content-Based (6), Project (4), Class Record & Viva (4)", "component_type": "practical", "marks": 30},
        ],
        [d_chem1112],
        [
            ch_block("Unit 1", "Some Basic Concepts of Chemistry", 2, [top_block("Matter, Mole Concept & Stoichiometry", [("Laws of Chemical Combination, Dalton's Theory, Mole Concept, Molar Mass, Percentage Composition, Stoichiometry", "c11_mole", [], ["Perform stoichiometric, limiting reagent, and concentration calculations."])], page=2)], marks=7, discipline="Physical Chemistry"),
            ch_block("Unit 2", "Structure of Atom", 2, [top_block("Atomic Models & Quantum Mechanical Model", [("Subatomic Particles, Bohr Model, Dual Nature, Heisenberg Principle, Quantum Numbers, Orbitals, Aufbau/Pauli/Hund Rules", "c11_atom", ["c11_mole"], ["Write electronic configurations and apply quantum numbers."])], page=2)], marks=9, discipline="Physical Chemistry"),
            ch_block("Unit 3", "Classification of Elements and Periodicity in Properties", 2, [top_block("Modern Periodic Table & Trends", [("Modern Periodic Law, Z>100 IUPAC Naming, s/p/d/f Blocks, Periodic Trends (Radii, IE, EGE, Electronegativity)", "c11_per", ["c11_atom"], ["Predict chemical periodicity across periods and groups."])], page=2)], marks=6, discipline="Inorganic Chemistry"),
            ch_block("Unit 4", "Chemical Bonding and Molecular Structure", 2, [top_block("Bonding Theories & Hybridisation", [("Kossel-Lewis, Ionic Bond, Bond Parameters, VSEPR Theory, Valence Bond Theory, Hybridisation, MOT, Hydrogen Bonding", "c11_bond", ["c11_per"], ["Predict molecular geometry using VSEPR and draw MO diagrams for homonuclear diatomics."])], page=2)], marks=7, discipline="Physical / Inorganic Chemistry"),
            ch_block("Unit 5", "Chemical Thermodynamics", 3, [top_block("Laws of Thermodynamics & Gibbs Energy", [("Thermodynamic Terms, First Law (dU, dH), Calorimetry, Hess's Law, Reaction Enthalpies, Entropy, Spontaneity, Gibbs Free Energy", "c11_thermo", ["c11_mole"], ["Calculate enthalpy changes and predict spontaneity via dG = dH - TdS."])], page=3)], marks=9, discipline="Physical Chemistry"),
            ch_block("Unit 6", "Equilibrium", 3, [top_block("Chemical & Ionic Equilibrium", [("Dynamic Equilibrium, Kc/Kp, Reaction Quotient Q, Le Chatelier's Principle, Acids/Bases, pH, Buffers, Solubility Product (Ksp)", None, ["c11_thermo"], ["Compute equilibrium constants, pH of buffers, and Ksp."])], page=3)], marks=7, discipline="Physical Chemistry"),
            ch_block("Unit 7", "Redox Reactions", 3, [top_block("Oxidation-Reduction & Balancing", [("Electron Transfer, Oxidation Number, Balancing Redox Reactions, Electrode Processes", None, ["c11_bond"], ["Balance redox equations by oxidation number and half-reaction methods."])], page=3)], marks=4, discipline="Physical Chemistry"),
            ch_block("Unit 8", "Organic Chemistry: Some Basic Principles and Techniques", 3, [top_block("Organic Nomenclature, Isomerism & Mechanisms", [("Tetravalence, IUPAC Nomenclature, Structural/Stereoisomerism, Electronic Effects & Reaction Mechanisms, Purification, Qualitative/Quantitative Analysis", "c11_org", ["c11_bond"], ["Name organic compounds, identify isomerism, and explain inductive/resonance effects."])], page=3)], marks=11, discipline="Organic Chemistry"),
            ch_block("Unit 9", "Hydrocarbons", 3, [top_block("Alkanes, Alkenes, Alkynes & Aromatic Hydrocarbons", [("Classification, Conformations, Preparation, Reactions (Markovnikov, Ozonolysis, Electrophilic Aromatic Substitution), Carcinogenicity", None, ["c11_org"], ["Predict reactions and mechanisms of saturated, unsaturated, and aromatic hydrocarbons."])], page=3)], marks=10, discipline="Organic Chemistry"),
            ch_block("Formative-Only Topics & Practicals", "Formative Bridge Topics & Class XI Laboratory Syllabus (30 Marks)", 3, [
                top_block("Formative-Only Topics (p.3)", [("s & p Block Elements Trends and Qualitative Gaseous State (Ideal Gas & Deviations) — Formative Only", None, [], ["Reinforce concepts without adding summative exam load."])], page=3, extensions={"assessment_scope": "formative_only"}),
                top_block("Practical Syllabus (A-F & Investigatory Projects, pp.4-6)", [
                    ("Basic Lab Techniques (A), Melting/Boiling Point & Crystallisation (B), pH & Common-Ion Experiments (C)", None, [], ["Perform purification and pH measurements."], "practical"),
                    ("Chemical Equilibrium Shifts (D), Quantitative Titration Estimation (E: Oxalic Acid/NaOH, Na2CO3/HCl), Qualitative Salt & Element Analysis (F), and Investigatory Project", None, ["c11_mole"], ["Perform volumetric titrations, cation/anion salt analysis, and Lassaigne's test."], "practical"),
                ], page=4, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"ncert_textbooks": ["Chemistry Part I & II Class XI (NCERT)", "Manual of Microscale Chemistry Laboratory Kit (NCERT)"]},
    )

    build_sec_file(
        12, "Chemistry", "Chemistry", "chemistry.json", "043",
        "All India Senior School Certificate Examination (AISSCE)",
        100, 70, 30, None,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Practical: Volumetric (8), Salt Analysis (8), Content-Based (6), Project (4), Class Record & Viva (4)", "component_type": "practical", "marks": 30},
        ],
        [d_chem1112],
        [
            ch_block("Unit 1", "Solutions", 8, [top_block("Liquid Solutions & Colligative Properties", [("Concentration Terms, Henry's Law, Raoult's Law, Ideal/Non-Ideal Solutions, Colligative Properties, van't Hoff Factor", "c12_sol", [], ["Calculate molar mass from colligative properties and abnormal van't Hoff factor."])], page=8)], marks=7, discipline="Physical Chemistry"),
            ch_block("Unit 2", "Electrochemistry", 8, [top_block("Galvanic Cells, Conductance & Electrolysis", [("Galvanic Cells, Nernst Equation, Gibbs Energy, Molar Conductivity, Kohlrausch Law, Electrolytic Cells, Batteries, Fuel Cells, Corrosion", None, ["c12_sol"], ["Apply Nernst equation and Kohlrausch's law."])], page=8)], marks=9, discipline="Physical Chemistry"),
            ch_block("Unit 3", "Chemical Kinetics", 8, [top_block("Reaction Rates, Integrated Laws & Collision Theory", [("Rate Law, Order & Molecularity, Zero & First Order Integrated Equations, Half-Life, Arrhenius Equation, Collision Theory", None, [], ["Compute rate constants, half-lives, and activation energy."])], page=8)], marks=7, discipline="Physical Chemistry"),
            ch_block("Unit 4", "d- and f-Block Elements", 8, [top_block("Transition Elements, Lanthanoids & Actinoids", [("Electronic Configuration, General d-Block Trends, K2Cr2O7 & KMnO4, Lanthanoid Contraction, Actinoids", None, [], ["Explain variable oxidation states, coloured ions, and lanthanoid contraction."])], page=8)], marks=7, discipline="Inorganic Chemistry"),
            ch_block("Unit 5", "Coordination Compounds", 8, [top_block("Werner's Theory, Nomenclature, Isomerism & CFT", [("Werner's Theory, IUPAC Naming, Structural & Stereoisomerism, VBT, Crystal Field Theory, Metal Carbonyls", None, [], ["Name coordination complexes and predict hybridisation/magnetic behaviour."])], page=8)], marks=7, discipline="Inorganic Chemistry"),
            ch_block("Unit 6", "Haloalkanes and Haloarenes", 9, [top_block("C-X Bond, SN1/SN2 & Haloarene Reactions", [("Nomenclature, SN1/SN2 Mechanisms, Optical Activity, Preparation & Reactions of Haloalkanes/Haloarenes, Polyhalogen Compounds", "c12_halo", [], ["Distinguish SN1 and SN2 mechanisms and stereochemical outcomes."])], page=9)], marks=6, discipline="Organic Chemistry"),
            ch_block("Unit 7", "Alcohols, Phenols and Ethers", 9, [top_block("Properties, Acidity & Reactions", [("Classification, Nomenclature, Preparation, Acidity of Phenols, Lucas/Dehydration/Kolbe/Reimer-Tiemann Reactions, Ethers", None, ["c12_halo"], ["Compare acidity and nucleophilic substitution/electrophilic reactions."])], page=9)], marks=6, discipline="Organic Chemistry"),
            ch_block("Unit 8", "Aldehydes, Ketones and Carboxylic Acids", 9, [top_block("Carbonyl & Carboxyl Functional Groups", [("Nomenclature, Nucleophilic Addition, Aldol, Cannizzaro, Oxidation/Reduction, Acidity of Carboxylic Acids & Derivatives", None, ["c12_halo"], ["Explain carbonyl reactivity, named reactions, and substituent effects on acidity."])], page=9)], marks=8, discipline="Organic Chemistry"),
            ch_block("Unit 9", "Amines", 9, [top_block("Amines & Diazonium Salts", [("Classification, Basicity, Gabriel/Hoffmann/Carbylamine Reactions, Diazonium Salt Synthesis & Coupling Reactions", None, ["c12_halo"], ["Compare basic strength of amines and apply diazonium salts in synthesis."])], page=9)], marks=6, discipline="Organic Chemistry"),
            ch_block("Unit 10", "Biomolecules", 9, [top_block("Carbohydrates, Proteins, Enzymes, Vitamins, Nucleic Acids & Hormones", [("Monosaccharides/Disaccharides/Polysaccharides, Amino Acids & Protein Structure, Enzymes, Vitamins, DNA/RNA, Hormones", None, [], ["Classify biomolecules and relate structure to biological function."])], page=9)], marks=7, discipline="Biochemistry / Organic"),
            ch_block("Formative-Only Topics & Practicals", "Formative Bridge Topics & Class XII Laboratory Syllabus (30 Marks)", 9, [
                top_block("Formative-Only Topics (p.9)", [("Surface Chemistry, Metallurgy (Isolation of Elements), Polymers, Chemistry in Everyday Life — Formative Only", None, [], ["Reinforce applied chemistry concepts formatively without year-end Board exam load."])], page=9, extensions={"assessment_scope": "formative_only"}),
                top_block("Practical Syllabus (A-K & Investigatory Projects, pp.10-12)", [
                    ("Surface Chemistry Sols & Dialysis (A), Chemical Kinetics (B), Thermochemistry (C), Electrochemistry (D), Chromatography (E)", None, [], ["Conduct kinetics, enthalpy, EMF, and Rf experiments."], "practical"),
                    ("Inorganic & Organic Preparations (F, G), Functional Group Tests (H), Foodstuff Tests (I), KMnO4 Redox Titrations (J), Salt Analysis (K), and Investigatory Project", None, [], ["Perform redox volumetric titrations, organic tests, and qualitative salt analysis."], "practical"),
                ], page=10, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"ncert_textbooks": ["Chemistry Part I & II Class XII (NCERT)", "Manual of Microscale Chemistry Laboratory Kit (NCERT)"]},
    )

    # --- Computer Science Class 11 & 12 ---
    d_cs1112 = make_src_doc(
        "cbse-class11-12-computer-science-2026-27",
        "CBSE Senior Secondary Curriculum — Computer Science Code 083 Classes XI-XII (2026-27)",
        "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Computer_Science_SecP2_2026-27.pdf",
        "syllabus/sources/CBSE/class-11-12-computer-science-2026-27.pdf",
        "2026-27", "CBSE", "official_syllabus", "2026",
    )
    build_sec_file(
        11, "Computer Science", "Computer Science", "computer-science.json", "083",
        "Senior Secondary Stage Annual Examination (Class XI)",
        100, 70, 30, None,
        [
            {"name": "Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Practical: Lab Test (12), Report File >=20 Python programs (7), Viva (3), Project (8)", "component_type": "practical", "marks": 30},
        ],
        [d_cs1112],
        [
            ch_block("Unit 1", "Computer Systems and Organisation", 1, [
                top_block("Computer Organisation, Software & OS", [
                    ("Basic Computer Organisation (CPU, Primary/Cache/Secondary Memory, Units bit to PB)", "cs11_org", [], ["Explain hardware components and memory hierarchy."]),
                    ("System/Application Software, Translators (Assembler, Compiler, Interpreter) & OS Functions", None, ["cs11_org"], ["Distinguish system software, translators, and OS interfaces."]),
                ], page=1),
                top_block("Boolean Logic, Number Systems & Encoding", [
                    ("Boolean Gates (NOT, AND, OR, NAND, NOR, XOR), Truth Tables, De Morgan's Laws & Logic Circuits", None, ["cs11_org"], ["Verify logic gates and simplify expressions with De Morgan's laws."]),
                    ("Number Systems (Binary, Octal, Decimal, Hexadecimal) & Encoding Schemes (ASCII, ISCII, UTF-8, UTF-32)", None, ["cs11_org"], ["Convert across number bases and explain character encodings."]),
                ], page=1),
            ], marks=10, discipline="Computer Systems"),
            ch_block("Unit 2", "Computational Thinking and Programming - I", 2, [
                top_block("Problem Solving & Python Fundamentals", [
                    ("Problem Solving Steps, Flowcharts, Pseudocode, Decomposition", "cs11_ps", [], ["Represent algorithms using flowcharts and pseudocode."]),
                    ("Python Basics: Interactive/Script Modes, Tokens, Variables (l-value/r-value), Data Types, Operators, Type Conversion, Errors", "cs11_py", ["cs11_ps"], ["Write Python expressions and handle syntax, logical, and runtime errors."]),
                ], page=2),
                top_block("Flow of Control", [
                    ("Conditional Statements (if, if-else, if-elif-else)", "cs11_ctrl", ["cs11_py"], ["Implement branching logic using indentation and conditions."]),
                    ("Iterative Statements (for, range(), while, nested loops, break, continue)", "cs11_loop", ["cs11_ctrl"], ["Write iterative loops for patterns, series summation, and factorials."]),
                ], page=2),
                top_block("Python Strings, Lists, Tuples, Dictionaries & Modules", [
                    ("Strings: Operations, Slicing, Traversal, and Built-in Methods", None, ["cs11_loop"], ["Manipulate strings using built-in string methods."]),
                    ("Lists: Indexing, Slicing, Nested Lists, Methods, Linear Search & Frequency Counting", None, ["cs11_loop"], ["Implement list processing, searching, and statistical calculations."]),
                    ("Tuples: Immutability, Indexing, Slicing, Tuple Assignment & Methods", None, ["cs11_loop"], ["Use tuples and tuple unpacking."]),
                    ("Dictionaries: Key-Value Mapping, Mutability, Traversal & Methods", None, ["cs11_loop"], ["Build frequency maps and structured dictionary records."]),
                    ("Python Modules: math, random, and statistics", None, ["cs11_py"], ["Import and apply standard library functions."]),
                ], page=2),
            ], marks=45, discipline="Programming (Python)"),
            ch_block("Unit 3", "Society, Law and Ethics", 3, [
                top_block("Digital Citizenship, IPR, Cyber Safety & IT Act", [
                    ("Digital Footprints, Net Etiquettes, Intellectual Property Rights & Open Source Licenses (CC, GPL, Apache)", None, [], ["Distinguish copyright, patent, trademark, plagiarism, and open-source licensing."]),
                    ("Cyber Crime, Cyber Safety, Malware, E-Waste Management, IT Act & Accessibility/Gender Inclusion", None, [], ["Identify cyber threats, safe browsing, and ethical e-waste disposal."]),
                ], page=3),
            ], marks=15, discipline="Society, Law and Ethics"),
            ch_block("Practical", "Python Programming Lab, Report File (20+ Programs), Project & Viva (30 Marks)", 3, [
                top_block("Lab Test (12), Report File (7), Viva (3) & Project (8)", [
                    ("Minimum 20 Python Practical Programs (Series, Primes, Palindromes, Patterns, Strings, Lists, Tuples, Dictionaries) & Project", None, ["cs11_loop"], ["Design, code, document, and demonstrate Python programs and a comprehensive class project."], "practical"),
                ], page=4, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"programming_language": "Python", "ncert_textbooks": ["Computer Science Textbook for Class XI (NCERT)"]},
        subj_extensions={"programming_language": "Python"},
    )

    build_sec_file(
        12, "Computer Science", "Computer Science", "computer-science.json", "083",
        "All India Senior School Certificate Examination (AISSCE)",
        100, 70, 30, None,
        [
            {"name": "Board Theory Examination", "component_type": "theory", "marks": 70, "duration_minutes": 180},
            {"name": "Lab Test: Python Program (8) + SQL Queries (4)", "component_type": "practical", "marks": 12},
            {"name": "Report File (15 Python + 5 SQL + 4 Python-SQL)", "component_type": "practical", "marks": 7},
            {"name": "Project (Python File Handling / Python-SQL)", "component_type": "project", "marks": 8},
            {"name": "Viva Voce", "component_type": "practical", "marks": 3},
        ],
        [d_cs1112],
        [
            ch_block("Unit 1", "Computational Thinking and Programming - 2", 5, [
                top_block("Functions & Exception Handling", [
                    ("Revision of Class XI Python; User-Defined Functions, Arguments (Positional/Default), Return Values, Scope (Global/Local)", "cs12_fn", [], ["Modularise code using functions and variable scope rules."]),
                    ("Exception Handling (try-except-finally)", None, ["cs12_fn"], ["Handle runtime exceptions cleanly with try-except-finally."]),
                ], page=5),
                top_block("File Handling (Text, Binary, CSV)", [
                    ("Text Files (r/w/a modes, with clause, read/readline/readlines, write/writelines, seek/tell)", "cs12_file", ["cs12_fn"], ["Read, write, and manipulate text files."]),
                    ("Binary Files (pickle module: dump() and load(); search, append, update)", None, ["cs12_file"], ["Serialise and update structured records in binary files."]),
                    ("CSV Files (csv module: reader(), writer(), writerow(), writerows())", None, ["cs12_file"], ["Process tabular CSV data in Python."]),
                ], page=5),
                top_block("Data Structure: Stack", [
                    ("Stack Operations (Push & Pop) and Implementation using Python List", None, ["cs12_fn"], ["Implement LIFO stack ADT and applications using lists."]),
                ], page=6),
            ], marks=40, discipline="Programming & Data Structures"),
            ch_block("Unit 2", "Computer Networks", 6, [
                top_block("Networking Fundamentals, Media, Devices & Protocols", [
                    ("Evolution (ARPANET, NSFNET, INTERNET), Data Communication, Bandwidth, DTR, IP Address, Circuit & Packet Switching", "cs12_net", [], ["Explain packet/circuit switching and bandwidth metrics."]),
                    ("Transmission Media (Twisted Pair, Coaxial, Fiber-Optic, Radio/Micro/Infrared) & Devices (Modem, Switch, Router, Gateway, Hub, Repeater)", None, ["cs12_net"], ["Select appropriate media and networking hardware."]),
                    ("Network Types (PAN/LAN/MAN/WAN), Topologies (Bus, Star, Tree), Protocols (HTTP, HTTPS, FTP, PPP, SMTP, POP3, TCP/IP, TELNET, VoIP) & Web Services (WWW, HTML, XML, DNS, URL)", None, ["cs12_net"], ["Compare topologies, standard protocols, and web architecture."]),
                ], page=6),
            ], marks=10, discipline="Computer Networks"),
            ch_block("Unit 3", "Database Management", 6, [
                top_block("Relational Model & Structured Query Language (SQL)", [
                    ("Relational Concepts: Relation, Attribute, Tuple, Domain, Degree, Cardinality, Keys (Candidate, Primary, Alternate, Foreign)", "cs12_rdb", [], ["Design normalised relational schemas and identify keys."]),
                    ("SQL DDL & DML (CREATE, ALTER, DROP, INSERT, SELECT, UPDATE, DELETE, WHERE, LIKE, IN, BETWEEN, ORDER BY, NULL)", "cs12_sql", ["cs12_rdb"], ["Write SQL DDL and DML statements with constraints."]),
                    ("Aggregate Functions, GROUP BY, HAVING, and Joins (Cartesian Product, Equi-Join, Natural Join)", None, ["cs12_sql"], ["Query multi-table relational data using joins and grouping."]),
                    ("Python-SQL Database Connectivity (connect(), cursor(), execute(), commit(), fetchone(), fetchall(), rowcount)", None, ["cs12_sql", "cs12_fn"], ["Build Python applications backed by an SQL database."]),
                ], page=6),
            ], marks=20, discipline="Database Systems"),
            ch_block("Practical", "Class XII Practical Lab, Report File, Project & Viva (30 Marks)", 7, [
                top_block("Python, SQL, Connectivity & Real-World Project", [
                    ("Minimum 15 Python Programs, 5 SQL Query Sets, 4 Python-SQL Connectivity Programs & Tangible Group Project", None, ["cs12_file", "cs12_sql"], ["Implement file-handling/database software project and pass lab test & viva."], "practical"),
                ], page=7, comp_type="practical"),
            ], marks=None, comp_type="practical", discipline="Practical / Lab"),
        ],
        meta_extensions={"programming_language": "Python + SQL", "ncert_textbooks": ["Computer Science Textbook for Class XII (NCERT)"]},
        subj_extensions={"programming_language": "Python"},
    )


def main():
    build_class_09()
    build_class_10()
    build_class_11_12()
    print("CBSE Classes 9-12 generated successfully.")


if __name__ == "__main__":
    main()
