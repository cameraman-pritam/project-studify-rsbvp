# Project Studify: Master Syllabus Database
**Location:** `/home/pritam/Projects/project-rsbvp/syllabus`  
**Purpose:** Standardized knowledge mapping and academic curriculum catalog for Indian competitive examinations and school boards.

---

## 1. Directory Overview
```
syllabus/
├── index.json                       # Master index linking all tracks and schema metadata
├── pdfs/                            # Downloaded official curriculum PDF documents
│   ├── cbse-class10-maths.pdf
│   ├── cbse-class10-science.pdf
│   ├── cbse-class10-social-science.pdf
│   ├── cbse-class12-biology.pdf
│   ├── cbse-class12-chemistry.pdf
│   ├── cbse-class12-cs.pdf
│   ├── cbse-class12-maths.pdf
│   └── cbse-class12-physics.pdf
├── competitive/
│   ├── jee-main/syllabus.json       # NTA JEE Main (Physics, Chemistry, Mathematics)
│   ├── jee-advanced/syllabus.json   # IIT JEE Advanced (Advanced Physics, Chemistry, Maths)
│   ├── neet-ug/syllabus.json        # NMC/NTA NEET (Physics, Chemistry, Botany, Zoology)
│   ├── upsc-cse/syllabus.json       # UPSC Civil Services (Prelims GS/CSAT + Mains GS I-IV)
│   └── upsc-nda/syllabus.json       # UPSC NDA & NA (Maths Paper 1 + GAT Paper 2)
├── class-10/
│   ├── cbse/syllabus.json           # CBSE Class 10 Foundation (Maths, Science, Social)
│   ├── icse/syllabus.json           # CISCE ICSE Class 10 (Maths, Physics, Chem, Bio)
│   └── state-boards/syllabus.json   # State Boards SSC (Maharashtra, UP, Karnataka, TN)
└── class-12/
    ├── cbse/syllabus.json           # CBSE Class 12 Boards (PCM/PCB)
    ├── isc/syllabus.json            # CISCE ISC Class 12 (Maths, Physics, Chem)
    └── state-boards/syllabus.json   # State Boards HSC / Intermediate (PCM/PCB)
```

---

## 2. Integration with Studify Engines
* **DAG Knowledge Space:** Chapter and concept nodes from these JSON files are topologically sorted to detect prerequisite chains (e.g. Vectors $\rightarrow$ Kinematics $\rightarrow$ Laws of Motion).
* **Genetic Scheduling:** Daily hours from student profiles are allocated across the modules based on unit weightage percentages.
* **C++ Backend Ingestion:** The JSON format is directly parseable by modern C++ libraries (`nlohmann::json` or fast custom parser) for on-device timeline synthesis.
