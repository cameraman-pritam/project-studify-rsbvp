#!/usr/bin/env python3
"""
Builds canonical Project Studify syllabus JSON files for CISCE Upper Primary Classes 6-8
from the official CISCE Curriculum for Upper Primary (Classes VI-VIII).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common_builder import IdRegistry, make_src_doc, make_src_ref, make_weightage, save_syllabus

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UP_URL = "https://cisce.org/pdf/Curiculum-Preschool-Class-VIII/UpperPrimary.pdf"
UP_LOCAL = "syllabus/sources/CISCE/upper-primary-vi-viii-curriculum.pdf"
UP_TITLE = "Curriculum for Upper Primary Classes (VI - VIII)"
AUTHORITY = "Council for the Indian School Certificate Examinations (CISCE) - RDCD"


def make_up_doc(cls: int) -> dict:
    return make_src_doc(
        document_id=f"cisce-up-class{cls:02d}-curriculum",
        document_title=UP_TITLE,
        url=UP_URL,
        local_path=UP_LOCAL,
        academic_year="2026-27",
        authority=AUTHORITY,
        document_type="official_syllabus",
        publication_year="2016",
    )


def build_up_file(
    cls: int,
    canonical_subject: str,
    filename: str,
    subjects_spec: list[dict],
    notes: str,
    meta_extensions: dict | None = None,
) -> dict:
    reg = IdRegistry()
    doc = make_up_doc(cls)
    subj_slug = filename.replace(".json", "")
    syllabus_id = f"cisce-class{cls:02d}-{subj_slug}-2026-27"
    reg.used.add(syllabus_id)

    subjects_out = []
    for sp in subjects_spec:
        sid = reg.alloc(f"cisce-class{cls:02d}", sp["slug"])
        concept_key_to_id: dict[str, str] = {}
        chapters_out = []

        for ch in sp["chapters"]:
            ch_id = reg.alloc(sid, ch["name"])
            ch_page = ch.get("page")
            ch_sec = ch.get("section", ch["name"])
            topics_out = []

            for top in ch["topics"]:
                top_id = reg.alloc(ch_id, top["name"])
                top_page = top.get("page", ch_page)
                top_sec = top.get("section", ch_sec)
                concepts_out = []

                for con in top["concepts"]:
                    con_id = reg.alloc(top_id, con["name"])
                    if "key" in con:
                        concept_key_to_id[con["key"]] = con_id
                    prereqs = [
                        concept_key_to_id[k]
                        for k in con.get("prereq_keys", [])
                        if k in concept_key_to_id and concept_key_to_id[k] != con_id
                    ]
                    concepts_out.append({
                        "id": con_id,
                        "name": con["name"],
                        "component_type": con.get("component_type", "theory"),
                        "prerequisites": prereqs,
                        "learning_objectives": con.get("objectives", []),
                        "source_references": [
                            make_src_ref(doc, con.get("page", top_page), con.get("section", top_sec), "direct")
                        ],
                        "extensions": con.get("extensions", {}),
                    })

                topics_out.append({
                    "id": top_id,
                    "name": top["name"],
                    "component_type": top.get("component_type", "theory"),
                    "source_references": [make_src_ref(doc, top_page, top_sec, "direct")],
                    "concepts": concepts_out,
                })

            chapters_out.append({
                "id": ch_id,
                "name": ch["name"],
                "chapter_number": ch.get("number"),
                "component_type": ch.get("component_type", "theory"),
                "discipline": ch.get("discipline", sp.get("discipline")),
                "description": ch.get("description"),
                "importance": make_weightage(
                    None,
                    None,
                    status="not_applicable",
                    notes="CISCE Upper Primary framework does not prescribe centralized mark weightage; school-based continuous assessment applies.",
                    source_references=[make_src_ref(doc, ch_page, ch_sec, "direct")],
                ),
                "source_references": [make_src_ref(doc, ch_page, ch_sec, "direct")],
                "topics": topics_out,
            })

        subj_out = {
            "id": sid,
            "name": sp["name"],
            "canonical_subject": canonical_subject,
            "subject_code": None,
            "availability": sp.get("availability", "compulsory"),
            "total_marks": None,
            "theory_marks": None,
            "practical_marks": None,
            "internal_assessment_marks": None,
            "importance": None,
            "source_references": [make_src_ref(doc, sp["start_page"], sp["name"], "direct")],
            "chapters": chapters_out,
        }
        if sp.get("extensions"):
            subj_out["extensions"] = sp["extensions"]
        subjects_out.append(subj_out)

    return {
        "schema_version": "1.0.0",
        "metadata": {
            "syllabus_id": syllabus_id,
            "board": "CISCE",
            "board_full_name": "Council for the Indian School Certificate Examinations",
            "board_family": "CISCE",
            "curriculum_authority": AUTHORITY,
            "class": cls,
            "academic_year": "2026-27",
            "applicable_examination_session": f"Class {['', '', '', '', '', '', 'VI', 'VII', 'VIII'][cls]} (Academic Session 2026-27)",
            "publication_year": "2016",
            "examination": "CISCE Upper Primary Curriculum (Classes VI-VIII)",
            "language": "English",
            "subject_code": None,
            "curriculum_status": "officially_published_syllabus",
            "total_marks": None,
            "theory_marks": None,
            "practical_marks": None,
            "internal_assessment_marks": None,
            "assessment_structure": {
                "components": [
                    {
                        "name": "School-Based Continuous and Periodic Assessment",
                        "component_type": "internal_assessment",
                        "marks": None,
                        "notes": "CISCE prescribes a theme-based Upper Primary framework for Classes VI-VIII without centralized board marks.",
                    }
                ],
                "passing_criteria": None,
                "notes": "School-level assessment as per CISCE Upper Primary framework.",
            },
            "retrieval_date": "2026-12-07",
            "source_documents": [doc],
            "notes": notes,
            "extensions": meta_extensions or {"cisce_stage": "Upper Primary (Classes VI-VIII)"},
        },
        "subjects": subjects_out,
    }


def ch(num: str, name: str, page: int, topics: list[dict], section: str | None = None) -> dict:
    return {"number": num, "name": name, "page": page, "section": section or name, "topics": topics}


def top(name: str, concepts: list[dict], page: int | None = None, section: str | None = None) -> dict:
    t: dict = {"name": name, "concepts": concepts}
    if page is not None:
        t["page"] = page
    if section is not None:
        t["section"] = section
    return t


def con(name: str, objectives: list[str] | None = None, key: str | None = None, prereqs: list[str] | None = None, ctype: str = "theory", page: int | None = None) -> dict:
    c: dict = {"name": name, "component_type": ctype, "objectives": objectives or []}
    if key:
        c["key"] = key
    if prereqs:
        c["prereq_keys"] = prereqs
    if page is not None:
        c["page"] = page
    return c


def build_all():
    # ==================== CLASS 6 ====================
    c6_english = build_up_file(
        6, "English", "english.json",
        [{
            "slug": "english", "name": "English (Classes VI-VIII Framework)", "start_page": 33,
            "chapters": [
                ch("Theme 1", "Listening and Speaking", 33, [
                    top("Comprehension of Spoken Texts & Media", [
                        con("Aural Comprehension of Stories, Poems, and Narratives", ["Listen and answer questions on passages and media"], key="ls1"),
                        con("Comprehending Public Address, Interviews & Social Media", ["Seek clarification and elaborate ideas"], prereqs=["ls1"]),
                    ], page=33),
                    top("Oral Discourse, Speech Modulation & Dictation", [
                        con("Group Discussions, Debates, Drama & Presentations", ["Use multimedia visuals and commentary"], prereqs=["ls1"]),
                        con("Speech Modulation (Tone, Gestures, Stress, Voice)", ["Adapt speech to persuade or inform"]),
                        con("Language Analysis in Mass Media & Dictation", ["Evaluate language in newspapers, TV, and ads"]),
                    ], page=34),
                ]),
                ch("Theme 2", "Reading", 36, [
                    top("Literary & Non-Literary Genres and Themes", [
                        con("Themes: Family, Diversity, Heritage, World Cultures & Nature", ["Read stories, dramas, poems, travelogues, articles"], key="rd1"),
                        con("Inference, Central Idea & Poetic Structure", ["Distinguish salient points from personal opinions"], prereqs=["rd1"]),
                    ], page=36),
                ]),
                ch("Theme 3", "Writing", 38, [
                    top("Functional, Narrative & Creative Writing", [
                        con("Messages, Invitations, Letters (Formal & Informal) & Applications", ["Write basic notices, messages, and letters"], key="wr1"),
                        con("Paragraph Writing (200 Words), Picture Compositions & Creative Writing", ["Use linkers (firstly, then, later, finally) sequentially"], prereqs=["wr1"]),
                        con("Process Approach to Writing (Plan, Revise, Edit, Rewrite)", ["Follow multi-draft process writing"], prereqs=["wr1"]),
                    ], page=38),
                ]),
                ch("Theme 4", "Grammar and Vocabulary in Context", 40, [
                    top("Pronouns, Verbs, Tenses & Sentence Conventions", [
                        con("Pronoun Cases, Reflexive Pronouns & Pronoun-Antecedent Agreement", ["Include indefinite pronouns cleanly"], key="gr1"),
                        con("Subject-Verb Agreement & Transitive/Intransitive Verbs", ["Handle intervening phrases and clauses"], prereqs=["gr1"]),
                        con("Perfect Tenses & Consistent Tense Inflections", ["Identify inappropriate shifts in verb tense"], prereqs=["gr1"]),
                    ], page=40),
                    top("Vocabulary, Affixes & Figures of Speech", [
                        con("Context Clues, Affixes, Roots & Reference Skills", ["Determine word meanings and parts of speech"]),
                        con("Figures of Speech in Context", ["Interpret simile, metaphor, personification, alliteration"]),
                    ], page=41),
                ]),
            ],
        }],
        "Official CISCE Upper Primary English curriculum for Class VI (pages 33-41). Recommended reading list appears on page 56.",
    )

    c6_maths = build_up_file(
        6, "Mathematics", "mathematics.json",
        [{
            "slug": "mathematics", "name": "Mathematics", "start_page": 100,
            "chapters": [
                ch("Theme 1", "Number System", 101, [
                    top("Large Numbers, Whole Numbers & Integers", [
                        con("8-Digit Numbers: Indian & International Systems, Place Value & Estimation", ["Compare systems and convert length/mass units"], key="num"),
                        con("Whole Numbers, Properties & Division by Zero", ["Apply commutative, associative, distributive properties"], prereqs=["num"]),
                        con("Negative Numbers & Integers on the Number Line", ["Order and add/subtract integers on number line"], key="int", prereqs=["num"]),
                    ], page=101),
                    top("Sets, Fractions, Decimals & Playing with Numbers", [
                        con("Introduction to Sets: Finite, Infinite, Empty & Cardinality", ["Represent sets and determine cardinality"]),
                        con("Fractions & Decimal Fractions: Inter-conversion & Operations", ["Convert and solve two-step decimal word problems"], key="frac", prereqs=["num"]),
                        con("Divisibility Rules (2-11), Prime Factorisation, HCF & LCM", ["Verify LCM x HCF = product of two numbers"], key="hcf", prereqs=["num"]),
                    ], page=102),
                ]),
                ch("Theme 2", "Ratio and Proportion", 105, [
                    top("Ratios, Proportions, Percentages & Speed", [
                        con("Concept of Ratio vs Fraction & Equality of Two Ratios (Proportion)", ["Form and simplify ratios and proportions"], key="rat", prereqs=["frac"]),
                        con("Unitary Method (Direct Variation) & Percent as Fraction/100", ["Apply unitary method in daily shopping/rate problems"], prereqs=["rat"]),
                        con("Basic Speed, Distance and Time Problems", ["Compute speed, distance, time in simple contexts"], prereqs=["rat"]),
                    ], page=105),
                ]),
                ch("Theme 3", "Algebra", 107, [
                    top("Variables, Expressions & Simple Equations", [
                        con("Patterns, Constants, Variables & Unknowns", ["Generalize numerical patterns using literal letters"], key="alg"),
                        con("Algebraic Terminology, Framing & Evaluating Expressions", ["Identify terms, coefficients, polynomials, degree, like/unlike terms"], prereqs=["alg"]),
                        con("Introduction to Linear Equations in One Variable", ["Represent single-operation contexts as equations"], prereqs=["alg"]),
                    ], page=107),
                ]),
                ch("Theme 4", "Geometry", 109, [
                    top("2D & 3D Shapes and Reflection Symmetry", [
                        con("Basic 2D Elements: Lines, Rays, Angles, Triangles, Quadrilaterals & Circles", ["Identify vertex, arms, altitude, median, chord, arc, sector"], key="geo"),
                        con("Classification of Angles, Triangles, Quadrilaterals & Polygons (to Octagon)", ["Classify acute/obtuse/right/reflex; trapezium/parallelogram/rhombus"], prereqs=["geo"]),
                        con("3D Shapes (Faces, Edges, Vertices) & Nets", ["Build nets for cube, cuboid, cylinder, cone, tetrahedron"], prereqs=["geo"]),
                        con("Reflection Symmetry & Axes of Symmetry", ["Identify mirror images of 2D objects"], prereqs=["geo"]),
                    ], page=109),
                    top("Geometric Constructions", [
                        con("Constructions with Scale, Protractor & Compasses", ["Construct perpendicular bisector, 60/120 deg, angle bisectors (30/45/90 deg), circles"], ctype="activity", prereqs=["geo"]),
                    ], page=111),
                ]),
                ch("Theme 5", "Mensuration", 112, [
                    top("Perimeter, Area & Unit Conversions", [
                        con("Perimeter of Closed 2D Shapes, Rectangles & Squares", ["Deduce P = 2(l + b) and P = 4s"], prereqs=["geo"]),
                        con("Area of Rectangles and Squares & Unit Conversions", ["Convert mass, time, money, capacity units"], key="mens", prereqs=["geo"]),
                    ], page=112),
                ]),
                ch("Theme 6", "Data Handling", 114, [
                    top("Data Organization, Graphs & Central Tendency", [
                        con("Tally Tables, Pictographs (Scaling) & Bar Graphs", ["Construct and interpret pictographs and bar graphs"]),
                        con("Mean and Median (Up to 10 Observations)", ["Calculate mean and median of small datasets"]),
                    ], page=114),
                ]),
            ],
        }],
        "Official CISCE Upper Primary Mathematics curriculum for Class VI (pages 100-114).",
    )

    c6_science = build_up_file(
        6, "Science", "science.json",
        [
            {
                "slug": "physics", "name": "Science - Physics (Paper / Discipline)", "start_page": 208,
                "availability": "split_disciplines", "extensions": {"split_paper": "Physics"},
                "chapters": [
                    ch("Theme 1", "Matter", 208, [top("States of Matter", [
                        con("Composition of Matter & States (Solid, Liquid, Gas)", ["Distinguish solids, liquids, gases by shape, texture, volume"], key="p6m"),
                    ], page=208)]),
                    ch("Theme 2", "Physical Quantities and Measurement", 209, [top("Measurement of Physical Quantities", [
                        con("Measurement of Length, Mass & Time (Instruments and Units)", ["Use ruler, beam/electronic balance, stopwatch; cm/m/km/inch/ft, mg/g/kg, s/min/h"], key="p6q"),
                        con("Measurement of Temperature & Area of Regular Shapes", ["Use clinical/lab thermometers (deg C) and graph paper for area"], prereqs=["p6q"]),
                    ], page=209)]),
                    ch("Theme 3", "Force", 211, [top("Force and Friction", [
                        con("Force as Push/Pull & Effects of Force", ["Observe changes in speed, direction, shape and size"], key="p6f"),
                        con("Friction: Static, Sliding & Rolling Friction", ["Identify advantages and disadvantages of friction"], prereqs=["p6f"]),
                    ], page=211)]),
                    ch("Theme 4", "Energy", 212, [top("Simple Machines & Levers", [
                        con("Six Simple Machines & Mechanical Advantage", ["Identify lever, wheel-axle, pulley, inclined plane, wedge, screw"], key="p6sm", prereqs=["p6f"]),
                        con("Orders of Levers & Leverage Law (Load x Load arm = Effort x Effort arm)", ["Solve simple numericals on leverage"], prereqs=["p6sm"]),
                    ], page=212)]),
                    ch("Theme 5", "Light", 213, [top("Rectilinear Propagation & Shadows", [
                        con("Rectilinear Propagation of Light & Pinhole Camera", ["Explain pinhole image size factors"]),
                        con("Shadows (Umbra, Penumbra) & Eclipses", ["Explain natural lunar and solar eclipses"]),
                    ], page=213)]),
                    ch("Theme 6", "Magnetism", 214, [top("Magnets, Electromagnets & Care of Magnets", [
                        con("Magnetic Properties, Earth's Magnetic Field & Magnetization", ["Distinguish magnetic/non-magnetic materials and permanent/temporary magnets"]),
                        con("Electromagnets, Core Choice & Demagnetization", ["Explain demagnetization by heating, hammering, electricity"]),
                    ], page=214)]),
                ],
            },
            {
                "slug": "chemistry", "name": "Science - Chemistry (Paper / Discipline)", "start_page": 239,
                "availability": "split_disciplines", "extensions": {"split_paper": "Chemistry"},
                "chapters": [
                    ch("Theme 1", "Introduction to Chemistry", 239, [top("Scope and Applications of Chemistry", [
                        con("Historical Perspective, Notable Chemists & Everyday Applications", ["Explore chemistry in food, cosmetics, clothing, medicines, industries"]),
                    ], page=239)]),
                    ch("Theme 2", "Elements, Compounds and Mixtures", 241, [
                        top("Elements, Symbols & Compounds", [
                            con("Elements, First 20 Element Symbols & Molecules of Elements", ["Write symbols and atomicity of first 20 elements"], key="c6el"),
                            con("Compounds vs Mixtures & Formula Examples (H2O, CO2, CaO)", ["Contrast fixed-ratio compounds with variable-ratio mixtures"], key="c6cm", prereqs=["c6el"]),
                        ], page=241),
                        top("Separation Techniques of Mixtures", [
                            con("Sieving, Sedimentation, Decantation, Filtration, Evaporation, Magnetic & Sublimation", ["Select separation method based on physical properties"], prereqs=["c6cm"]),
                        ], page=242),
                    ]),
                    ch("Theme 3", "Matter", 243, [top("Particle Nature & Effect of Heat", [
                        con("Intermolecular Space, Cohesive Forces & Arrangement in Three States", ["Explain states via particle spacing and forces"], prereqs=["c6el"]),
                        con("Effect of Heat: Expansion, Change of State & Chemical Change", ["Distinguish thermal changes in matter"]),
                    ], page=243)]),
                    ch("Theme 4", "Water", 245, [top("Water as Solvent, Conservation & Pollution", [
                        con("Water Resources, Solute-Solvent-Solution & Water Conservation", ["Define solute, solvent, solution and prevent water pollution"]),
                    ], page=245)]),
                    ch("Theme 5", "Air and Atmosphere", 247, [top("Composition and Importance of Air", [
                        con("Air as Mixture of Gases, Percentage Composition & Uses", ["Describe roles of nitrogen, oxygen, CO2, water vapour, dust/smoke"]),
                    ], page=247)]),
                ],
            },
            {
                "slug": "biology", "name": "Science - Biology (Paper / Discipline)", "start_page": 271,
                "availability": "split_disciplines", "extensions": {"split_paper": "Biology"},
                "chapters": [
                    ch("Theme 1", "Plant Life", 271, [
                        top("The Leaf", [
                            con("Leaf Structure, Simple/Compound Leaves, Venation & Modifications", ["Study tendrils, spines, scale leaves, insectivorous plants, Bryophyllum propagation"]),
                        ], page=271),
                        top("The Flower, Fruit & Seed", [
                            con("Four Whorls of a Flower, Pollination & Fertilization", ["Contrast self vs cross pollination (wind, water, insects)"], key="b6fl"),
                            con("Fruits (Epicarp, Mesocarp, Endocarp), Seeds (Monocot/Dicot) & Germination", ["Explain conditions for germination"], prereqs=["b6fl"]),
                        ], page=272),
                    ]),
                    ch("Theme 2", "The Cell", 273, [top("Cell Organelles & Plant vs Animal Cell", [
                        con("Cell Wall, Membrane, Plastids, Nucleus, Vacuole & Cytoplasm", ["Diagram and compare plant and animal cells"], key="b6cell"),
                    ], page=273)]),
                    ch("Theme 3", "Human Body", 274, [top("Digestive, Respiratory & Circulatory Systems", [
                        con("Digestive System & Digestion of Carbs, Proteins, Fats", ["Trace organ functions"]),
                        con("Respiratory System, Breathing Mechanism & Respiratory Diseases", ["Distinguish respiration vs breathing; asthma, bronchitis, pneumonia, TB"]),
                        con("Circulatory System: Heart, Blood Components, Blood Groups (A/B/AB/O) & BP", ["Identify RBC, WBC, platelets, plasma, pulse"]),
                    ], page=274)]),
                    ch("Theme 4", "Health and Hygiene", 276, [top("Diseases and Hygiene", [
                        con("Communicable (Bacterial, Viral, Protozoal, Helminth) & Non-Communicable Diseases", ["Describe transmission modes and prevention"]),
                        con("Personal & Environmental Hygiene and Safe Waste Disposal", ["Practice clean surroundings"]),
                    ], page=276)]),
                    ch("Theme 5", "Adaptation", 277, [top("Habitat Adaptations", [
                        con("Aquatic, Desert, Mountain & Aerial Adaptations in Plants & Animals", ["Study lotus/fish, cactus/camel, pine/mountain goat, birds"], prereqs=["b6cell"]),
                    ], page=277)]),
                ],
            },
        ],
        "CISCE Upper Primary Science for Class VI is published as three separate subject frameworks (Physics, Chemistry, Biology).",
    )

    c6_sst = build_up_file(
        6, "Social Science", "social-science.json",
        [
            {
                "slug": "history-civics", "name": "History & Civics", "start_page": 140,
                "availability": "split_disciplines", "extensions": {"split_paper": "History & Civics"},
                "chapters": [
                    ch("History 1", "The River Valley Civilizations", 140, [top("Ancient River Civilizations", [
                        con("Indus Valley, Mesopotamian, Egyptian & Chinese Civilizations", ["Examine town planning, trade, occupations, art, religious beliefs & decline"], key="h6rv"),
                    ], page=140)]),
                    ch("History 2", "The Vedic Civilization", 142, [top("Early and Later Vedic Age", [
                        con("Vedas, Upanishads, Epics, Brahmavarta vs Aryavarta", ["Compare political, social, economic life, Four Ashramas & Gurukul system"], prereqs=["h6rv"]),
                    ], page=142)]),
                    ch("History 3", "Mahavira & Buddha - Great Preachers", 144, [top("Jainism and Buddhism", [
                        con("Vardhamana Mahavira, Gautama Buddha, Teachings & Comparative Study", ["Understand Ahimsa, Karma, Four Noble Truths, Eight-Fold Path, Nirvana"], prereqs=["h6rv"]),
                    ], page=144)]),
                    ch("History 4", "Rise of Kingdoms & Republicans", 145, [top("Janapadas, Mahajanapadas & Magadha", [
                        con("Vatsa, Avanti, Kosala, Magadha & Alexander's Invasion", ["Trace Bimbisara, Ajatashatru, Nandas, Chandragupta Maurya"], prereqs=["h6rv"]),
                    ], page=145)]),
                    ch("History 5", "The Mauryan Empire", 146, [top("Chandragupta, Bindusara & Ashoka", [
                        con("Indica & Arthashastra, Ashoka's Dhamma, Kalinga War & Administration", ["Analyze Pataliputra administration, edicts, art and decline"], prereqs=["h6rv"]),
                    ], page=146)]),
                    ch("History 6", "The Golden Age - Gupta Empire", 148, [top("Gupta Rulers & Cultural Achievements", [
                        con("Chandragupta I, Samudragupta, Chandragupta II & Golden Age Features", ["Explore Gupta administration, science, Aryabhatta, Kalidasa, art and education"], prereqs=["h6rv"]),
                    ], page=148)]),
                    ch("Civics 1", "Rural Local Self Government", 149, [top("Panchayati Raj Three-Tier System", [
                        con("Gram Sabha, Gram & Nyaya Panchayat, Block Samiti & Zila Parishad", ["Describe composition and functions of rural local bodies"]),
                    ], page=149)]),
                    ch("Civics 2", "Urban Local Self Government", 150, [top("Metropolitan Cities & Municipal Corporations", [
                        con("Metropolitan Cities (Kolkata, Delhi, Mumbai, Chennai), Corporations & Municipalities", ["Explain urban civic services (water, sanitation, lighting, public health)"]),
                    ], page=150)]),
                ],
            },
            {
                "slug": "geography", "name": "Geography", "start_page": 176,
                "availability": "split_disciplines", "extensions": {"split_paper": "Geography"},
                "chapters": [
                    ch("Theme 1", "Representation of Geographical Features", 176, [top("Maps, Scales & Landform Diagrams", [
                        con("Map vs Sketch/Plan/Globe, Scales, Eight Cardinal Points & Symbols", ["Distinguish map scales and directions"], key="g6m"),
                        con("Diagrams: River Meander, Tributaries, Delta, Anticline, Syncline & Block Mountain", ["Interpret landform diagrams"], prereqs=["g6m"]),
                    ], page=176)]),
                    ch("Theme 2", "Landforms", 178, [top("Mountains, Valleys, Plateaus & Plains", [
                        con("Endogenous/Exogenous Processes, Young/Old Fold, Block & Volcanic Mountains", ["Locate Rockies, Andes, Alps, Himalayas, Aravalis, Urals, Kilimanjaro, Fujiyama"], prereqs=["g6m"]),
                        con("Rift Valleys, Plateaus (Deccan, Tibet, East Africa) & Plains", ["Compare life in mountains vs plains"], prereqs=["g6m"]),
                    ], page=178)]),
                    ch("Theme 3", "Water Bodies", 180, [top("Oceans, Marginal/Inland Seas, Lakes & Rivers", [
                        con("Five Oceans, Major Marginal/Inland Seas, Lakes & Rivers of the World", ["Identify causes and prevention of water pollution"]),
                    ], page=180)]),
                    ch("Theme 4", "Agriculture", 182, [top("Agricultural Practices & Crops", [
                        con("Subsistence, Intensive, Extensive, Shifting, Commercial & Plantation Farming", ["Distinguish food vs cash crops; rice, wheat, cotton, jute, sugarcane, tea, coffee; Green Revolution"]),
                    ], page=182)]),
                    ch("Theme 5", "Minerals", 184, [top("Metallic & Non-Metallic Minerals and Mining", [
                        con("Metallic (Fe, U, Bauxite, Mn, Au, Ag, Cu) & Non-Metallic (Limestone, Mica, Coal, Petroleum)", ["Explain mining types, world/India distribution & conservation"]),
                    ], page=184)]),
                    ch("Theme 6", "Study of Continents: North America and South America", 186, [top("North & South America Regional Geography", [
                        con("North America: Location, Countries/Capitals, Physical Features & Canadian Lumbering", ["Locate major physical features on map"], prereqs=["g6m"]),
                        con("South America: Location, Countries/Capitals, Physical Features & Amazon Basin Life", ["Conduct case study of Amazon river basin"], prereqs=["g6m"]),
                    ], page=186)]),
                ],
            },
        ],
        "CISCE Upper Primary Social Studies (HCG) for Class VI comprises History & Civics (pages 140-150) and Geography (pages 176-186).",
    )

    # ==================== CLASS 7 ====================
    c7_english = build_up_file(
        7, "English", "english.json",
        [{
            "slug": "english", "name": "English (Classes VI-VIII Framework)", "start_page": 42,
            "chapters": [
                ch("Theme 1", "Listening and Speaking", 42, [
                    top("Listening Across Genres & Discourse", [
                        con("Aural/Written Comprehension of Speeches, Lectures, Debates & Discussions", ["Take notes and summarize flow of ideas"], key="l7"),
                        con("Multimedia Presentations, Media Critique & Speech Modulation", ["Use graphics, sound, tone, gestures, voice modulation"], prereqs=["l7"]),
                    ], page=42),
                ]),
                ch("Theme 2", "Reading", 44, [
                    top("Analysis of Literary & Non-Literary Texts", [
                        con("Central Ideas, Textual Evidence, Vocabulary & Tone/Mood", ["Deconstruct structure and question author's viewpoint"]),
                    ], page=44),
                ]),
                ch("Theme 3", "Writing", 46, [
                    top("Process Writing Across Styles & Registers", [
                        con("Messages, Invitations, Letters, Notices, Posters & Stories/Poems (200-250 Words)", ["Use linkers (however, therefore) and sensory language"]),
                    ], page=46),
                ]),
                ch("Theme 4", "Grammar and Vocabulary in Context", 48, [
                    top("Clauses, Voice, Figurative Language & Vocabulary", [
                        con("Phrases vs Clauses in Simple, Compound & Complex Sentences", ["Analyze sentence types"]),
                        con("Active and Passive Voice Transformations", ["Transform sentences across voices"]),
                        con("Synonyms, Antonyms, Analogies, Literary Allusions & Figurative Language", ["Apply irony, pun, personification, alliteration, metaphor, simile, assonance, onomatopoeia"]),
                    ], page=48),
                ]),
            ],
        }],
        "Official CISCE Upper Primary English curriculum for Class VII (pages 42-48).",
    )

    c7_maths = build_up_file(
        7, "Mathematics", "mathematics.json",
        [{
            "slug": "mathematics", "name": "Mathematics", "start_page": 115,
            "chapters": [
                ch("Theme 1", "Number System", 116, [
                    top("Integers, Rational Numbers, Decimals, Exponents & Sets", [
                        con("Multiplication & Division of Integers and Closure/Distributive Properties", ["Solve multi-operation integer word problems"], key="m7i"),
                        con("Rational Numbers: Number Line, Operations & Decimal Representation", ["Operate on rational numbers and decimal fractions"], key="m7r", prereqs=["m7i"]),
                        con("Fractions as Operators, Reciprocals & Mixed Operations", ["Visualize fraction multiplication/division"], prereqs=["m7r"]),
                        con("Exponents (Natural Number Powers) & Laws of Exponents", ["Apply exponent laws in daily life problems"], prereqs=["m7r"]),
                        con("Equal, Equivalent, Universal Sets & Cardinality", ["Classify sets and compute cardinal numbers"]),
                    ], page=116),
                ]),
                ch("Theme 2", "Ratio and Proportion", 118, [top("Commercial Arithmetic & Speed", [
                    con("Ratio/Proportion Revision, Unitary Method & Percentage Conversion", ["Convert fractions and decimals to percentages"], key="m7p", prereqs=["m7r"]),
                    con("Profit & Loss (Single Transaction), Simple Interest & Speed-Distance-Time", ["Calculate simple interest in complete years"], prereqs=["m7p"]),
                ], page=118)]),
                ch("Theme 3", "Algebra", 119, [top("Expressions, Equations & Inequalities", [
                    con("Algebraic Terminology & Addition/Subtraction of Integral-Coefficient Expressions", ["Generate expressions in one or two variables"], key="m7a"),
                    con("Two-Operation Linear Equations & Simple Inequalities (<, >) in One Variable", ["Solve contextual equations and simple inequalities"], prereqs=["m7a"]),
                ], page=119)]),
                ch("Theme 4", "Geometry", 120, [
                    top("Angles, Parallel Lines, Triangles & Pythagoras Verification", [
                        con("Angle Pairs & Parallel Lines Cut by a Transversal", ["Verify alternate, corresponding, interior/exterior angle relations"], key="m7g"),
                        con("Triangle Angle Sum, Exterior Angle Property & Pythagoras Theorem Verification", ["Verify right-triangle side relations"], prereqs=["m7g"]),
                    ], page=120),
                    top("Symmetry, 3D-to-2D, Congruence & Constructions", [
                        con("Rotational Symmetry (90/120/180 deg) & 3D Nets/Visual Mapping", ["Count vertices, edges, faces and map spaces"], prereqs=["m7g"]),
                        con("Congruence Criteria & Construction of Parallel Lines and Triangles", ["Construct triangles from SSS, SAS, ASA conditions"], ctype="activity", prereqs=["m7g"]),
                    ], page=121),
                ]),
                ch("Theme 5", "Mensuration", 122, [top("Circumference & Areas of Plane Figures", [
                    con("Circumference of Circle & Area of Square, Rectangle, Triangle, Parallelogram, Circle & Rings", ["Calculate area of combined plane figures"], prereqs=["m7g"]),
                ], page=122)]),
                ch("Theme 6", "Data Handling", 123, [top("Mean, Median, Mode, Bar Graphs & Experimental Chance", [
                    con("Mean, Median and Mode of Ungrouped Data & Bar Graphs", ["Construct bar graphs and interpret central tendency"]),
                    con("Feel of Probability Through Coin and Die Experiments", ["Tabulate frequencies and observe randomness"]),
                ], page=123)]),
            ],
        }],
        "Official CISCE Upper Primary Mathematics curriculum for Class VII (pages 115-123).",
    )

    c7_science = build_up_file(
        7, "Science", "science.json",
        [
            {
                "slug": "physics", "name": "Science - Physics (Paper / Discipline)", "start_page": 215,
                "availability": "split_disciplines", "extensions": {"split_paper": "Physics"},
                "chapters": [
                    ch("Theme 1", "Physical Quantities and Measurement", 215, [top("Volume, Area, Density & Speed", [
                        con("3D Volume, Irregular Area on Graph Paper, Density Formula & Speed Formula", ["Solve simple numericals on density and speed"], key="p7q"),
                    ], page=215)]),
                    ch("Theme 2", "Force and Pressure: Motion", 216, [top("Motion Types & Mass vs Weight", [
                        con("Translatory, Circulatory, Oscillatory, Repetitive & Random Motion; Uniform/Non-Uniform", ["Calculate average speed"], prereqs=["p7q"]),
                        con("Concept of Weight & Differences Between Mass and Weight", ["Distinguish gravitational weight from inertial mass"]),
                    ], page=216)]),
                    ch("Theme 3", "Energy", 217, [top("Forms, Inter-conversion & Conservation", [
                        con("Energy Units (Joule, Calorie), Energy Forms & Law of Conservation of Energy", ["Trace inter-conversion in real-world examples"]),
                    ], page=217)]),
                    ch("Theme 4", "Light Energy", 218, [top("Reflection, Plane Mirror & Colours", [
                        con("Laws of Reflection, Plane Mirror Ray Diagram & Lateral Inversion", ["Verify image distance, size, and lateral inversion"]),
                        con("Speed of Light (3x10^8 m/s), Primary Colours (RGB), Addition & Subtraction", ["Explain appearance of object colours"]),
                    ], page=218)]),
                    ch("Theme 5", "Heat", 219, [top("Temperature Scales, Effects & Heat Transfer", [
                        con("Heat Units (J, cal), Temperature Scales (C, F, K) & Effects of Heat", ["Observe thermal expansion and state change"]),
                        con("Conduction, Convection, Radiation & Thermos Flask", ["Apply thermal conductors and insulators"]),
                    ], page=219)]),
                    ch("Theme 6", "Sound", 220, [top("Sound Propagation & Characteristics", [
                        con("Longitudinal Waves, Amplitude-Loudness, Frequency, Reflection & Medium Speed", ["Compare sound speed across solids, liquids, gases"]),
                    ], page=220)]),
                    ch("Theme 7", "Electricity and Magnetism", 221, [top("Electromagnets & Electric Circuits", [
                        con("Law of Magnetism, Repulsion Test & Electric Bell", ["Explain electromagnet operation"]),
                        con("Current, Cell, Resistors, Circuit Symbols & Series/Parallel Circuits", ["Distinguish good and bad conductors"]),
                    ], page=221)]),
                ],
            },
            {
                "slug": "chemistry", "name": "Science - Chemistry (Paper / Discipline)", "start_page": 248,
                "availability": "split_disciplines", "extensions": {"split_paper": "Chemistry"},
                "chapters": [
                    ch("Theme 1", "Matter and its Composition", 248, [top("Mass, Volume & Composition", [
                        con("Definition and Composition of Matter", ["Explain mass and space occupancy"], key="c7m"),
                    ], page=248)]),
                    ch("Theme 2", "Physical and Chemical Changes", 249, [top("Classification of Changes", [
                        con("Physical vs Chemical Changes, State Changes & Energy Changes", ["Classify changes by new product formation and reversibility"], prereqs=["c7m"]),
                    ], page=249)]),
                    ch("Theme 3", "Elements, Compounds and Mixtures", 250, [top("Mixture Types & Advanced Separation", [
                        con("Homogeneous vs Heterogeneous Mixtures (Solid-Solid/Liquid, Liquid-Liquid)", ["Distinguish mixtures and compounds chemically"], key="c7mix", prereqs=["c7m"]),
                        con("Evaporation, Distillation, Separating Funnel, Sublimation, Fractional Distillation & Paper Chromatography", ["Explain principle behind each separation"], prereqs=["c7mix"]),
                    ], page=250)]),
                    ch("Theme 4", "Atomic Structure", 252, [top("Atoms, Molecules, Radicals, Atomicity & Valency", [
                        con("Atoms, Molecules, Charged Radicals, Atomicity (Mono/Di/Tri/Polyatomic) & Valency", ["Associate symbols and valency of first 20 elements"], key="c7at", prereqs=["c7m"]),
                    ], page=252)]),
                    ch("Theme 5", "Language of Chemistry", 253, [top("Chemical Reactions & Word Equations", [
                        con("Observable Indicators of Reaction & Writing Word Equations", ["Identify colour/state/smell/gas/precipitate/heat changes"], prereqs=["c7at"]),
                    ], page=253)]),
                    ch("Theme 6", "Metals and Non-Metals", 254, [top("Properties, Rusting & Metalloids", [
                        con("Metals, Non-Metals, Metalloids (Si, Ge, Sb, W) & Uses", ["Compare lustre, conductivity, malleability, ductility, sonority"], prereqs=["c7at"]),
                        con("Rusting of Iron and Prevention (Galvanization, Tinning, Chrome Plating)", ["Explain exclusion of air and moisture"]),
                    ], page=254)]),
                    ch("Theme 7", "Air and Atmosphere", 256, [top("Oxygen, Combustion, Acid Rain & Air Quality", [
                        con("Oxygen Properties, Combustion Mass Change & Non-Metal/Metal Oxides", ["Write word equations for C, S, P, Na, K, Ca, Mg with oxygen; distinguish respiration/combustion/rusting"], prereqs=["c7at"]),
                        con("Acid Rain Products and Air Quality", ["Identify environmental effects of acid rain"]),
                    ], page=256)]),
                ],
            },
            {
                "slug": "biology", "name": "Science - Biology (Paper / Discipline)", "start_page": 278,
                "availability": "split_disciplines", "extensions": {"split_paper": "Biology"},
                "chapters": [
                    ch("Theme 1", "Tissue", 278, [
                        top("Plant Tissues", [
                            con("Meristematic & Permanent Plant Tissues (Parenchyma, Collenchyma, Sclerenchyma, Xylem, Phloem)", ["Locate and describe basic functions"], key="b7t"),
                        ], page=278),
                        top("Animal Tissues", [
                            con("Epithelial, Connective, Muscular (Striated, Unstriated, Cardiac) & Nerve Tissue (Neuron)", ["Identify tissue locations and functions"], prereqs=["b7t"]),
                        ], page=279),
                    ]),
                    ch("Theme 2", "Kingdom Classification", 280, [top("Five Kingdoms & Invertebrate Phyla", [
                        con("Monera (Bacteria), Protista (Amoeba), Fungi (Mould), Plantae & Animalia", ["Study useful/harmful microbes and Amoeba life processes"]),
                        con("Vertebrates & 9 Major Invertebrate Phyla (Porifera to Echinodermata)", ["Identify two characteristics and two examples each"]),
                    ], page=280)]),
                    ch("Theme 3", "Plant Life", 281, [top("Photosynthesis & Plant Respiration", [
                        con("Photosynthesis: Factors, Significance & Demonstration Setup", ["Test light, CO2, chlorophyll requirements"]),
                        con("Aerobic & Anaerobic Respiration in Plants (Word Equations) vs Photosynthesis", ["Contrast respiration and photosynthesis"]),
                    ], page=281)]),
                    ch("Theme 4", "Human Body", 283, [top("Excretory & Nervous Systems", [
                        con("Renal Excretory System (Kidneys, Ureter, Bladder, Urethra), Sweat/Lungs & Disorders", ["Understand filtration and kidney stones/UTI"]),
                        con("Nervous System: Brain (Cerebrum, Cerebellum, Medulla Oblongata), Spinal Cord & Nerves", ["Describe structure and basic functions"]),
                    ], page=283)]),
                    ch("Theme 5", "Health and Hygiene", 284, [top("Allergies", [
                        con("Allergens, Entry Routes, Symptoms, Seasonal vs Perennial Allergies & Care", ["Identify common allergens and precautions"]),
                    ], page=284)]),
                ],
            },
        ],
        "CISCE Upper Primary Science for Class VII is published as three separate subject frameworks (Physics, Chemistry, Biology).",
    )

    c7_sst = build_up_file(
        7, "Social Science", "social-science.json",
        [
            {
                "slug": "history-civics", "name": "History & Civics", "start_page": 151,
                "availability": "split_disciplines", "extensions": {"split_paper": "History & Civics"},
                "chapters": [
                    ch("History 1", "Medieval Europe - Rise and Spread of Christianity", 151, [top("Early Christianity & Medieval Europe", [
                        con("Teachings of Jesus, Emperor Constantine & Constantinople", ["Trace Roman conquest of Palestine and spread of Christianity"], key="h7c"),
                        con("Decline of Rome, Barbarian Invasions, Byzantium, Crusades & Monasteries", ["Assess impact of Crusades and monasteries in Europe"], prereqs=["h7c"]),
                    ], page=151)]),
                    ch("History 2", "Rise and Spread of Islam", 153, [top("Prophet Mohammad, Caliphate & Dynasties", [
                        con("Birth of Islam, Five Pillars, Hijrat, Caliphate, Umayyad & Abbasid Dynasties", ["Trace emergence in Arabia and cultural spread"], prereqs=["h7c"]),
                    ], page=153)]),
                    ch("History 3", "The Delhi Sultanate", 154, [top("Five Dynasties, Administration & Case Study", [
                        con("Turkish Invasions & Five Dynasties of Delhi Sultanate", ["Compare Khaljis and Tughlaqs; study court, administration & architecture"], key="h7ds"),
                    ], page=154)]),
                    ch("History 4", "The Vijayanagar and Bahamani Kingdoms", 156, [top("South Indian Medieval Kingdoms", [
                        con("Krishnadeva Raya, Mahmud Gawan, Administration, Hampi & Gol Gumbaz", ["Trace disintegration of Tughlaq empire and Southern kingdoms"], prereqs=["h7ds"]),
                    ], page=156)]),
                    ch("History 5", "The Mughal Empire", 157, [top("Babur to Aurangzeb & Decline", [
                        con("First Battle of Panipat, Babur, Humayun & Sher Shah Suri", ["Examine Sher Shah's administrative reforms"], prereqs=["h7ds"]),
                        con("Akbar's Policies, Jahangir, Shah Jahan's Architecture, Aurangzeb & Decline", ["Analyze Din-e-Illahi, Rajput policy, Deccan policy"], prereqs=["h7ds"]),
                    ], page=157)]),
                    ch("History 6", "Making of Composite Culture", 159, [top("Bhakti and Sufi Movements", [
                        con("Kabir, Guru Nanak, Shankara, Jnaneshwar, Alvars, Nayanars & Sufi Saints", ["Analyze social impact and shared humanist values"]),
                    ], page=159)]),
                    ch("Civics 1", "The Constitution of India", 160, [top("Constituent Assembly & Preamble", [
                        con("Meaning of Constitution, Constituent Assembly, Preamble & Ideals", ["Explain Sovereign, Socialist, Secular, Democratic, Republic, Justice, Liberty, Equality, Fraternity"], key="c7c"),
                    ], page=160)]),
                    ch("Civics 2", "Directive Principles of State Policy", 161, [top("Welfare State & DPSP", [
                        con("Welfare State Features, General & Gandhian DPSPs vs Fundamental Rights", ["Contrast justiciable rights with directive principles"], prereqs=["c7c"]),
                    ], page=161)]),
                ],
            },
            {
                "slug": "geography", "name": "Geography", "start_page": 187,
                "availability": "split_disciplines", "extensions": {"split_paper": "Geography"},
                "chapters": [
                    ch("Theme 1", "Representation of Geographical Features", 187, [top("Topographical Sheet Colours, Scales & Symbols", [
                        con("Toposheet Colours, RF & Linear Scales, Distance Measurement & Survey Symbols", ["Measure straight and curved map distances"], key="g7t"),
                    ], page=187)]),
                    ch("Theme 2", "Atmosphere", 188, [top("Layers, Greenhouse Effect & Global Warming", [
                        con("Composition & Structure (Troposphere to Exosphere) and Ozone Layer", ["Identify atmospheric layers"], key="g7a"),
                        con("Greenhouse Effect, Ozone Depletion Causes & Global Warming Impacts", ["Examine mitigation steps"], prereqs=["g7a"]),
                    ], page=188)]),
                    ch("Theme 3", "Weather and Climate", 189, [top("Elements, Instruments & Isolines", [
                        con("Weather vs Climate, Six Weather Elements, Weather Instruments, Isohyets & Isotherms", ["Explain thermometer, barometer, hygrometer, anemometer, rain gauge"], prereqs=["g7a"]),
                    ], page=189)]),
                    ch("Theme 4", "Weathering and Soil Formation", 190, [top("Rocks, Weathering & Soil Profile", [
                        con("Igneous, Sedimentary & Metamorphic Rocks; Mechanical, Chemical & Biological Weathering", ["Explain soil profile and soil conservation methods"]),
                    ], page=190)]),
                    ch("Theme 5", "Industries", 191, [top("Industrial Classification, Location & Pollution", [
                        con("Large/Small/Cottage/Agro Industries, Location Factors & Major World Industries", ["Locate Iron-Steel, Cotton, IT, Sugar, Shipbuilding, Fishing, Auto hubs; prevention of pollution"]),
                    ], page=191)]),
                    ch("Theme 6", "Energy and Power Resources", 192, [top("Renewable, Non-Renewable & Hydroelectric Projects", [
                        con("Solar, Wind, Hydro vs Coal & Petroleum; Major Indian Hydel Projects", ["Map Indian hydroelectric projects and discuss conservation"]),
                    ], page=192)]),
                    ch("Theme 7", "Study of Continents: Europe, Africa, Australia and Antarctica", 193, [top("Four Continents & Regional Case Studies", [
                        con("Europe (Swiss Tourism), Africa (Ghana Cocoa), Australia (Sheep Rearing) & Antarctica", ["Locate countries, physical features & Antarctica human-void zone"], prereqs=["g7t"]),
                    ], page=193)]),
                ],
            },
        ],
        "CISCE Upper Primary Social Studies (HCG) for Class VII comprises History & Civics (pages 151-162) and Geography (pages 187-193).",
    )

    # ==================== CLASS 8 ====================
    c8_english = build_up_file(
        8, "English", "english.json",
        [{
            "slug": "english", "name": "English (Classes VI-VIII Framework)", "start_page": 49,
            "chapters": [
                ch("Theme 1", "Listening and Speaking", 49, [top("Academic Discourse, Note-Making & Presentations", [
                    con("Note-Taking from Lectures/Talks & Collaborative Discussions", ["Critique media language and adapt speech modulation"]),
                    con("Multimedia Presentations on Social Issues", ["Present planned oral discourses to an audience"]),
                ], page=49)]),
                ch("Theme 2", "Reading", 51, [top("Critical Evaluation & Literature Appreciation", [
                    con("Theme Development, Character Motivation, Suspense/Humour & Film vs Text Comparison", ["Evaluate socio-political context and myths/translations"], page=51),
                    con("Recommended Classic & Contemporary Literature Reading List (Class VIII)", ["Engage with longer novels and classic prose/poetry"], page=56),
                ], page=51)]),
                ch("Theme 3", "Writing", 53, [top("Coherent & Argumentative Composition (250-300 Words)", [
                    con("Formal/Informal Letters, Notices, Posters, Advertisements, Diary, Articles, Reports & Stories", ["Defend arguments logically using process writing"]),
                ], page=54)]),
                ch("Theme 4", "Grammar and Vocabulary in Context", 55, [top("Clause Analysis, Sentence Transformation & Registers", [
                    con("Phrases vs Clauses, Main & Subordinate Clause Analysis", ["Classify subordinate clauses accurately"]),
                    con("Transformation of Simple, Compound & Complex Sentences", ["Convert sentence structures in context"]),
                    con("Idioms, Figures of Speech & Digital/Print Register Vocabulary", ["Apply context-specific vocabulary and assess sources"]),
                ], page=55)]),
            ],
        }],
        "Official CISCE Upper Primary English curriculum for Class VIII (pages 49-56).",
    )

    c8_maths = build_up_file(
        8, "Mathematics", "mathematics.json",
        [{
            "slug": "mathematics", "name": "Mathematics", "start_page": 124,
            "chapters": [
                ch("Theme 1", "Number System", 125, [
                    top("Rational Numbers, Exponents, Roots, Playing with Numbers & Sets", [
                        con("Properties of Rational Numbers, Number Line & Density Property", ["Insert rational numbers between two given rationals"], key="m8r"),
                        con("Laws of Exponents with Integral Powers", ["Compute with negative and zero exponents"], prereqs=["m8r"]),
                        con("Squares, Square Roots (Factor & Division to 4 Digits / 2 Decimals), Cubes & Cube Roots", ["Find cube roots by factor method to 3 digits"], prereqs=["m8r"]),
                        con("Generalized Form (100a+10b+c) & Deducing Divisibility Tests (2,3,5,9,10)", ["Solve letter-digit puzzles"]),
                        con("Set Operations: Union, Intersection, Disjoint Sets & Complement", ["Perform set operations"]),
                    ], page=125),
                ]),
                ch("Theme 2", "Ratio and Proportion", 126, [top("Commercial Maths, Compound Interest & Variation", [
                    con("Percentages, Profit/Loss, Overhead Expenses, Discount & Tax", ["Solve multi-step commercial arithmetic problems"], key="m8p", prereqs=["m8r"]),
                    con("Simple vs Compound Interest (Up to 3 Years / 3 Half-Yearly Steps)", ["Arrive at CI formula through patterns"], prereqs=["m8p"]),
                    con("Direct & Inverse Variations and Time & Work Problems", ["Solve direct/inverse word problems"], prereqs=["m8p"]),
                ], page=126)]),
                ch("Theme 3", "Algebra", 127, [top("Algebraic Identities, Factorisation & Linear Equations", [
                    con("Multiplication/Division of Expressions & Algebraic Identities ((a+-b)^2, a^2-b^2)", ["Expand and apply standard identities"], key="m8a"),
                    con("Factorisation (Common Factor, Identities, (x+a)(x+b)) & Inequality Properties", ["Factorise quadratic expressions"], prereqs=["m8a"]),
                    con("Linear Equations in One Variable (Contextual Multiplication/Division Problems)", ["Avoid common algebraic errors in solving equations"], prereqs=["m8a"]),
                ], page=127)]),
                ch("Theme 4", "Geometry", 130, [top("Quadrilaterals, Euler's Formula, Constructions & Circle", [
                    con("Angle Sum & Parallelogram/Rectangle/Rhombus/Square Properties", ["Verify side, angle, diagonal properties"], key="m8g"),
                    con("2D-3D Nested Shapes, Nets & Euler's Formula (F+V-E=2)", ["Verify Euler's relation for prisms, pyramids, platonic solids"], prereqs=["m8g"]),
                    con("Construction of Quadrilaterals (Given Sides, Diagonals & Angles)", ["Construct quadrilaterals uniquely"], ctype="activity", prereqs=["m8g"]),
                    con("Reflection Symmetry & Circle Terms (Arc, Chord, Sector, Segment)", ["Identify circle parts"], prereqs=["m8g"]),
                ], page=130)]),
                ch("Theme 5", "Mensuration", 131, [top("Area of Polygons & Surface Area/Volume of Solids", [
                    con("Area of Trapezium, General Polygon & Semi-Circle", ["Decompose polygons into triangles/trapeziums"], prereqs=["m8g"]),
                    con("TSA, CSA & Volume/Capacity of Cube, Cuboid & Cylinder", ["Solve volume and capacity problems"], prereqs=["m8g"]),
                ], page=131)]),
                ch("Theme 6", "Data Handling", 133, [top("Grouped Data, Pie Charts & Probability", [
                    con("Grouping Ungrouped Data, Bar Graphs & Simple Pie Charts", ["Represent grouped data visually"]),
                    con("Generalizing Probability from Coin/Dice Experiments to Real Life", ["Estimate chance in everyday events"]),
                ], page=133)]),
            ],
        }],
        "Official CISCE Upper Primary Mathematics curriculum for Class VIII (pages 124-134).",
    )

    c8_science = build_up_file(
        8, "Science", "science.json",
        [
            {
                "slug": "physics", "name": "Science - Physics (Paper / Discipline)", "start_page": 223,
                "availability": "split_disciplines", "extensions": {"split_paper": "Physics"},
                "chapters": [
                    ch("Theme 1", "Matter", 223, [top("Kinetic Theory & Change of State", [
                        con("Kinetic Theory of Matter & Energy Content of States", ["Relate molecular motion to states of matter"], key="p8m"),
                        con("Change of State: Boiling, Vaporization, Melting, Evaporation, Sublimation, Deposition & Freezing", ["Interpret change-of-state diagrams"], prereqs=["p8m"]),
                    ], page=223)]),
                    ch("Theme 2", "Physical Quantities and Measurement", 225, [top("Density of Irregular Solids/Fluids & Floatation", [
                        con("Eureka Can & Measuring Cylinder Density; Floatation Principle", ["Compare densities across solid, liquid, gas and predict sinking/floating"], prereqs=["p8m"]),
                    ], page=225)]),
                    ch("Theme 3", "Force and Pressure", 226, [top("Moment of Force & Pressure in Solids/Fluids/Gases", [
                        con("Turning Effect (Moment of Force) & Pressure (P = F/A)", ["Calculate moment and solid pressure"], key="p8f"),
                        con("Liquid Pressure & Atmospheric Pressure (Qualitative)", ["Explain hydrostatic and atmospheric effects"], prereqs=["p8f"]),
                    ], page=226)]),
                    ch("Theme 4", "Energy", 228, [top("Work, Kinetic/Potential Energy & Power", [
                        con("Work (Joule), Kinetic Energy, Gravitational Potential Energy & Energy vs Power", ["Compute KE and PE numericals (g=10 m/s^2) and transformations"], prereqs=["p8f"]),
                    ], page=228)]),
                    ch("Theme 5", "Light Energy", 230, [top("Refraction, Curved Mirrors & Dispersion", [
                        con("Refraction of Light & Real-Life Examples", ["Explain refraction qualitatively"], key="p8l"),
                        con("Concave & Convex Mirrors: Terms, Ray Diagrams (Real/Virtual) & White Light Dispersion", ["Locate focus, centre of curvature, principal axis and draw ray diagrams"], prereqs=["p8l"]),
                    ], page=230)]),
                    ch("Theme 6", "Heat Transfer", 232, [top("Boiling vs Evaporation & Thermal Expansion", [
                        con("Boiling vs Evaporation; Linear, Superficial & Volume Thermal Expansion", ["Compare expansivity of solids, liquids, gases in daily applications"], prereqs=["p8m"]),
                    ], page=232)]),
                    ch("Theme 7", "Sound", 233, [top("Pitch, Frequency, Loudness & Musical Instruments", [
                        con("Pitch-Frequency (Wind, String, Membrane Instruments), Monotone & Loudness in Decibels", ["Relate amplitude to decibel loudness and frequency to pitch"]),
                    ], page=233)]),
                    ch("Theme 8", "Electricity", 234, [top("Household Electricity & Static Electricity", [
                        con("kWh Consumption, Live/Neutral/Earth Wires, Fuses, MCBs & Battery Series", ["Identify domestic wiring safety components and dangers of electricity"]),
                        con("Static Electricity: Charge Conservation, Conduction, Induction, Gold Leaf Electroscope & Lightning Conductor", ["Explain charging methods and lightning protection"]),
                    ], page=234)]),
                ],
            },
            {
                "slug": "chemistry", "name": "Science - Chemistry (Paper / Discipline)", "start_page": 258,
                "availability": "split_disciplines", "extensions": {"split_paper": "Chemistry"},
                "chapters": [
                    ch("Theme 1", "Matter", 258, [top("Kinetic Molecular Theory & Conservation of Mass", [
                        con("Kinetic Molecular Postulates & Law of Conservation of Mass", ["Explain phase change and mass conservation"]),
                    ], page=258)]),
                    ch("Theme 2", "Physical and Chemical Changes", 259, [top("Classification Review", [
                        con("Classification of Physical and Chemical Changes with Examples", ["Consolidate earlier classification skills"]),
                    ], page=259)]),
                    ch("Theme 3", "Elements, Compounds and Mixtures", 260, [top("Separation Principles Review", [
                        con("Review of Elements, Compounds, Mixtures & Separation Principles", ["Explain physical property basis for separation"]),
                    ], page=260)]),
                    ch("Theme 4", "Atomic Structure", 261, [top("Subatomic Particles, Atomic & Mass Number", [
                        con("Electrons, Protons, Neutrons, Nucleus, Atomic Number & Mass Number", ["Describe nuclear and extra-nuclear structure"], key="c8at"),
                    ], page=261)]),
                    ch("Theme 5", "Language of Chemistry", 262, [top("Formulae & Balancing Chemical Equations", [
                        con("Chemical Formulae, Writing & Balancing Equations via Conservation of Mass", ["Identify information and limitations of chemical equations"], key="c8eq", prereqs=["c8at"]),
                    ], page=262)]),
                    ch("Theme 6", "Chemical Reactions", 263, [top("Reaction Types, Reactivity Series & Oxides", [
                        con("Combination, Decomposition, Displacement, Double Displacement & Reactivity Series", ["Predict metal displacement reactions"], key="c8rx", prereqs=["c8eq"]),
                        con("Endothermic/Exothermic, Neutralization & Classification of Oxides (Acidic/Basic/Amphoteric/Neutral)", ["Identify ZnO, PbO as amphoteric oxides"], prereqs=["c8rx"]),
                    ], page=263)]),
                    ch("Theme 7", "Hydrogen", 265, [top("Preparation, Properties, Redox & Bosch Process", [
                        con("Lab Preparation (Zn + Dilute Acid), Water Electrolysis, Bosch's Process & Uses", ["Explain preference for Zn and exclusion of HNO3"], prereqs=["c8rx"]),
                        con("Oxidation and Reduction (Hydrogen Context)", ["Identify oxidizing and reducing processes"], prereqs=["c8rx"]),
                    ], page=265)]),
                    ch("Theme 8", "Water", 266, [top("Solutions, Water of Crystallisation & Hard Water", [
                        con("Universal Solvent; Unsaturated, Saturated, Supersaturated; Suspensions & Colloids", ["Compare true solutions, colloids, suspensions"], key="c8w"),
                        con("Hydrated/Anhydrous/Hygroscopic Salts & Metal Reactions with Water/Steam", ["Write equations for metals with cold/hot water and steam"], prereqs=["c8rx", "c8w"]),
                        con("Hard & Soft Water and Softening Methods (Boiling & Washing Soda)", ["Contrast temporary and permanent hardness removal"], prereqs=["c8w"]),
                    ], page=266)]),
                    ch("Theme 9", "Carbon and its Compounds", 267, [top("Allotropes of Carbon & Carbon Dioxide", [
                        con("Crystalline (Diamond, Graphite) & Amorphous (Coke, Coal, Soot) Allotropes", ["Relate structure to uses"], prereqs=["c8at"]),
                        con("Laboratory Preparation, Physical & Chemical Properties of CO2", ["Describe preparation and properties of carbon dioxide"], prereqs=["c8rx"]),
                    ], page=267)]),
                ],
            },
            {
                "slug": "biology", "name": "Science - Biology (Paper / Discipline)", "start_page": 285,
                "availability": "split_disciplines", "extensions": {"split_paper": "Biology"},
                "chapters": [
                    ch("Theme 1", "Transport of Food and Minerals in Plants", 285, [top("Plant Transport & Mineral Nutrition", [
                        con("Diffusion, Osmosis, Semipermeable Membrane, Active Transport & Transpiration", ["Explain factors affecting transpiration"]),
                        con("Xylem & Phloem Structure/Function and Macro/Micro-Nutrients", ["Identify three mineral deficiency diseases"]),
                    ], page=285)]),
                    ch("Theme 2", "Reproduction in Plants and Animals", 287, [top("Asexual/Sexual Plant Reproduction & Human Reproduction", [
                        con("Binary Fission, Budding, Fragmentation, Spore Formation, Vegetative Propagation & Tissue Culture", ["Describe asexual methods"]),
                        con("Sexual Reproduction in Flowers (Pollination & Fertilization) & Human Male/Female Organs", ["Explain artificial pollination and reproductive organs"]),
                    ], page=287)]),
                    ch("Theme 3", "Ecosystems", 289, [top("Biotic/Abiotic Interactions & Forest Ecosystem", [
                        con("Producers, Consumers, Decomposers, Food Chain, Food Web & Pyramid of Numbers", ["Explore symbiosis, parasitism, predation and forest flora/fauna"]),
                    ], page=289)]),
                    ch("Theme 4", "Human Body - Endocrine, Circulatory and Nervous Systems", 290, [
                        top("Endocrine System & Adolescence", [
                            con("Exocrine vs Endocrine Glands (Thyroid, Adrenal, Pancreas, Pituitary)", ["Tabulate gland, location, hormone, function"]),
                            con("Adolescence Changes, Personal Hygiene & Stress Management", ["Discuss yoga, meditation, sports, time management"]),
                        ], page=290),
                        top("Circulatory & Nervous Systems", [
                            con("Heart Internal Structure, Double Circulation, Blood Groups, Cardiac Conditions & Lymphatic System", ["Identify universal donor/acceptor, aorta, vena cava, pacemaker"]),
                            con("Sensory/Motor/Mixed Nerves, CNS Parts & Reflex Action", ["Trace stimulus-receptor-impulse-effector reflex arc"]),
                        ], page=291),
                    ]),
                    ch("Theme 5", "Health and Hygiene", 292, [top("Communicable Diseases, Vaccination, Substance Abuse & First Aid", [
                        con("Influenza, Measles, Malaria, Dengue, Chikungunya, HIV & Vaccination vs Immunization", ["Define vectors and prevention"]),
                        con("Harmful Effects of Tobacco, Alcohol, Drugs & First Aid Procedures", ["Describe first aid for burns, fractures, poisoning, snake bite"]),
                    ], page=292)]),
                    ch("Theme 6", "Food Production", 294, [top("Microbes, Agriculture, Horticulture & Animal Husbandry", [
                        con("Beneficial Bacteria & Fungi (Yeast, Mushrooms), Indian Crops, Organic Farming & Green/White Revolutions", ["Identify horticulture, poultry, pisciculture, sericulture, apiculture"]),
                    ], page=294)]),
                ],
            },
        ],
        "CISCE Upper Primary Science for Class VIII is published as three separate subject frameworks (Physics, Chemistry, Biology).",
    )

    c8_sst = build_up_file(
        8, "Social Science", "social-science.json",
        [
            {
                "slug": "history-civics", "name": "History & Civics", "start_page": 163,
                "availability": "split_disciplines", "extensions": {"split_paper": "History & Civics"},
                "chapters": [
                    ch("History 1", "A Period of Transition", 163, [top("Renaissance, Industrial Revolution & Imperialism", [
                        con("Primary/Secondary Sources, Renaissance, Reformation & Voyages", ["Understand transition from Medieval to Modern Age"], key="h8t"),
                        con("Industrial Revolution (England, Inventions, Impacts) & Imperialism in South Asia", ["Analyze causes and colonial impacts"], prereqs=["h8t"]),
                    ], page=163)]),
                    ch("History 2", "The Growth of Nationalism", 165, [top("French Revolution, American Independence & Civil War", [
                        con("French Revolution & Napoleon Bonaparte", ["Examine Liberty, Equality, Fraternity ideals"], prereqs=["h8t"]),
                        con("American War of Independence & Civil War (Abraham Lincoln)", ["Trace birth of USA and Gettysburg Address"], prereqs=["h8t"]),
                    ], page=165)]),
                    ch("History 3", "India in the 18th Century", 166, [top("Decline of Mughals & Regional Kingdoms", [
                        con("Decline of Mughal Empire & Rise of Hyderabad, Awadh, Bengal, Rajputs, Sikhs, Mysore, Marathas", ["Analyze later Mughals and independent states"], key="h818"),
                    ], page=166)]),
                    ch("History 4", "Traders to Rulers", 167, [top("British Conquest & Expansionist Policies", [
                        con("East India Company, Plassey, Buxar, Dual Government, Subsidiary Alliance & Doctrine of Lapse", ["Trace annexation of Awadh and British supremacy"], prereqs=["h818"]),
                    ], page=167)]),
                    ch("History 5", "British Policies and Impacts", 168, [top("Economic Policy, Drain of Wealth & Modern Education", [
                        con("Permanent Settlement, Mahalwari, Ryotwari, De-industrialization, Drain of Wealth & Wood's Despatch", ["Examine impact on artisans and Indian education"], prereqs=["h818"]),
                    ], page=168)]),
                    ch("History 6", "The Great Uprising of 1857", 169, [top("Causes, Spread, Leaders & Consequences of 1857", [
                        con("Political, Socio-Religious, Economic, Military Causes, Leaders & Consequences of 1857", ["Evaluate the nature of the uprising"], prereqs=["h818"]),
                    ], page=169)]),
                    ch("History 7", "Socio-Religious Reforms", 170, [top("19th Century Social Reformers", [
                        con("Roy, Vidyasagar, Dayananda, Vivekananda, Phule, Besant, Veerasalingam, Narayana Guru, Syed Ahmad Khan & Singh Sabhas", ["Summarize reform movements"]),
                    ], page=170)]),
                    ch("History 8", "India's Struggle for Freedom", 171, [
                        top("Phase 1: Nationalism, INC, Partition of Bengal & Surat Split", [
                            con("Rise of Nationalism, INC Formation, Moderates, Swadeshi-Boycott & Surat Split", ["Trace early national movement"], key="h8f1"),
                        ], page=171),
                        top("Phase 2: Lucknow Pact & Gandhian Era (1917-1947)", [
                            con("Home Rule, Lucknow Pact, Champaran/Kheda/Ahmedabad, Non-Cooperation, Civil Disobedience & Quit India", ["Examine Forward Bloc, INA, Cabinet Mission, Mountbatten Plan & Independence Act"], prereqs=["h8f1"]),
                        ], page=172),
                    ]),
                    ch("Civics 1", "The Three Main Organs of the Indian Government", 173, [top("Union Legislature, Executive & Judiciary", [
                        con("Lok Sabha & Rajya Sabha (Union Parliament)", ["Understand composition, qualifications, presiding officers & powers"], key="c8o"),
                        con("President, Vice-President, Prime Minister & Council of Ministers", ["Compare constitutional executive roles"], prereqs=["c8o"]),
                        con("Supreme Court & High Courts (Jurisdiction, Judicial Review, Court of Record & Writs)", ["Explain original, appellate, revisory, advisory jurisdiction"], prereqs=["c8o"]),
                    ], page=173)]),
                    ch("Civics 2", "United Nations", 174, [top("UN Organs & Specialized Agencies", [
                        con("UN Aims, General Assembly, Security Council, ICJ & UNESCO/UNICEF/WHO", ["Examine global governance organs and agencies"]),
                    ], page=174)]),
                ],
            },
            {
                "slug": "geography", "name": "Geography", "start_page": 194,
                "availability": "split_disciplines", "extensions": {"split_paper": "Geography"},
                "chapters": [
                    ch("Theme 1", "Representation of Geographical Features", 194, [top("Contours & Settlement Patterns on Toposheets", [
                        con("Interpreting Contours (Slopes, Hills, Plateaus, Ridges, Pass) & Settlement Patterns (Nucleated/Dispersed/Linear)", ["Analyze topographical sheets"]),
                    ], page=194)]),
                    ch("Theme 2", "Population Dynamics", 195, [top("Distribution, Over/Under-Population & Pyramids", [
                        con("Population Factors (Birth/Death/Migration), Over vs Under-Population & Age-Sex Pyramids", ["Interpret population composition"], key="g8p"),
                    ], page=195)]),
                    ch("Theme 3", "Migration", 196, [top("Types of Migration & Brain Drain", [
                        con("Immigration, Emigration, Rural-Urban/Urban-Urban Migration & Brain Drain", ["Analyze socio-economic impacts of migration"], prereqs=["g8p"]),
                    ], page=196)]),
                    ch("Theme 4", "Urbanisation", 197, [top("Urbanisation, Satellite Cities & Smart Cities", [
                        con("Causes & Impacts of Urbanisation, Satellite Cities & Smart Cities", ["Evaluate urban growth models"], prereqs=["g8p"]),
                    ], page=197)]),
                    ch("Theme 5", "Natural and Man-made Disasters", 198, [top("Disaster Management & Case Studies", [
                        con("Floods (Assam/Bihar), Earthquakes (Nepal), Fire, Oil Spills (US) & Government Disaster Role", ["Apply safety and preparedness measures"]),
                    ], page=198)]),
                    ch("Theme 6", "Asia: The Largest Continent", 199, [top("Asian Divisions, Physiography, Climate & Vegetation", [
                        con("Regions of Asia, Lowlands/Highlands/Plateaus/Rivers, Climates (Tundra to Equatorial) & Wildlife", ["Correlate Asian climate and vegetation zones"]),
                    ], page=199)]),
                    ch("Theme 7", "India: Geographical Features", 200, [top("India's Physiography, Monsoon, Vegetation & Conservation", [
                        con("Location, States/UTs, 6 Physiographic Divisions, Monsoon Climate, Forest Types & Conservation", ["Identify national parks, biosphere reserves, sanctuaries"], key="g8i"),
                    ], page=200)]),
                    ch("Theme 8", "India: Human Resources", 201, [top("Skilled vs Unskilled Resources & Demographics", [
                        con("Indian Population Distribution, Sex Ratio, Role of Health/Education & Skilled Workforce Impact", ["Evaluate human capital in India"], prereqs=["g8p", "g8i"]),
                    ], page=201)]),
                ],
            },
        ],
        "CISCE Upper Primary Social Studies (HCG) for Class VIII comprises History & Civics (pages 163-174) and Geography (pages 194-201).",
    )

    outputs = [
        (6, "english.json", c6_english),
        (6, "mathematics.json", c6_maths),
        (6, "science.json", c6_science),
        (6, "social-science.json", c6_sst),
        (7, "english.json", c7_english),
        (7, "mathematics.json", c7_maths),
        (7, "science.json", c7_science),
        (7, "social-science.json", c7_sst),
        (8, "english.json", c8_english),
        (8, "mathematics.json", c8_maths),
        (8, "science.json", c8_science),
        (8, "social-science.json", c8_sst),
    ]
    for cls, fn, data in outputs:
        save_syllabus(os.path.join(ROOT, "CISCE", f"class-{cls:02d}", fn), data)
    print(f"Generated {len(outputs)} CISCE Upper Primary files.")


if __name__ == "__main__":
    build_all()
