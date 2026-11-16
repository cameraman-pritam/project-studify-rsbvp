# RSBVP 2026–27 Science Exhibition Guide & Presentation Points
**Project Name:** Project Studify (Adaptive AI Learning & Scheduling Ecosystem)  
**Theme:** AI for Better Life / Smart Education  
**Level:** Rajya Stariya Bal Vaigyanik Pradarshani (RSBVP) $\rightarrow$ Rashtriya Bal Vaigyanik Pradarshani (RBVP)

---

## 1. Quick Elevator Pitch (1 Minute)
> "Judges, every year millions of students prepare for competitive exams like JEE, NEET, and NDA with rigid, linear timetables. The moment a student falls sick or skips a single day, the whole schedule collapses, leading to guilt, cramming, and burnout. 
> 
> **Project Studify** solves this through a 100% offline-first adaptive learning ecosystem. It breaks down entire exam syllabi into Directed Acyclic Graphs (DAG), synthesizes infinite daily practice problems procedurally, evaluates answers using Bayesian Knowledge Tracing and Item Response Theory, and dynamically recalibrates the student's study timeline on the fly. 
> 
> Most importantly: it requires **zero external cloud APIs**, operates completely on local hardware, and guarantees complete data privacy for every student in India."

---

## 2. Alignment with NCERT RSBVP Evaluation Criteria

| Evaluation Criterion | Weightage | How Project Studify Excels |
| :--- | :--- | :--- |
| **Originality & Innovation** | 15% | Moves beyond static planners. Uses DAG prerequisite backtracking to identify foundational learning leaks (e.g., catching algebra gaps when calculus fails). |
| **Scientific & Mathematical Rigor** | 15% | Implements validated algorithms: Bayesian Knowledge Tracing (HMM), Item Response Theory (ICC models), Elo rating, and Genetic Knapsack scheduling. |
| **Workmanship & Engineering** | 15% | High-performance C++ Crow backend daemon connected to a modern React 19 / Tailwind CSS v4 frontend with full lazy loading and unit testing. |
| **Utility & Societal Impact** | 15% | 100% offline-capable. Students in remote or low-connectivity regions have access to cutting-edge adaptive educational AI without paying for cloud subscriptions. |
| **Economic Feasibility / Atmanirbhar Bharat** | 10% | Zero recurring cloud API bills. Runs on low-cost consumer laptops, school computer labs, or single-board computers (Raspberry Pi). |

---

## 3. Live Demonstration Script for Exhibition Booth

1. **Step 1: The Landing Page & Route Selection (`/`)**
   - Show judges the pre-loaded academic tracks: JEE Main/Advanced, NEET-UG, NDA & NA, and CBSE 10/11/12.
   - Explain how all 68+ chapters and micro-concepts are indexed locally with exam weightages.

2. **Step 2: The Adaptive Timeline (`/timeline`)**
   - Demonstrate the custom timeline controls: adjust daily hours (e.g. 6 hours/day), duration (12 months), and rest days.
   - Click **"Simulate Skipped Day"**: Show judges how the Genetic Remapper immediately captures deferred micro-tasks and re-slots them into upcoming focus blocks without overloading the student.

3. **Step 3: Algorithmic Practice (DPP) (`/practice`)**
   - Click **"Generate Another Variation"**: Point out how question parameters change dynamically while testing the exact same competency.
   - Submit answers and show real-time IRT scoring and explanation feedback.

4. **Step 4: The DAG Knowledge Space (`/analytics`)**
   - Open the interactive DAG dependency tree.
   - Click on **"Rotational Dynamics"** (flagged as deficit). Show how the graph traces back to **"Vectors & Coordinate Geometry"**, proving the app diagnoses root causes rather than just assigning lower marks.

5. **Step 5: Engine Telemetry & C++ Status (`/settings`)**
   - Show judges the backend health badge and how offline fallback operates deterministically in browser memory.

---

## 4. Tough Questions Judges Might Ask (And Winning Answers)

* **Q: "Why not just use ChatGPT or a cloud LLM to generate schedules?"**  
  * **Ans:** "LLMs are probabilistic, expensive, cloud-dependent, and suffer from hallucinations when balancing strict time constraints. Studify uses deterministic graph algorithms and Bayesian mathematics that execute in under 5 milliseconds locally with zero privacy risk and zero cloud cost."

* **Q: "How do you avoid overwhelming the student after they miss 3 days?"**  
  * **Ans:** "Our scheduler uses a Knapsack algorithm with a Cognitive Fatigue cap. Instead of doubling study hours the next day, it expands the calendar duration slightly, prioritizes high-yield DAG nodes, and leaves scheduled rest days intact."

* **Q: "Can this syllabus data be updated for other state boards?"**  
  * **Ans:** "Yes! The syllabus structure is fully modular JSON/JS. Any state board or vocational curriculum can be ingested by adding chapter nodes and their prerequisite edges."
