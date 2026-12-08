#!/usr/bin/env python3
"""
Builds canonical Project Studify syllabus JSON files for CBSE Classes 6-8
(NCERT NCF-SE 2023 Middle Stage textbooks, Reprint 2026-27).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common_builder import IdRegistry, make_src_doc, make_src_ref, save_syllabus

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

CBSE_COMMON_DOC_INFO = {
    "academic_year": "2026-27",
    "authority": "NCERT / CBSE",
    "document_type": "official_textbook",
}


def build_syllabus_file(
    cls: int,
    canonical_subject: str,
    subject_name: str,
    filename: str,
    source_docs: list[dict],
    chapters_spec: list[dict],
    ncert_books: list[str],
    notes: str | None = None,
) -> dict:
    reg = IdRegistry()
    subj_slug = filename.replace(".json", "")
    syllabus_id = f"cbse-class{cls:02d}-{subj_slug}-2026-27"
    reg.used.add(syllabus_id)

    subj_id = reg.alloc(f"cbse-class{cls:02d}", subj_slug)
    subj_refs = [
        make_src_ref(d, None, "Contents & About the Book", "prescribed_textbook_toc")
        for d in source_docs
    ]

    chapters = []
    # Map short concept keys across chapters for prerequisite wiring
    concept_key_to_id: dict[str, str] = {}

    for ch in chapters_spec:
        ch_id = reg.alloc(subj_id, ch["name"])
        ch_doc = ch.get("doc", source_docs[0])
        ch_refs = [
            make_src_ref(ch_doc, ch.get("page"), ch.get("section", ch["name"]), "prescribed_textbook_toc")
        ]
        topics = []
        for top in ch["topics"]:
            top_id = reg.alloc(ch_id, top["name"])
            top_doc = top.get("doc", ch_doc)
            top_refs = [
                make_src_ref(
                    top_doc,
                    top.get("page", ch.get("page")),
                    top.get("section", ch["name"]),
                    top.get("extraction_type", "derived_from_official_text"),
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
                            top_doc,
                            con.get("page", top.get("page", ch.get("page"))),
                            con.get("section", ch.get("section", ch["name"])),
                            con.get("extraction_type", "derived_from_official_text"),
                        )
                    ],
                }
                if con.get("keywords"):
                    con_obj["keywords"] = con["keywords"]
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
            topics.append(top_obj)

        ch_obj = {
            "id": ch_id,
            "name": ch["name"],
            "chapter_number": ch.get("chapter_number"),
            "component_type": ch.get("component_type", "theory"),
            "discipline": ch.get("discipline"),
            "description": ch.get("description"),
            "importance": None,
            "source_references": ch_refs,
            "topics": topics,
        }
        chapters.append(ch_obj)

    data = {
        "schema_version": "1.0.0",
        "metadata": {
            "syllabus_id": syllabus_id,
            "board": "CBSE",
            "board_full_name": "Central Board of Secondary Education",
            "board_family": "CBSE",
            "curriculum_authority": "NCERT / CBSE",
            "class": cls,
            "academic_year": "2026-27",
            "applicable_examination_session": "2026-27",
            "publication_year": source_docs[0].get("publication_year", "2026"),
            "examination": "Middle Stage School-Based Assessment (NCF-SE 2023)",
            "language": "English",
            "subject_code": None,
            "curriculum_status": "prescribed_textbook_derived",
            "total_marks": None,
            "theory_marks": None,
            "practical_marks": None,
            "internal_assessment_marks": None,
            "assessment_structure": {
                "components": [
                    {
                        "name": "School-Based Formative & Summative Assessment",
                        "component_type": "mixed",
                        "marks": None,
                        "notes": "Competency-based assessment aligned with NEP 2020 and NCF-SE 2023 Middle Stage; CBSE does not prescribe a uniform central marks distribution for Classes 6-8.",
                    }
                ],
                "passing_criteria": None,
                "notes": "Marks are decided at school/Vidyalaya level as per NEP 2020 / NCF-SE 2023 guidelines.",
            },
            "retrieval_date": "2026-12-07",
            "source_documents": source_docs,
            "notes": notes
            or "Derived from official NCERT Middle Stage NCF-SE 2023 textbook preliminaries and Tables of Contents (Reprint 2026-27).",
            "extensions": {
                "ncf_stage": "Middle Stage",
                "ncert_textbooks": ncert_books,
            },
        },
        "subjects": [
            {
                "id": subj_id,
                "name": subject_name,
                "canonical_subject": canonical_subject,
                "subject_code": None,
                "availability": "compulsory",
                "total_marks": None,
                "theory_marks": None,
                "practical_marks": None,
                "internal_assessment_marks": None,
                "importance": None,
                "source_references": subj_refs,
                "chapters": chapters,
            }
        ],
    }
    out_path = os.path.join(ROOT, "CBSE", f"class-{cls:02d}", filename)
    save_syllabus(out_path, data)
    return data


def english_unit(num: int, title: str, pieces: list[tuple[str, str, str]], toc_page: int, doc: dict) -> dict:
    topics = []
    for piece_title, genre, desc in pieces:
        comp_type = "literature"
        topics.append({
            "name": f"{piece_title} ({genre})",
            "component_type": "literature",
            "page": toc_page,
            "section": f"Unit {num}: {title}",
            "extraction_type": "prescribed_textbook_toc",
            "concepts": [
                {
                    "name": f"Reading Comprehension and Appreciation: {piece_title}",
                    "component_type": "reading",
                    "objectives": [
                        f"Read, comprehend, and summarize the {genre.lower()} '{piece_title}'.",
                        desc,
                    ],
                    "extraction_type": "derived_from_official_text",
                },
                {
                    "name": f"Vocabulary, Grammar in Context, and Expression: {piece_title}",
                    "component_type": "grammar",
                    "objectives": [
                        f"Practice contextual vocabulary, sentence structures, speaking, listening, and reflective writing activities around '{piece_title}'.",
                    ],
                    "extraction_type": "derived_from_official_text",
                },
            ],
        })
    return {
        "name": f"Unit {num}: {title}",
        "chapter_number": f"Unit {num}",
        "component_type": "mixed",
        "discipline": "Literature and Integrated Language Skills",
        "page": toc_page,
        "section": "Contents",
        "doc": doc,
        "topics": topics,
    }


def english_skills_chapters(doc: dict, cg_page: int) -> list[dict]:
    return [
        {
            "name": "Reading Comprehension and Literary Appreciation (NCF-SE CG-1, CG-4)",
            "chapter_number": None,
            "component_type": "reading",
            "discipline": "Reading",
            "page": cg_page,
            "section": "About the Book - Curricular Goals",
            "doc": doc,
            "topics": [
                {
                    "name": "Independent Reading and Literary Devices",
                    "component_type": "reading",
                    "concepts": [
                        {
                            "key": "eng_reading_comp",
                            "name": "Reading Comprehension and Summarisation of Diverse Texts",
                            "component_type": "reading",
                            "objectives": [
                                "Develop independent reading comprehension and summarising skills across stories, poems, plays, essays, articles, and news reports."
                            ],
                        },
                        {
                            "name": "Exploring Literary Devices and Forms",
                            "component_type": "literature",
                            "prereq_keys": ["eng_reading_comp"],
                            "objectives": [
                                "Identify and appreciate rhyme, rhythm, imagery, simile, metaphor, alliteration, puns, and narrative forms."
                            ],
                        },
                    ],
                }
            ],
        },
        {
            "name": "Writing, Speaking, Listening, and Linguistic Structures (NCF-SE CG-2, CG-3, CG-5, CG-6)",
            "chapter_number": None,
            "component_type": "writing",
            "discipline": "Writing and Grammar",
            "page": cg_page,
            "section": "About the Book - Curricular Goals",
            "doc": doc,
            "topics": [
                {
                    "name": "Oral Communication, Writing, and Grammar",
                    "component_type": "writing",
                    "concepts": [
                        {
                            "name": "Expressive and Reflective Writing",
                            "component_type": "writing",
                            "objectives": [
                                "Write coherently about thoughts, feelings, and experiences of social events through guided prompts ('Let us write')."
                            ],
                        },
                        {
                            "name": "Listening, Speaking, and Questioning Skills",
                            "component_type": "activity",
                            "objectives": [
                                "Develop effective oral communication for questioning, describing, analysing, and responding ('Let us speak', 'Let us listen')."
                            ],
                        },
                        {
                            "name": "Word and Sentence Structure and Language Games",
                            "component_type": "grammar",
                            "objectives": [
                                "Recognise basic linguistic aspects (word and sentence structure, phonetics, wordplay) and apply them in oral and written expression."
                            ],
                        },
                    ],
                }
            ],
        },
    ]


def simple_chapter(
    num: str,
    title: str,
    toc_page: int,
    doc: dict,
    topics_list: list[tuple[str, list[tuple[str, str | None, list[str], list[str]]]]],
    discipline: str | None = None,
    comp_type: str = "theory",
    about_page: int | None = None,
) -> dict:
    topics = []
    for t_name, c_list in topics_list:
        concepts = []
        for c_name, key, pkeys, objs in c_list:
            c = {"name": c_name, "objectives": objs, "page": about_page or toc_page}
            if key:
                c["key"] = key
            if pkeys:
                c["prereq_keys"] = pkeys
            concepts.append(c)
        topics.append({
            "name": t_name,
            "component_type": comp_type,
            "page": toc_page,
            "section": "Contents",
            "concepts": concepts,
        })
    return {
        "name": title,
        "chapter_number": num,
        "component_type": comp_type,
        "discipline": discipline,
        "page": toc_page,
        "section": "Contents",
        "doc": doc,
        "topics": topics,
    }


def build_all_cbse_middle():
    # ========================== CLASS 6 ==========================
    doc6_eng = make_src_doc(
        "ncert-class06-english-poorvi-2026-27",
        "Poorvi — Textbook of English for Grade 6 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/fepr1ps.pdf",
        "syllabus/sources/CBSE/ncert-class06-english-poorvi-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2024",
    )
    build_syllabus_file(
        6,
        "English",
        "English (Poorvi)",
        "english.json",
        [doc6_eng],
        [
            english_unit(1, "Fables and Folk Tales", [
                ("A Bottle of Dew", "Story", "Value hard work, diligence, and perseverance."),
                ("The Raven and the Fox", "Poem", "Recognise the futility of vanity and flattery in poetic fable."),
                ("Rama to the Rescue", "Graphic Story", "Appreciate presence of mind in overcoming challenges."),
            ], 15, doc6_eng),
            english_unit(2, "Friendship", [
                ("The Unlikely Best Friends", "Story", "Explore empathy and companionship across differences."),
                ("A Friend's Prayer", "Poem", "Reflect on the significance of nurturing true friendships."),
                ("The Chair", "Story", "Distinguish between real and superficial friends."),
            ], 15, doc6_eng),
            english_unit(3, "Nurturing Nature", [
                ("Neem Baba", "Conversation", "Learn about traditional benefits of the neem tree and nature awareness."),
                ("What a Bird Thought", "Poem", "Adopt an empathetic perspective toward the natural world."),
                ("Spices that Heal Us", "Letter / Non-fiction", "Explore traditional knowledge of culinary herbs and spices."),
            ], 15, doc6_eng),
            english_unit(4, "Sports and Wellness", [
                ("Change of Heart", "Story", "Appreciate sportsmanship, fair play, and joy in games."),
                ("The Winner", "Poem", "Capture the energy and thrill of outdoor childhood play."),
                ("Yoga—A Way of Life", "Non-fiction", "Understand yoga for physical fitness, mental clarity, and well-being."),
            ], 15, doc6_eng),
            english_unit(5, "Culture and Tradition", [
                ("Hamara Bharat—Incredible India!", "Descriptive Prose", "Appreciate India's diverse cultural heritage and traditions."),
                ("The Kites", "Poem", "Explore imagery and cultural joy associated with kite flying."),
                ("Ila Sachani: Embroidering Dreams with her Feet", "Biographical Narrative", "Value resilience, inclusion, and artistic determination."),
                ("National War Memorial", "Poem", "Appreciate sacrifice, patriotism, and heritage."),
            ], 15, doc6_eng),
        ] + english_skills_chapters(doc6_eng, 5),
        ["Poorvi: Textbook of English for Grade 6 (NCERT)"],
    )

    doc6_math = make_src_doc(
        "ncert-class06-maths-ganita-prakash-2026-27",
        "Ganita Prakash — Textbook of Mathematics for Grade 6 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/fegp1ps.pdf",
        "syllabus/sources/CBSE/ncert-class06-maths-ganita-prakash-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2024",
    )
    build_syllabus_file(
        6,
        "Mathematics",
        "Mathematics (Ganita Prakash)",
        "mathematics.json",
        [doc6_math],
        [
            simple_chapter("Chapter 1", "Patterns in Mathematics", 19, doc6_math, [
                ("Number and Shape Sequences", [
                    ("What is Mathematics? Search for Patterns", "m6_pat", [], ["Recognise mathematics as pattern discovery and explanation."]),
                    ("Patterns in Number Sequences", None, ["m6_pat"], ["Identify counting, even, odd, square, triangular, and Virahanka-like sequences."]),
                    ("Relations Among Number and Shape Sequences", None, ["m6_pat"], ["Visualise sequences geometrically and relate shape sequences to number sequences."]),
                ]),
            ], "Number Patterns and Reasoning", about_page=6),
            simple_chapter("Chapter 2", "Lines and Angles", 19, doc6_math, [
                ("Fundamental Geometric Objects", [
                    ("Points, Line Segments, Rays, and Lines", "m6_lines", [], ["Distinguish points, line segments, rays, and infinite lines."]),
                    ("Angles and Types of Angles", "m6_ang", ["m6_lines"], ["Identify acute, right, obtuse, straight, and reflex angles."]),
                    ("Measuring Angles with a Protractor", None, ["m6_ang"], ["Measure and draw angles accurately using a protractor."]),
                ]),
            ], "Geometry", about_page=6),
            simple_chapter("Chapter 3", "Number Play", 19, doc6_math, [
                ("Number Explorations and Puzzles", [
                    ("Digits, Place Value, and Number Puzzles", "m6_numplay", [], ["Explore supercells, palindromic numbers, and digit patterns."]),
                    ("Kaprekar Constant, Collatz Conjecture, and Clock/Calendar Patterns", None, ["m6_numplay"], ["Investigate computational thinking puzzles and open mathematical questions."]),
                ]),
            ], "Arithmetic and Computational Thinking", about_page=6),
            simple_chapter("Chapter 4", "Data Handling and Presentation", 19, doc6_math, [
                ("Collecting and Visualising Data", [
                    ("Collecting, Organising, and Tallying Data", "m6_data", [], ["Collect and tabulate raw categorical and numerical data."]),
                    ("Pictographs and Bar Graphs", None, ["m6_data"], ["Construct and interpret pictographs and bar graphs accurately."]),
                ]),
            ], "Statistics", about_page=6),
            simple_chapter("Chapter 5", "Prime Time", 19, doc6_math, [
                ("Factors, Multiples, and Primes", [
                    ("Common Multiples and Common Factors", "m6_factors", [], ["Find factors and multiples and identify common divisors/multiples."]),
                    ("Prime Numbers, Composite Numbers, and Sieve of Eratosthenes", "m6_primes", ["m6_factors"], ["Classify prime and composite numbers."]),
                    ("Prime Factorisation and Divisibility Tests", None, ["m6_primes"], ["Compute prime factorisation of whole numbers and apply divisibility rules."]),
                ]),
            ], "Number Theory", about_page=6),
            simple_chapter("Chapter 6", "Perimeter and Area", 19, doc6_math, [
                ("Mensuration of Plane Figures", [
                    ("Perimeter of Polygons, Rectangles, and Squares", None, ["m6_lines"], ["Compute perimeters of regular and irregular rectilinear figures."]),
                    ("Area of Rectangles, Squares, and Composite Shapes", None, ["m6_lines"], ["Compute area using unit squares and rectangle/square formulas."]),
                ]),
            ], "Mensuration", about_page=6),
            simple_chapter("Chapter 7", "Fractions", 19, doc6_math, [
                ("Fractional Units and Operations", [
                    ("Fractional Units and Number Line Representation", "m6_frac", [], ["Understand fractions as parts of a whole and points on a number line."]),
                    ("Equivalent Fractions and Simplest Form", "m6_eqfrac", ["m6_frac"], ["Generate equivalent fractions and reduce fractions to simplest form."]),
                    ("Comparing, Adding, and Subtracting Fractions", None, ["m6_eqfrac"], ["Compare fractions and perform addition and subtraction (including Brahmagupta's historical method)."]),
                ]),
            ], "Arithmetic", about_page=6),
            simple_chapter("Chapter 8", "Playing with Constructions", 19, doc6_math, [
                ("Compass and Ruler Constructions", [
                    ("Circles and Curves with Compass", "m6_circ", ["m6_lines"], ["Construct circles and arcs of given radius using a compass."]),
                    ("Constructing Squares, Rectangles, and Triangles", None, ["m6_circ", "m6_ang"], ["Construct rectilinear figures using ruler and compass."]),
                ]),
            ], "Geometry", about_page=7),
            simple_chapter("Chapter 9", "Symmetry", 19, doc6_math, [
                ("Line and Rotational Symmetry", [
                    ("Line of Symmetry and Mirror Reflections", "m6_sym", ["m6_lines"], ["Identify lines of symmetry in shapes and patterns."]),
                    ("Rotational Symmetry and Order of Rotation", None, ["m6_sym"], ["Determine centres and angles of rotational symmetry."]),
                ]),
            ], "Geometry", about_page=7),
            simple_chapter("Chapter 10", "The Other Side of Zero", 19, doc6_math, [
                ("Introduction to Integers", [
                    ("Negative Numbers and Number Line Extension", "m6_int", [], ["Represent positive and negative integers on a number line and in real contexts (elevation, temperature)."]),
                    ("Addition and Subtraction of Integers", None, ["m6_int"], ["Apply Brahmagupta's rules for adding and subtracting integers."]),
                ]),
            ], "Number System", about_page=7),
        ],
        ["Ganita Prakash: Textbook of Mathematics for Grade 6 (NCERT)"],
    )

    doc6_sci = make_src_doc(
        "ncert-class06-science-curiosity-2026-27",
        "Curiosity — Textbook of Science for Grade 6 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/fecu1ps.pdf",
        "syllabus/sources/CBSE/ncert-class06-science-curiosity-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2024",
    )
    build_syllabus_file(
        6,
        "Science",
        "Science (Curiosity)",
        "science.json",
        [doc6_sci],
        [
            simple_chapter("Chapter 1", "The Wonderful World of Science", 17, doc6_sci, [
                ("Nature of Scientific Inquiry", [
                    ("Science as Observation, Questioning, and Experimentation", "s6_inq", [], ["Understand science as a systematic process of asking questions, observing, and testing ideas (non-evaluative introductory chapter)."]),
                ]),
            ], "Nature of Science", about_page=6),
            simple_chapter("Chapter 2", "Diversity in the Living World", 17, doc6_sci, [
                ("Biodiversity and Classification", [
                    ("Grouping Plants by Stem, Leaf Venation, and Root Types", "s6_div", ["s6_inq"], ["Classify plants based on observable morphological traits (taproot vs fibrous root, parallel vs reticulate venation)."]),
                    ("Diversity of Animals, Habitats, and Adaptations", None, ["s6_div"], ["Relate physical features of plants and animals to terrestrial and aquatic habitats."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 3", "Mindful Eating: A Path to a Healthy Body", 17, doc6_sci, [
                ("Nutrients and Balanced Diet", [
                    ("Components of Food: Carbohydrates, Fats, Proteins, Vitamins, Minerals", "s6_food", [], ["Identify food sources and test for starch, proteins, and fats."]),
                    ("Balanced Diet, Deficiency Diseases, and Food Miles", None, ["s6_food"], ["Explain balanced nutrition, deficiency disorders, and mindful eating practices."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 4", "Exploring Magnets", 17, doc6_sci, [
                ("Magnetism Basics", [
                    ("Magnetic and Non-Magnetic Materials", "s6_mag", [], ["Classify materials attracted by magnets."]),
                    ("Poles of a Magnet, Attraction, Repulsion, and Magnetic Compass", None, ["s6_mag"], ["Demonstrate north-south alignment of freely suspended magnets and pole interactions."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 5", "Measurement of Length and Motion", 17, doc6_sci, [
                ("Length Measurement and Types of Motion", [
                    ("Standard Units (SI) and Measuring Length Correctly", "s6_meas", [], ["Measure lengths accurately using SI units (metre, centimetre, millimetre) avoiding parallax error."]),
                    ("Linear, Circular, and Oscillatory Motion", None, ["s6_meas"], ["Identify reference point and classify linear, circular, and oscillatory motion."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 6", "Materials Around Us", 17, doc6_sci, [
                ("Properties and Classification of Matter", [
                    ("Observable Properties: Appearance, Hardness, Solubility, Transparency", "s6_mat", [], ["Group everyday materials by lustre, hardness, transparency, solubility, and density (float/sink)."]),
                    ("Concept of Matter, Mass, and Volume", None, ["s6_mat"], ["Define matter as anything having mass and occupying space."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 7", "Temperature and its Measurement", 17, doc6_sci, [
                ("Thermometry", [
                    ("Hotness, Coldness, and Temperature Scales (Celsius, Fahrenheit, Kelvin)", "s6_temp", [], ["Understand temperature as a reliable measure of hotness/coldness."]),
                    ("Clinical and Laboratory Thermometers", None, ["s6_temp"], ["Read clinical (digital) and laboratory thermometers safely and accurately."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 8", "A Journey through States of Water", 17, doc6_sci, [
                ("States of Matter and Water Cycle", [
                    ("Solid, Liquid, and Gaseous States of Water", "s6_water", ["s6_mat"], ["Compare physical properties of ice, liquid water, and water vapour."]),
                    ("Evaporation, Condensation, Cooling Effect, and Water Cycle", None, ["s6_water", "s6_temp"], ["Explain phase transitions and the natural water cycle."]),
                ]),
            ], "Chemistry / Earth Science"),
            simple_chapter("Chapter 9", "Methods of Separation in Everyday Life", 17, doc6_sci, [
                ("Separation Techniques", [
                    ("Handpicking, Threshing, Winnowing, Sieving", None, ["s6_mat"], ["Select mechanical separation methods based on particle size and weight."]),
                    ("Sedimentation, Decantation, Filtration, Evaporation, and Magnetic Separation", None, ["s6_mat", "s6_mag"], ["Separate insoluble/soluble solids and magnetic components from mixtures."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 10", "Living Creatures: Exploring their Characteristics", 17, doc6_sci, [
                ("Characteristics of Life", [
                    ("Essential Characteristics of Living Beings", "s6_life", ["s6_div"], ["Distinguish living from non-living things via growth, movement, respiration, response to stimuli, excretion, and reproduction."]),
                    ("Life Cycles of Plants and Animals (Seed Germination, Frog, Mosquito)", None, ["s6_life"], ["Trace stages in plant germination and animal life cycles."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 11", "Nature's Treasures", 17, doc6_sci, [
                ("Natural Resources and Conservation", [
                    ("Air, Water, Sunlight, Soil, Forests, Rocks, and Fossil Fuels", "s6_nat", [], ["Recognise renewable and non-renewable natural resources."]),
                    ("Sustainable Use and Conservation of Resources", None, ["s6_nat"], ["Explain rainwater harvesting and responsible resource stewardship."]),
                ]),
            ], "Earth and Environmental Science"),
            simple_chapter("Chapter 12", "Beyond Earth", 17, doc6_sci, [
                ("Astronomy and the Solar System", [
                    ("Stars, Constellations, and the Night Sky", None, [], ["Identify major constellations (Orion, Ursa Major) and Polaris."]),
                    ("The Sun, Planets, Moons, Asteroids, Comets, and the Milky Way", None, [], ["Describe the components of the Solar System and our galaxy."]),
                ]),
            ], "Astronomy / Earth Science"),
        ],
        ["Curiosity: Textbook of Science for Grade 6 (NCERT)"],
    )

    doc6_sst = make_src_doc(
        "ncert-class06-sst-exploring-society-2026-27",
        "Exploring Society: India and Beyond — Social Science Textbook for Grade 6 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/fees1ps.pdf",
        "syllabus/sources/CBSE/ncert-class06-sst-exploring-society-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2024",
    )
    build_syllabus_file(
        6,
        "Social Science",
        "Social Science (Exploring Society: India and Beyond)",
        "social-science.json",
        [doc6_sst],
        [
            simple_chapter("Chapter 1", "Locating Places on the Earth", 19, doc6_sst, [
                ("Maps, Coordinates, and Time Zones", [
                    ("Map Components: Distance, Direction, and Symbols", "ss6_map", [], ["Read maps using scale, cardinal directions, and conventional symbols."]),
                    ("Latitudes, Longitudes, and Local/Standard Time (IST)", None, ["ss6_map"], ["Locate places using geographic coordinates and calculate time differences across longitudes."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Chapter 2", "Oceans and Continents", 19, doc6_sst, [
                ("Earth's Hydrosphere and Lithosphere", [
                    ("Distribution of Oceans and Continents", None, ["ss6_map"], ["Identify the major oceans and continents and their role in climate and life."]),
                    ("Marine Life, Ocean Disasters, and Islands", None, ["ss6_map"], ["Understand tsunamis, cyclones, and conservation of oceans."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Chapter 3", "Landforms and Life", 19, doc6_sst, [
                ("Major Landforms and Human Adaptation", [
                    ("Mountains, Plateaus, and Plains", None, ["ss6_map"], ["Classify mountains, plateaus, and plains and their formation."]),
                    ("Human Livelihoods and Challenges Across Landforms", None, ["ss6_map"], ["Relate landforms to agriculture, settlement, and cultural life."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Chapter 4", "Timeline and Sources of History", 19, doc6_sst, [
                ("Historical Time and Evidence", [
                    ("Measuring Historical Time: BCE, CE, Centuries, Millennia", "ss6_hist", [], ["Interpret timelines and chronological notation (BCE/CE)."]),
                    ("Archaeological and Literary Sources of History", None, ["ss6_hist"], ["Distinguish archaeological, epigraphic, numismatic, and literary sources."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Chapter 5", "India, That Is Bharat", 19, doc6_sst, [
                ("Names and Geographical Identity of India", [
                    ("Early Names of India: Sapta Sindhava, Bharatavarsha, Jambudvipa", None, ["ss6_hist"], ["Trace historical names and geographical conception of India in ancient texts."]),
                    ("How Foreigners Named India: Sindhu, Hind, Indoi, India", None, ["ss6_hist"], ["Explain the linguistic evolution of 'India' and 'Hindustan'."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Chapter 6", "The Beginnings of Indian Civilisation", 19, doc6_sst, [
                ("Indus-Sarasvati (Harappan) Civilisation", [
                    ("Urban Planning, Drainage, and Architecture", "ss6_har", ["ss6_hist"], ["Describe planned Harappan cities such as Harappa, Mohenjo-daro, Dholavira, and Lothal."]),
                    ("Agriculture, Trade, Crafts, Seals, and Decline", None, ["ss6_har"], ["Analyse Harappan economy, crafts, trade networks, and hypotheses for decline."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Chapter 7", "India's Cultural Roots", 19, doc6_sst, [
                ("Philosophical and Religious Traditions", [
                    ("Vedic Culture and Upanishadic Thought", None, ["ss6_hist"], ["Explore early Vedic traditions and philosophical inquiry in the Upanishads."]),
                    ("Buddhism, Jainism, and Folk/Tribal Traditions", None, ["ss6_hist"], ["Explain core teachings of Buddhism, Jainism, and diverse indigenous traditions."]),
                ]),
            ], "Theme C — Cultural Heritage"),
            simple_chapter("Chapter 8", "Unity in Diversity, or 'Many in the One'", 19, doc6_sst, [
                ("Cultural Pluralism of India", [
                    ("Diversity in Food, Textiles, Festivals, and Epics", None, [], ["Appreciate India's linguistic, culinary, clothing, and artistic diversity."]),
                    ("Underlying Cultural Unity Across Regions", None, [], ["Analyse how shared traditions weave unity across regional diversity."]),
                ]),
            ], "Theme C — Cultural Heritage"),
            simple_chapter("Chapter 9", "Family and Community", 19, doc6_sst, [
                ("Primary Social Institutions", [
                    ("Roles and Values in Families", None, [], ["Understand joint and nuclear families and mutual responsibilities."]),
                    ("Community Cooperation and Interdependence", None, [], ["Recognise how communities collaborate for shared welfare."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Chapter 10", "Grassroots Democracy — Part 1: Governance", 19, doc6_sst, [
                ("Meaning and Organs of Government", [
                    ("Need for Rules and Three Organs: Legislature, Executive, Judiciary", "ss6_gov", [], ["Define governance and explain separation of legislative, executive, and judicial functions."]),
                    ("Three Tiers of Government and Representative Democracy", None, ["ss6_gov"], ["Identify local, state, and central levels of Indian democracy."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Chapter 11", "Grassroots Democracy — Part 2: Local Government in Rural Areas", 19, doc6_sst, [
                ("Panchayati Raj System", [
                    ("Gram Sabha and Gram Panchayat", None, ["ss6_gov"], ["Explain the structure and functions of Gram Sabha and Gram Panchayat."]),
                    ("Panchayat Samiti and Zila Parishad", None, ["ss6_gov"], ["Trace the three-tier rural local governance system and child-friendly initiatives."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Chapter 12", "Grassroots Democracy — Part 3: Local Government in Urban Areas", 19, doc6_sst, [
                ("Urban Local Bodies", [
                    ("Municipal Corporations, Municipal Councils, and Nagar Panchayats", None, ["ss6_gov"], ["Classify urban local bodies by city size and describe ward-level participation."]),
                    ("Civic Services and Citizen Participation", None, ["ss6_gov"], ["Explain responsibilities of urban bodies in sanitation, water, and civic infrastructure."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Chapter 13", "The Value of Work", 19, doc6_sst, [
                ("Economic and Non-Economic Activities", [
                    ("Distinguishing Economic and Non-Economic Activities", "ss6_econ", [], ["Differentiate paid/market work from unpaid caregiving and community service."]),
                    ("Dignity of Labour and Value Creation", None, ["ss6_econ"], ["Appreciate the social and economic value of diverse forms of work."]),
                ]),
            ], "Theme E — Economics"),
            simple_chapter("Chapter 14", "Economic Activities Around Us", 19, doc6_sst, [
                ("Three Sectors of Economic Activity", [
                    ("Primary, Secondary, and Tertiary Sectors", None, ["ss6_econ"], ["Classify agriculture/mining (primary), manufacturing (secondary), and services (tertiary)."]),
                    ("Interdependence of Economic Sectors (Case Study: Milk Cooperatives)", None, ["ss6_econ"], ["Trace how primary producers, processors, and service providers collaborate."]),
                ]),
            ], "Theme E — Economics"),
        ],
        ["Exploring Society: India and Beyond — Grade 6 (NCERT)"],
    )

    # ========================== CLASS 7 ==========================
    doc7_eng = make_src_doc(
        "ncert-class07-english-poorvi-2026-27",
        "Poorvi — Textbook of English for Grade 7 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/gepr1ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-english-poorvi-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        7,
        "English",
        "English (Poorvi)",
        "english.json",
        [doc7_eng],
        [
            english_unit(1, "Learning Together", [
                ("The Day the River Spoke", "Story", "Explore curiosity, girl-child education, and connection with nature."),
                ("Try Again", "Poem", "Appreciate perseverance and resilience in learning."),
                ("Three Days to See", "Essay / Non-fiction", "Reflect on sensory appreciation and gratitude (Helen Keller)."),
            ], 13, doc7_eng),
            english_unit(2, "Wit and Humour", [
                ("Animals, Birds, and Dr. Dolittle", "Story", "Analyse narrative humour and empathy with animals."),
                ("A Funny Man", "Poem", "Appreciate comic verse, wordplay, and poetic rhythm."),
                ("Say the Right Thing", "Play / Conversation", "Understand social etiquette and dramatic dialogue."),
            ], 13, doc7_eng),
            english_unit(3, "Dreams and Discoveries", [
                ("My Brother's Great Invention", "Story", "Explore creativity, humour, and scientific curiosity."),
                ("Paper Boats", "Poem", "Appreciate Rabindranath Tagore's lyrical imagination."),
                ("North, South, East, West", "Travelogue / Non-fiction", "Engage with geographical curiosity and descriptive prose."),
            ], 13, doc7_eng),
            english_unit(4, "Travel and Adventure", [
                ("The Tunnel", "Story", "Analyse suspense, observation, and courage in Ruskin Bond's story."),
                ("Travel", "Poem", "Explore longing, imagery, and poetic form."),
                ("Conquering the Summit", "Non-fiction", "Understand mountaineering perseverance and teamwork."),
            ], 13, doc7_eng),
            english_unit(5, "Bravehearts", [
                ("A Homage to Our Brave Soldiers", "Epistolary Prose", "Honour armed forces courage and national memory."),
                ("My Dear Soldiers", "Poem", "Appreciate tribute poetry and tone."),
                ("Rani Abbakka", "Historical Narrative", "Learn about regional valour and resistance heritage."),
            ], 13, doc7_eng),
        ] + english_skills_chapters(doc7_eng, 5),
        ["Poorvi: Textbook of English for Grade 7 (NCERT)"],
    )

    doc7_m1 = make_src_doc(
        "ncert-class07-maths-ganita-prakash-p1-2026-27",
        "Ganita Prakash Part I — Textbook of Mathematics for Grade 7 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/gegp1ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-maths-ganita-prakash-p1-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    doc7_m2 = make_src_doc(
        "ncert-class07-maths-ganita-prakash-p2-2026-27",
        "Ganita Prakash Part II — Textbook of Mathematics for Grade 7 (NCERT)",
        "https://ncert.nic.in/textbook/pdf/gegp2ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-maths-ganita-prakash-p2-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        7,
        "Mathematics",
        "Mathematics (Ganita Prakash Parts I & II)",
        "mathematics.json",
        [doc7_m1, doc7_m2],
        [
            simple_chapter("Part I - Chapter 1", "Large Numbers Around Us", 17, doc7_m1, [
                ("Place Value Systems and Estimation", [
                    ("Lakhs, Crores, Millions, and Billions", "m7_large", [], ["Read, write, and compare large numbers in Indian and International numeration systems."]),
                    ("Estimation and Order of Magnitude in Context", None, ["m7_large"], ["Apply rounding and estimation to real-world quantities."]),
                ]),
            ], "Number System", about_page=5),
            simple_chapter("Part I - Chapter 2", "Arithmetic Expressions", 17, doc7_m1, [
                ("Order of Operations and Brackets", [
                    ("Evaluating Multi-Operation Expressions", "m7_expr", [], ["Apply precedence of operations and brackets unambiguously."]),
                    ("Properties of Operations and Distributive Idea", None, ["m7_expr"], ["Simplify numerical expressions using associative, commutative, and distributive laws."]),
                ]),
            ], "Arithmetic", about_page=5),
            simple_chapter("Part I - Chapter 3", "A Peek Beyond the Point", 17, doc7_m1, [
                ("Decimal Representation, Addition, and Subtraction", [
                    ("Place Value of Tenths, Hundredths, and Thousandths", "m7_dec", [], ["Represent and compare decimal numbers on number lines and scales."]),
                    ("Addition and Subtraction of Decimals", None, ["m7_dec"], ["Add and subtract decimal quantities in measurement contexts."]),
                ]),
            ], "Arithmetic", about_page=5),
            simple_chapter("Part I - Chapter 4", "Expressions using Letter-Numbers", 17, doc7_m1, [
                ("Introduction to Algebraic Expressions", [
                    ("Variables (Letter-Numbers) and Forming Expressions", "m7_alg", ["m7_expr"], ["Represent unknown quantities and patterns using algebraic expressions."]),
                    ("Simplifying Linear Algebraic Expressions", None, ["m7_alg"], ["Combine like terms and evaluate algebraic expressions."]),
                ]),
            ], "Algebra", about_page=5),
            simple_chapter("Part I - Chapter 5", "Parallel and Intersecting Lines", 17, doc7_m1, [
                ("Angle Relationships", [
                    ("Vertically Opposite, Linear Pair, and Complementary/Supplementary Angles", "m7_lines", [], ["Determine unknown angles at intersecting lines."]),
                    ("Transversals Across Parallel Lines", None, ["m7_lines"], ["Identify and use corresponding, alternate interior, and co-interior angles."]),
                ]),
            ], "Geometry", about_page=5),
            simple_chapter("Part I - Chapter 6", "Number Play", 17, doc7_m1, [
                ("Parity, Sequences, and Cryptarithms", [
                    ("Parity Rules (Even/Odd) in Problem Solving", None, [], ["Apply parity arguments to mathematical puzzles and grids."]),
                    ("Virahanka-Fibonacci Sequence and Cryptarithms", None, [], ["Explore recursive sequences and logical digit-substitution puzzles."]),
                ]),
            ], "Computational Thinking", about_page=5),
            simple_chapter("Part I - Chapter 7", "A Tale of Three Intersecting Lines", 17, doc7_m1, [
                ("Properties of Triangles", [
                    ("Triangle Inequality and Constructions", "m7_tri", ["m7_lines"], ["Verify sum of two sides exceeds the third side and construct triangles."]),
                    ("Angle Sum Property and Exterior Angle Property", None, ["m7_tri"], ["Prove and apply the 180-degree angle sum and exterior angle theorems."]),
                ]),
            ], "Geometry"),
            simple_chapter("Part I - Chapter 8", "Working with Fractions", 17, doc7_m1, [
                ("Multiplication and Division of Fractions", [
                    ("Multiplication of Fractions", "m7_mulf", [], ["Multiply fractions by whole numbers and fractions using area models."]),
                    ("Reciprocal and Division of Fractions", None, ["m7_mulf"], ["Divide fractions using reciprocals and solve contextual word problems."]),
                ]),
            ], "Arithmetic"),
            simple_chapter("Part II - Chapter 1", "Geometric Twins", 17, doc7_m2, [
                ("Congruence of Plane Figures", [
                    ("Concept of Congruence and Superposition", "m7_cong", ["m7_tri"], ["Identify congruent plane figures and corresponding parts."]),
                    ("Congruence Criteria for Triangles (SSS, SAS, ASA, RHS)", None, ["m7_cong"], ["Test congruence of triangles using standard criteria."]),
                ]),
            ], "Geometry", about_page=5),
            simple_chapter("Part II - Chapter 2", "Operations with Integers", 17, doc7_m2, [
                ("Multiplication and Division of Integers", [
                    ("Multiplication of Positive and Negative Integers", "m7_int", [], ["Apply sign rules and distributive property for integer multiplication."]),
                    ("Division of Integers and Properties", None, ["m7_int"], ["Perform integer division and recognise division-by-zero restriction."]),
                ]),
            ], "Number System", about_page=5),
            simple_chapter("Part II - Chapter 3", "Finding Common Ground", 17, doc7_m2, [
                ("HCF and LCM", [
                    ("Prime Factorisation Method for HCF and LCM", None, [], ["Compute HCF and LCM using prime factorisation and common divisors."]),
                    ("Applications of HCF and LCM", None, [], ["Solve contextual problems involving divisibility and cyclic events."]),
                ]),
            ], "Number Theory", about_page=5),
            simple_chapter("Part II - Chapter 4", "Another Peek Beyond the Point", 17, doc7_m2, [
                ("Multiplication and Division of Decimals", [
                    ("Multiplying Decimal Numbers", None, ["m7_dec"], ["Multiply decimals by powers of 10 and other decimal numbers."]),
                    ("Dividing Decimal Numbers", None, ["m7_dec"], ["Divide decimals accurately and interpret quotients in real-world units."]),
                ]),
            ], "Arithmetic", about_page=5),
            simple_chapter("Part II - Chapter 5", "Connecting the Dots...", 17, doc7_m2, [
                ("Ratio, Proportion, and Data Interpretation", [
                    ("Connecting Numerical Relationships and Patterns", None, [], ["Analyse quantitative connections across tables, ratios, and graphs."]),
                ]),
            ], "Data and Quantitative Reasoning"),
            simple_chapter("Part II - Chapter 6", "Constructions and Tilings", 17, doc7_m2, [
                ("Geometric Constructions and Tessellations", [
                    ("Constructing Geometric Figures and Angle/Line Bisectors", None, ["m7_lines"], ["Perform ruler-and-compass constructions of bisectors and polygons."]),
                    ("Tilings and Tessellations of Plane Shapes", None, ["m7_tri"], ["Analyse which polygons tile the plane using angle sums."]),
                ]),
            ], "Geometry"),
            simple_chapter("Part II - Chapter 7", "Finding the Unknown", 17, doc7_m2, [
                ("Simple Linear Equations", [
                    ("Forming Simple Equations from Word Problems", "m7_eq", ["m7_alg"], ["Translate verbal situations into linear equations in one variable."]),
                    ("Solving Linear Equations by Balancing / Transposition", None, ["m7_eq"], ["Solve one-variable linear equations and verify solutions."]),
                ]),
            ], "Algebra"),
        ],
        ["Ganita Prakash Grade 7 Part I (NCERT)", "Ganita Prakash Grade 7 Part II (NCERT)"],
    )

    doc7_sci = make_src_doc(
        "ncert-class07-science-curiosity-2026-27",
        "Curiosity — Textbook of Science for Grade 7 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/gecu1ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-science-curiosity-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        7,
        "Science",
        "Science (Curiosity)",
        "science.json",
        [doc7_sci],
        [
            simple_chapter("Chapter 1", "The Ever-Evolving World of Science", 19, doc7_sci, [
                ("Scientific Inquiry and Interdisciplinarity", [
                    ("Science as an Evolving Process of Discovery", None, [], ["Appreciate interconnections across physics, chemistry, biology, and earth science (non-evaluative overview)."]),
                ]),
            ], "Nature of Science", about_page=5),
            simple_chapter("Chapter 2", "Exploring Substances: Acidic, Basic, and Neutral", 19, doc7_sci, [
                ("Acids, Bases, Indicators, and Neutralisation", [
                    ("Natural and Synthetic Acid-Base Indicators", "s7_acid", [], ["Test substances using litmus, turmeric, and China rose indicators."]),
                    ("Neutralisation Reactions and Everyday Applications", None, ["s7_acid"], ["Explain neutralisation in antacids, soil treatment, and industrial waste."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 3", "Electricity: Circuits and their Components", 19, doc7_sci, [
                ("Electric Circuits and Effects", [
                    ("Electric Cell, Bulb, Switch, and Circuit Symbols", "s7_elec", [], ["Draw standard circuit diagrams and distinguish conductors from insulators."]),
                    ("Heating and Magnetic Effects of Electric Current", None, ["s7_elec"], ["Explain electric fuses, heating elements, and electromagnets."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 4", "The World of Metals and Non-metals", 19, doc7_sci, [
                ("Properties of Metals and Non-Metals", [
                    ("Physical Properties: Malleability, Ductility, Conductivity, Sonority", "s7_met", [], ["Differentiate metals and non-metals by physical properties."]),
                    ("Chemical Reactions with Oxygen and Water; Rusting and Prevention", None, ["s7_met"], ["Compare metal/non-metal oxides and explain corrosion prevention."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 5", "Changes Around Us: Physical and Chemical", 19, doc7_sci, [
                ("Physical vs Chemical Changes", [
                    ("Reversible Physical Changes and Crystallisation", "s7_chg", [], ["Identify physical changes where no new substance forms."]),
                    ("Chemical Changes, Indicators of Reaction, and Rusting", None, ["s7_chg"], ["Recognise chemical changes involving new substance formation, gas evolution, or colour change."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 6", "Adolescence: A Stage of Growth and Change", 19, doc7_sci, [
                ("Puberty, Health, and Well-Being", [
                    ("Physical and Emotional Changes During Adolescence", None, [], ["Describe puberty changes, secondary sexual characteristics, and hormonal roles."]),
                    ("Adolescent Nutrition, Hygiene, and Life Skills", None, [], ["Understand balanced nutrition, personal hygiene, and mental well-being."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 7", "Heat Transfer in Nature", 19, doc7_sci, [
                ("Modes of Heat Transfer", [
                    ("Conduction in Solids (Conductors and Insulators)", "s7_heat", [], ["Explain heat conduction and everyday applications of conductors/insulators."]),
                    ("Convection in Fluids (Land and Sea Breezes) and Radiation", None, ["s7_heat"], ["Explain convection currents, land/sea breezes, and thermal radiation."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 8", "Measurement of Time and Motion", 19, doc7_sci, [
                ("Timekeeping and Speed", [
                    ("Simple Pendulum and Units of Time", "s7_time", [], ["Determine time period of a simple pendulum and use SI units of time."]),
                    ("Speed, Uniform vs Non-Uniform Motion, and Distance-Time Graphs", None, ["s7_time"], ["Calculate speed and plot/interpret distance-time graphs."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 9", "Life Processes in Animals", 19, doc7_sci, [
                ("Animal Nutrition, Respiration, Circulation, and Excretion", [
                    ("Human Digestive System and Ruminant Digestion", None, [], ["Trace ingestion, digestion, absorption, and egestion in animals."]),
                    ("Respiration, Circulatory System, and Excretion", None, [], ["Explain breathing vs cellular respiration, blood transport, and excretory organs."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 10", "Life Processes in Plants", 19, doc7_sci, [
                ("Plant Nutrition, Transport, and Reproduction", [
                    ("Photosynthesis and Modes of Nutrition in Plants", None, [], ["Explain autotrophic nutrition, stomata, and heterotrophic plants."]),
                    ("Transport of Water/Minerals and Plant Respiration", None, [], ["Describe xylem/phloem transport and gas exchange in plants."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 11", "Light: Shadows and Reflections", 19, doc7_sci, [
                ("Rectilinear Propagation and Reflection", [
                    ("Transparent, Translucent, Opaque Objects and Shadows", "s7_light", [], ["Explain shadow formation and pinhole camera using rectilinear propagation of light."]),
                    ("Reflection in Plane Mirrors and Lateral Inversion", None, ["s7_light"], ["Describe characteristics of images formed by plane mirrors."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 12", "Earth, Moon, and the Sun", 19, doc7_sci, [
                ("Earth-Moon-Sun System", [
                    ("Rotation, Revolution, and Seasons", None, [], ["Explain day-night cycle and seasonal changes due to Earth's axial tilt."]),
                    ("Phases of the Moon and Solar/Lunar Eclipses", None, ["s7_light"], ["Explain lunar phases and eclipse geometry using shadows."]),
                ]),
            ], "Astronomy / Earth Science"),
        ],
        ["Curiosity: Textbook of Science for Grade 7 (NCERT)"],
    )

    doc7_ss1 = make_src_doc(
        "ncert-class07-sst-exploring-society-p1-2026-27",
        "Exploring Society: India and Beyond Grade 7 Part 1 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/gees1ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-sst-exploring-society-p1-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    doc7_ss2 = make_src_doc(
        "ncert-class07-sst-exploring-society-p2-2026-27",
        "Exploring Society: India and Beyond Grade 7 Part 2 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/gees2ps.pdf",
        "syllabus/sources/CBSE/ncert-class07-sst-exploring-society-p2-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        7,
        "Social Science",
        "Social Science (Exploring Society: India and Beyond Parts 1 & 2)",
        "social-science.json",
        [doc7_ss1, doc7_ss2],
        [
            simple_chapter("Part 1 - Chapter 1", "Geographical Diversity of India", 21, doc7_ss1, [
                ("Physiographic Divisions of India", [
                    ("Himalayas, Northern Plains, Peninsular Plateau, Coastal Plains, and Islands", None, [], ["Locate and describe India's major physiographic regions on maps."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 1 - Chapter 2", "Understanding the Weather", 21, doc7_ss1, [
                ("Elements and Instruments of Weather", [
                    ("Temperature, Atmospheric Pressure, Wind, Humidity, and Precipitation", None, [], ["Explain how weather elements are measured and recorded."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 1 - Chapter 3", "Climates of India", 21, doc7_ss1, [
                ("Indian Monsoon and Climatic Regions", [
                    ("Factors Determining Climate and the Monsoon Mechanism", None, [], ["Analyse seasonal rainfall patterns, regional climates, and climate-livelihood links."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 1 - Chapter 4", "New Beginnings: Cities and States", 21, doc7_ss1, [
                ("Second Urbanisation and Mahajanapadas", [
                    ("Janapadas, Mahajanapadas, and Early Republics (Ganas/Sanghas)", "ss7_maha", [], ["Trace political and urban transformations in the first millennium BCE."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 5", "The Rise of Empires", 21, doc7_ss1, [
                ("Mauryan and Early Empires", [
                    ("Kautilya, Chandragupta Maurya, and Ashoka's Dhamma", None, ["ss7_maha"], ["Analyse Mauryan administration, edicts, and imperial expansion."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 6", "The Age of Reorganisation", 21, doc7_ss1, [
                ("Post-Mauryan Kingdoms and Cultural Synthesis", [
                    ("Shungas, Satavahanas, Indo-Greeks, Kushanas, and Sangam Age", None, ["ss7_maha"], ["Examine trade, coinage, and regional kingdoms of the post-Mauryan period."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 7", "The Gupta Era: An Age of Tireless Creativity", 21, doc7_ss1, [
                ("Gupta Polity, Science, Art, and Literature", [
                    ("Gupta Governance and Cultural Achievements", None, ["ss7_maha"], ["Evaluate contributions in mathematics, astronomy, medicine, metallurgy, and literature."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 8", "How the Land Becomes Sacred", 21, doc7_ss1, [
                ("Sacred Geography and Cultural Integration", [
                    ("Pilgrimage Networks, Rivers, Mountains, and Shared Heritage", None, [], ["Understand how sacred sites fostered cultural exchange across India."]),
                ]),
            ], "Theme C — Cultural Heritage"),
            simple_chapter("Part 1 - Chapter 9", "From the Rulers to the Ruled: Types of Governments", 21, doc7_ss1, [
                ("Forms of Government", [
                    ("Monarchy, Dictatorship, Oligarchy, and Democracy", "ss7_gov", [], ["Compare different forms of government and key features of democracy."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 1 - Chapter 10", "The Constitution of India — An Introduction", 21, doc7_ss1, [
                ("Constitutional Foundations", [
                    ("Making of the Constitution, Preamble, Fundamental Rights, and Duties", None, ["ss7_gov"], ["Explain core Constitutional values: justice, liberty, equality, and fraternity."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 1 - Chapter 11", "From Barter to Money", 21, doc7_ss1, [
                ("Evolution of Money", [
                    ("Limitations of Barter and Functions of Money", "ss7_money", [], ["Explain double coincidence of wants and evolution from commodity/metallic coins to digital money."]),
                ]),
            ], "Theme E — Economics"),
            simple_chapter("Part 1 - Chapter 12", "Understanding Markets", 21, doc7_ss1, [
                ("Markets, Price Discovery, and Supply Chains", [
                    ("Types of Markets (Weekly, Retail, Wholesale, Online)", None, ["ss7_money"], ["Examine how buyers, sellers, and intermediaries interact in markets."]),
                ]),
            ], "Theme E — Economics"),
            simple_chapter("Part 2 - Chapter 1", "The Story of Indian Farming", 15, doc7_ss2, [
                ("Agriculture in India", [
                    ("Cropping Seasons, Soils, Irrigation, and Sustainable Farming", None, [], ["Analyse agricultural diversity, challenges, and food security in India."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 2 - Chapter 2", "India and Her Neighbours", 15, doc7_ss2, [
                ("Regional Geography and Ties", [
                    ("Geographical, Historical, and Cultural Links with Neighbouring Countries", None, [], ["Identify India's land and maritime neighbours and shared regional ties."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 2 - Chapter 3", "Empires and Kingdoms: 6th to 10th Centuries", 15, doc7_ss2, [
                ("Early Medieval Regional Kingdoms", [
                    ("Harshavardhana, Pallavas, Chalukyas, Rashtrakutas, Palas, and Cholas", None, [], ["Trace political dynamics, temple architecture, and local self-governance."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 2 - Chapter 4", "Turning Tides: 11th and 12th Centuries", 15, doc7_ss2, [
                ("Transitions in the 11th-12th Centuries", [
                    ("Political Shifts, Invasions, and Cultural Developments", None, [], ["Analyse regional powers and socio-political transformations prior to the Delhi Sultanate."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 2 - Chapter 5", "India, a Home to Many", 15, doc7_ss2, [
                ("Migration, Cultural Assimilation, and Pluralism", [
                    ("Communities Settling in India and Cultural Exchange", None, [], ["Explore how diverse communities became part of India's composite heritage."]),
                ]),
            ], "Theme C — Cultural Heritage"),
            simple_chapter("Part 2 - Chapter 6", "The State, the Government, and You", 15, doc7_ss2, [
                ("State Government and Citizen Rights", [
                    ("State Legislature, Executive, Public Services, and Civic Engagement", None, ["ss7_gov"], ["Explain how state governments function and deliver public welfare."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 2 - Chapter 7", "Infrastructure: Engine of India's Development", 15, doc7_ss2, [
                ("Physical and Social Infrastructure", [
                    ("Transport, Energy, Digital, Health, and Education Infrastructure", None, [], ["Evaluate how infrastructure supports economic and human development."]),
                ]),
            ], "Theme E — Economics"),
            simple_chapter("Part 2 - Chapter 8", "Banks and the Magic of Finance", 15, doc7_ss2, [
                ("Banking, Savings, and Credit", [
                    ("Functions of Banks, Deposits, Loans, Interest, and Digital Payments", None, ["ss7_money"], ["Understand how banks intermediate savings and credit safely."]),
                ]),
            ], "Theme E — Economics"),
        ],
        [
            "Exploring Society: India and Beyond — Grade 7 Part 1 (NCERT)",
            "Exploring Society: India and Beyond — Grade 7 Part 2 (NCERT)",
        ],
    )

    # ========================== CLASS 8 ==========================
    doc8_eng = make_src_doc(
        "ncert-class08-english-poorvi-2026-27",
        "Poorvi — Textbook of English for Grade 8 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/hepr1ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-english-poorvi-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        8,
        "English",
        "English (Poorvi)",
        "english.json",
        [doc8_eng],
        [
            english_unit(1, "Wit and Wisdom", [
                ("The Wit that Won Hearts", "Story", "Analyse intelligence, tact, and problem-solving in narrative."),
                ("A Concrete Example", "Poem", "Appreciate humour and irony in verse."),
                ("Wisdom Paves the Way", "Drama / Story", "Explore moral reasoning and characterisation."),
            ], 15, doc8_eng),
            english_unit(2, "Values and Dispositions", [
                ("A Tale of Valour: Major Somnath Sharma and the Battle of Badgam", "Biographical Prose", "Honour courage, duty, and historical heroism."),
                ("Somebody's Mother", "Poem", "Reflect on empathy, kindness, and poetic narrative."),
                ("Verghese Kurien—I Too Had A Dream", "Autobiographical Extract", "Understand social entrepreneurship and cooperation."),
            ], 15, doc8_eng),
            english_unit(3, "Mystery and Magic", [
                ("The Case of the Fifth Word", "Mystery Story", "Develop inferential reading and deductive reasoning."),
                ("The Magic Brush of Dreams", "Poem", "Explore narrative poetry and imagination."),
                ("Spectacular Wonders", "Non-fiction", "Engage with descriptive and expository writing."),
            ], 15, doc8_eng),
            english_unit(4, "Environment", [
                ("The Cherry Tree", "Story", "Appreciate ecological patience and nurturing nature (Ruskin Bond)."),
                ("Harvest Hymn", "Poem", "Explore lyrical gratitude for nature's bounty (Sarojini Naidu)."),
                ("Waiting for the Rain", "Prose", "Analyse environmental dependence and empathy."),
            ], 15, doc8_eng),
            english_unit(5, "Science and Curiosity", [
                ("Feathered Friend", "Science Fiction", "Analyse Arthur C. Clarke's sci-fi storytelling and theme."),
                ("Magnifying Glass", "Poem", "Observe minute wonders through poetic imagery."),
                ("Bibha Chowdhuri: The Beam of Light that Lit the Path for Women in Indian Science", "Biography", "Celebrate Indian women pioneers in physics and scientific temper."),
            ], 15, doc8_eng),
        ] + english_skills_chapters(doc8_eng, 5),
        ["Poorvi: Textbook of English for Grade 8 (NCERT)"],
    )

    doc8_m1 = make_src_doc(
        "ncert-class08-maths-ganita-prakash-p1-2026-27",
        "Ganita Prakash Part I — Textbook of Mathematics for Grade 8 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/hegp1ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-maths-ganita-prakash-p1-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    doc8_m2 = make_src_doc(
        "ncert-class08-maths-ganita-prakash-p2-2026-27",
        "Ganita Prakash Part II — Textbook of Mathematics for Grade 8 (NCERT)",
        "https://ncert.nic.in/textbook/pdf/hegp2ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-maths-ganita-prakash-p2-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        8,
        "Mathematics",
        "Mathematics (Ganita Prakash Parts I & II)",
        "mathematics.json",
        [doc8_m1, doc8_m2],
        [
            simple_chapter("Part I - Chapter 1", "A Square and A Cube", 15, doc8_m1, [
                ("Squares, Cubes, and Roots", [
                    ("Properties of Square Numbers and Square Roots", "m8_sq", [], ["Identify perfect squares and compute square roots."]),
                    ("Perfect Cubes and Cube Roots", None, ["m8_sq"], ["Identify cubic numbers and compute cube roots."]),
                ]),
            ], "Number System", about_page=5),
            simple_chapter("Part I - Chapter 2", "Power Play", 15, doc8_m1, [
                ("Exponents and Powers", [
                    ("Laws of Exponents (Positive, Zero, and Negative Powers)", "m8_exp", ["m8_sq"], ["Apply exponent laws to simplify expressions."]),
                    ("Scientific Notation for Very Large and Very Small Numbers", None, ["m8_exp"], ["Express quantities in standard scientific form."]),
                ]),
            ], "Number System", about_page=5),
            simple_chapter("Part I - Chapter 3", "A Story of Numbers", 15, doc8_m1, [
                ("History of Number Systems", [
                    ("Evolution of Numeration Across Civilisations and Place-Value Base Systems", None, [], ["Compare Egyptian, Roman, Mayan, Babylonian, and Hindu-Arabic decimal place-value systems."]),
                ]),
            ], "Number System / History of Mathematics", about_page=5),
            simple_chapter("Part I - Chapter 4", "Quadrilaterals", 15, doc8_m1, [
                ("Properties of 4-Sided Polygons", [
                    ("Angle Sum and Classification of Quadrilaterals", "m8_quad", [], ["Classify trapezium, kite, parallelogram, rhombus, rectangle, and square."]),
                    ("Properties of Parallelograms, Rectangles, Rhombuses, and Squares", None, ["m8_quad"], ["Prove and apply side, angle, and diagonal properties of quadrilaterals."]),
                ]),
            ], "Geometry", about_page=5),
            simple_chapter("Part I - Chapter 5", "Number Play", 15, doc8_m1, [
                ("Divisibility and Algebraic Puzzles", [
                    ("Number Properties, Parity, and Divisibility Proof Techniques", None, [], ["Use algebraic representation to justify number tricks and divisibility rules."]),
                ]),
            ], "Computational Thinking", about_page=5),
            simple_chapter("Part I - Chapter 6", "We Distribute, Yet Things Multiply", 15, doc8_m1, [
                ("Algebraic Multiplication and Identities", [
                    ("Distributive Property and Multiplication of Polynomials", "m8_poly", [], ["Multiply monomials, binomials, and algebraic expressions."]),
                    ("Standard Algebraic Identities and Geometric Visualisation", None, ["m8_poly"], ["Derive and apply (a+b)^2, (a-b)^2, and a^2-b^2."]),
                ]),
            ], "Algebra"),
            simple_chapter("Part I - Chapter 7", "Proportional Reasoning-1", 15, doc8_m1, [
                ("Direct Proportion and Ratios", [
                    ("Ratios, Unit Rates, and Direct Variation", "m8_prop1", [], ["Solve direct proportion problems using tables, ratios, and graphs."]),
                ]),
            ], "Arithmetic"),
            simple_chapter("Part II - Chapter 1", "Fractions in Disguise", 15, doc8_m2, [
                ("Percentages and Financial Applications", [
                    ("Conversions Between Fractions, Decimals, and Percentages", "m8_pct", [], ["Compute percentage increase/decrease and comparisons."]),
                    ("Discount, Profit/Loss, Tax, and Compound Interest Ideas", None, ["m8_pct"], ["Apply percentages to commercial and financial contexts."]),
                ]),
            ], "Arithmetic", about_page=5),
            simple_chapter("Part II - Chapter 2", "The Baudhayana-Pythagoras Theorem", 15, doc8_m2, [
                ("Right-Angled Triangles Theorem", [
                    ("Statement, Geometric Proofs, and Pythagorean Triples", "m8_pyth", ["m8_sq"], ["Understand Baudhayana's Sulbasutra formulation and Pythagoras theorem."]),
                    ("Applications of Baudhayana-Pythagoras Theorem", None, ["m8_pyth"], ["Compute unknown sides and distances in right-angled triangle problems."]),
                ]),
            ], "Geometry", about_page=5),
            simple_chapter("Part II - Chapter 3", "Proportional Reasoning-2", 15, doc8_m2, [
                ("Pie Charts and Inverse Proportion", [
                    ("Constructing and Interpreting Pie Charts", None, ["m8_prop1", "m8_pct"], ["Represent proportional data using sector angles in pie charts."]),
                    ("Inverse Proportion", None, ["m8_prop1"], ["Model and solve inverse variation problems (xy = k)."]),
                ]),
            ], "Arithmetic & Data", about_page=5),
            simple_chapter("Part II - Chapter 4", "Exploring Some Geometric Themes", 15, doc8_m2, [
                ("3D Geometry and Fractals", [
                    ("Visualising 3D Solids, Nets, and Euler's Formula", None, [], ["Relate faces, edges, and vertices of polyhedra."]),
                    ("Introduction to Self-Similarity and Fractals", None, [], ["Explore iterative geometric patterns and fractal structures."]),
                ]),
            ], "Geometry", about_page=5),
            simple_chapter("Part II - Chapter 5", "Tales by Dots and Lines", 15, doc8_m2, [
                ("Arithmetic Mean and Line Graphs", [
                    ("Weighted/Arithmetic Mean and Data Interpretation", None, [], ["Interpret arithmetic mean as balance point and summary measure."]),
                    ("Line Graphs for Time-Series and Continuous Data", None, [], ["Plot and interpret line graphs."]),
                ]),
            ], "Statistics", about_page=5),
            simple_chapter("Part II - Chapter 6", "Algebra Play", 15, doc8_m2, [
                ("Algebraic Modelling and Factorisation", [
                    ("Modelling Situations with Algebraic Expressions and Equations", None, ["m8_poly"], ["Formulate and solve algebraic models of puzzles and real scenarios."]),
                ]),
            ], "Algebra", about_page=5),
            simple_chapter("Part II - Chapter 7", "Area", 15, doc8_m2, [
                ("Areas of Triangles and Quadrilaterals", [
                    ("Area of Parallelograms and Triangles", "m8_area", ["m8_quad"], ["Derive and compute areas of parallelograms and triangles."]),
                    ("Area of Trapeziums, Rhombuses, and General Polygons", None, ["m8_area"], ["Decompose polygons to find areas of trapeziums and quadrilaterals."]),
                ]),
            ], "Mensuration", about_page=5),
        ],
        ["Ganita Prakash Grade 8 Part I (NCERT)", "Ganita Prakash Grade 8 Part II (NCERT)"],
    )

    doc8_sci = make_src_doc(
        "ncert-class08-science-curiosity-2026-27",
        "Curiosity — Textbook of Science for Grade 8 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/hecu1ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-science-curiosity-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    build_syllabus_file(
        8,
        "Science",
        "Science (Curiosity)",
        "science.json",
        [doc8_sci],
        [
            simple_chapter("Chapter 1", "Exploring the Investigative World of Science", 19, doc8_sci, [
                ("Scientific Method and Inquiry", [
                    ("Designing Investigations, Hypotheses, and Scientific Temper", None, [], ["Formulate investigative questions and understand experimental design."]),
                ]),
            ], "Nature of Science"),
            simple_chapter("Chapter 2", "The Invisible Living World: Beyond Our Naked Eye", 19, doc8_sci, [
                ("Microorganisms and Cell Basics", [
                    ("Cell Structure Overview and Microscopes", "s8_micro", [], ["Observe cells and microorganisms using magnification."]),
                    ("Bacteria, Fungi, Protozoa, Algae, Viruses: Beneficial and Harmful Roles", None, ["s8_micro"], ["Explain fermentation, nitrogen fixation, food spoilage, and microbial diseases."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 3", "Health: The Ultimate Treasure", 19, doc8_sci, [
                ("Communicable and Non-Communicable Diseases, Immunity", [
                    ("Dimensions of Health and Disease Prevention", "s8_health", ["s8_micro"], ["Distinguish infectious and lifestyle diseases and transmission modes."]),
                    ("Vaccination, Antibiotics, and Public Health", None, ["s8_health"], ["Explain how vaccines build immunity and rational use of antibiotics."]),
                ]),
            ], "Biology"),
            simple_chapter("Chapter 4", "Electricity: Magnetic and Heating Effects", 19, doc8_sci, [
                ("Effects of Electric Current", [
                    ("Heating Effect of Current and Applications", None, [], ["Explain Joule heating in appliances and safety fuses."]),
                    ("Magnetic Effect of Current, Electromagnets, and Electric Bell", None, [], ["Construct and explain electromagnets and Oersted's observation."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 5", "Exploring Forces", 19, doc8_sci, [
                ("Forces and Interactions", [
                    ("Contact Forces (Muscular, Friction) and Non-Contact Forces (Magnetic, Electrostatic, Gravitational)", "s8_force", [], ["Classify forces and analyse balanced vs unbalanced effects."]),
                    ("Friction: Causes, Advantages, Disadvantages, and Reduction", None, ["s8_force"], ["Explain factors affecting friction and methods to increase or reduce friction."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 6", "Pressure, Winds, Storms, and Cyclones", 19, doc8_sci, [
                ("Pressure in Solids, Liquids, and Gases", [
                    ("Pressure = Force / Area and Fluid Pressure", "s8_pres", ["s8_force"], ["Calculate pressure and demonstrate atmospheric and liquid pressure."]),
                    ("Wind Generation, Thunderstorms, and Cyclones", None, ["s8_pres"], ["Explain how pressure differences drive winds and tropical cyclones, plus safety measures."]),
                ]),
            ], "Physics / Earth Science"),
            simple_chapter("Chapter 7", "Particulate Nature of Matter", 19, doc8_sci, [
                ("Particle Model of Matter", [
                    ("Particles, Interparticle Spaces, and Attraction in Solids, Liquids, Gases", "s8_part", [], ["Explain compressibility, diffusion, and states of matter using the particle model."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 8", "Nature of Matter: Elements, Compounds, and Mixtures", 19, doc8_sci, [
                ("Pure Substances and Mixtures", [
                    ("Elements and Compounds", "s8_elem", ["s8_part"], ["Distinguish elements and compounds based on fixed composition and properties."]),
                    ("Homogeneous and Heterogeneous Mixtures", None, ["s8_elem"], ["Differentiate mixtures from compounds and classify types of mixtures."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 9", "The Amazing World of Solutes, Solvents, and Solutions", 19, doc8_sci, [
                ("Solutions and Solubility", [
                    ("Solute, Solvent, Saturated and Unsaturated Solutions", None, ["s8_elem"], ["Prepare solutions and explain saturation."]),
                    ("Factors Affecting Solubility and Concentration Ideas", None, ["s8_elem"], ["Investigate effect of temperature and particle size on dissolution."]),
                ]),
            ], "Chemistry"),
            simple_chapter("Chapter 10", "Light: Mirrors and Lenses", 19, doc8_sci, [
                ("Curved Mirrors and Lenses", [
                    ("Laws of Reflection and Spherical Mirrors (Concave and Convex)", "s8_opt", [], ["Trace image formation by concave and convex mirrors and list their uses."]),
                    ("Refraction, Convex and Concave Lenses, and Dispersion", None, ["s8_opt"], ["Compare converging and diverging lenses and explain white light dispersion."]),
                ]),
            ], "Physics"),
            simple_chapter("Chapter 11", "Keeping Time with the Skies", 19, doc8_sci, [
                ("Astronomical Timekeeping and Calendars", [
                    ("Apparent Motion of Sun, Moon, and Stars; Lunar and Solar Calendars", None, [], ["Relate celestial cycles to days, months, seasons, and traditional Indian calendars."]),
                ]),
            ], "Astronomy / Earth Science"),
            simple_chapter("Chapter 12", "How Nature Works in Harmony", 19, doc8_sci, [
                ("Ecosystems and Ecological Balance", [
                    ("Biotic and Abiotic Components, Food Chains, and Food Webs", None, [], ["Analyse energy flow and interdependence within ecosystems."]),
                    ("Biodiversity Conservation and Ecosystem Resilience", None, [], ["Evaluate human impact on habitats and conservation strategies."]),
                ]),
            ], "Biology / Ecology"),
            simple_chapter("Chapter 13", "Our Home: Earth, a Unique Life Sustaining Planet", 19, doc8_sci, [
                ("Planetary Habitability and Earth Systems", [
                    ("Conditions Supporting Life on Earth (Atmosphere, Water, Magnetic Field, Distance from Sun)", None, [], ["Explain why Earth sustains life and how human stewardship protects planetary boundaries."]),
                ]),
            ], "Earth Science"),
        ],
        ["Curiosity: Textbook of Science for Grade 8 (NCERT)"],
    )

    doc8_ss1 = make_src_doc(
        "ncert-class08-sst-exploring-society-p1-2026-27",
        "Exploring Society: India and Beyond Grade 8 Part 1 (NCERT, Reprint 2026-27)",
        "https://ncert.nic.in/textbook/pdf/hees1ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-sst-exploring-society-p1-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2025",
    )
    doc8_ss2 = make_src_doc(
        "ncert-class08-sst-exploring-society-p2-2026-27",
        "Exploring Society: India and Beyond Grade 8 Part 2 (NCERT, Jan 2026; Revised Mar 2026)",
        "https://ncert.nic.in/textbook/pdf/hees2ps.pdf",
        "syllabus/sources/CBSE/ncert-class08-sst-exploring-society-p2-prelims.pdf",
        "2026-27",
        "NCERT / CBSE",
        "official_textbook",
        "2026",
    )
    build_syllabus_file(
        8,
        "Social Science",
        "Social Science (Exploring Society: India and Beyond Parts 1 & 2)",
        "social-science.json",
        [doc8_ss1, doc8_ss2],
        [
            simple_chapter("Part 1 - Chapter 1", "Natural Resources and Their Use", 21, doc8_ss1, [
                ("Types and Sustainable Management of Natural Resources", [
                    ("Renewable and Non-Renewable Resources; Resource Distribution", None, [], ["Classify natural resources and evaluate sustainable vs over-exploitative use."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 1 - Chapter 2", "Reshaping India's Political Map", 21, doc8_ss1, [
                ("Medieval India: Delhi Sultanate to Regional Kingdoms", [
                    ("Political Transitions from 13th to 17th Centuries", "ss8_med", [], ["Trace political shifts across Delhi Sultanate, Vijayanagara, and Mughal empires."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 3", "The Rise of the Marathas", 21, doc8_ss1, [
                ("Maratha Swarajya and Confederacy", [
                    ("Chhatrapati Shivaji Maharaj, Administration, and Maratha Expansion", None, ["ss8_med"], ["Analyse Maratha governance, military strategy, and cultural patronage."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 4", "The Colonial Era in India", 21, doc8_ss1, [
                ("British Colonial Rule and Economic Impact", [
                    ("East India Company Expansion, Revenue Policies, and Deindustrialisation", "ss8_col", ["ss8_med"], ["Examine how colonial policies transformed Indian economy, forests, and society."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 1 - Chapter 5", "Universal Franchise and India's Electoral System", 21, doc8_ss1, [
                ("Elections and Voting Rights", [
                    ("Universal Adult Franchise, Election Commission, and Electoral Process", None, [], ["Explain how free and fair elections operate in India."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 1 - Chapter 6", "The Parliamentary System: Legislature and Executive", 21, doc8_ss1, [
                ("Union Parliament and Executive", [
                    ("Lok Sabha, Rajya Sabha, Lawmaking, and Council of Ministers", "ss8_parl", [], ["Explain parliamentary accountability, legislative procedure, and executive roles."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 1 - Chapter 7", "Factors of Production", 21, doc8_ss1, [
                ("Land, Labour, Capital, and Entrepreneurship", [
                    ("Four Factors of Production and Technology", None, [], ["Identify land, labour, physical/human capital, and entrepreneurship in production."]),
                ]),
            ], "Theme E — Economics"),
            simple_chapter("Part 2 - Chapter 1", "World Geography: Some Glimpses", 17, doc8_ss2, [
                ("Global Physiography and Regions", [
                    ("Major World Regions, Resources, and Human-Environment Linkages", None, [], ["Examine key geographical features and regions across continents."]),
                ]),
            ], "Theme A — Geography"),
            simple_chapter("Part 2 - Chapter 2", "India's Long Road to Independence", 17, doc8_ss2, [
                ("Indian National Movement", [
                    ("Early Resistance, 1857, Socio-Religious Reform, and Gandhian Mass Movements", None, ["ss8_col"], ["Trace key phases of the freedom struggle leading to 1947 Independence."]),
                ]),
            ], "Theme B — History"),
            simple_chapter("Part 2 - Chapter 3", "A Journey Through Indian Architecture", 17, doc8_ss2, [
                ("Architectural Heritage of India", [
                    ("Rock-Cut Caves, Temple Styles (Nagara, Dravida, Vesara), Indo-Islamic, and Colonial Architecture", None, [], ["Identify stylistic features and cultural synthesis in Indian architecture."]),
                ]),
            ], "Theme C — Cultural Heritage"),
            simple_chapter("Part 2 - Chapter 4", "The Role of the Judiciary in Our Society", 17, doc8_ss2, [
                ("Indian Judicial System", [
                    ("Independence of Judiciary, Court Hierarchy, Rule of Law, and Judicial Review", None, ["ss8_parl"], ["Explain the structure and constitutional role of the Supreme Court, High Courts, and district courts (March 2026 revised NCERT chapter)."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 2 - Chapter 5", "Citizenship: Rights and Duties", 17, doc8_ss2, [
                ("Constitutional Citizenship", [
                    ("Fundamental Rights, Fundamental Duties, and Civic Responsibility", None, ["ss8_parl"], ["Relate constitutional rights and duties to active democratic citizenship."]),
                ]),
            ], "Theme D — Governance and Democracy"),
            simple_chapter("Part 2 - Chapter 6", "Dynamics of Population", 17, doc8_ss2, [
                ("Demography and Human Resources", [
                    ("Population Distribution, Density, Growth, Age Composition, and Human Capital", None, [], ["Interpret demographic indicators and population-development links."]),
                ]),
            ], "Theme E — Economics / Geography"),
            simple_chapter("Part 2 - Chapter 7", "India's Urban Landscape", 17, doc8_ss2, [
                ("Urbanisation and Sustainable Cities", [
                    ("Urban Growth, Planning Challenges, Migration, and Infrastructure", None, [], ["Analyse drivers and sustainability challenges of Indian urbanisation."]),
                ]),
            ], "Theme E — Economics / Geography"),
            simple_chapter("Part 2 - Chapter 8", "Cultural Currents: 13th to 17th Centuries", 17, doc8_ss2, [
                ("Bhakti, Sufi, and Literary Traditions", [
                    ("Bhakti and Sufi Movements, Regional Languages, Music, and Painting", None, ["ss8_med"], ["Examine devotional traditions and cultural synthesis between the 13th and 17th centuries."]),
                ]),
            ], "Theme C — Cultural Heritage"),
        ],
        [
            "Exploring Society: India and Beyond — Grade 8 Part 1 (NCERT)",
            "Exploring Society: India and Beyond — Grade 8 Part 2 (NCERT, Revised Mar 2026)",
        ],
        notes="Part 2 Chapter 4 ('The Role of the Judiciary in Our Society') reflects the March 2026 revised NCERT edition (Order No. 15-5/2026-NCERT).",
    )


if __name__ == "__main__":
    build_all_cbse_middle()
    print("CBSE Classes 6-8 generated successfully.")
