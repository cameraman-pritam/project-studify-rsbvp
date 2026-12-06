___
# Project Dossier: Project Studify (Adaptive AI Learning & Scheduling Ecosystem)
**Exhibition Level:** RSBVP 2026–27 (Rashtriya Bal Vaigyanik Pradarshani)  
**Theme:** AI for Better Life / Smart Education  
**Architecture:** Local-First, Offline-Capable, C++ Powered Core with On-Device Neural Network (ANN) & Graph-Based Knowledge Mapping  

---

## 1. Executive Summary & Core Objective
**Project studify** is an advanced, privacy-preserving software application designed to solve student burnout, cognitive fatigue, and the one-size-fits-all limitation of traditional academic scheduling. 

Instead of treating a syllabus as a static PDF or relying on cloud-dependent AI APIs, the system parses course outlines, maps conceptual dependencies using a **Directed Acyclic Graph (DAG)**, runs continuous diagnostic testing via custom algorithms, evaluates open or semi structured answers using a lightweight **local Artificial Neural Network (ANN)**, and dynamically reconfigures study schedules in real time—all operating completely offline on local hardware.

---

## 2. Problem Statement & Soscietal Impact
* **The Student Crisis:** Students face rigid, linear school curriculums and unstructured semester syllabus. Traditional study plans assume uniform learning speeds, leading to severe cramming, high anxiety, and unaddressed foundational learning gaps. Students don't know what to learn, and usually waste time against something with lower weightage, while they skip topics of higher marks.
* **The Cloud-Privacy Dilemma:** Existing digital study planners require uploading personal coursework, academic performance records, and study habits to external third-party cloud servers.
* **The Solution:** A local-first sentinel application that diagnoses root conceptual gaps, generates its own localized daily practice problems (DPP), and automatically constructs a personalized, adaptive time-blocked schedule without compromising user privacy or requiring active internet connectivity.

---

## 3. Prior Art & Competitive Edge
| Feature Dimension      | Existing Prior Art (Commercial / Cloud EdTech)                            | Project Studify (Proposed Innovation)                                                       |
| :--------------------- | :------------------------------------------------------------------------ | :------------------------------------------------------------------------------------------ |
| **Data Privacy**       | Cloud-dependent; uploads personal data and syllabi to external servers.   | **100% Local-First / Offline-First**; runs entirely on-device with zero data leakage.       |
| **Content Generation** | Relies on static pre-authored question banks or costly cloud LLM APIs.    | **Algorithmic DPP Synthesis**; dynamically generates unique practice variations on the fly. |
| **Progress Tracking**  | Linear progression (Topic A $\rightarrow$ Topic B $\rightarrow$ Topic C). | **DAG Knowledge-Space Mapping**; traces backward to fix root foundational gaps.             |
| **Technical Stack**    | Python/Node.js web wrappers dependent on heavy cloud backends.            | **High-Performance C++ Core**; custom-built math, graph, and neural network structures.     |

---

## 4. Key Architectural Modules

### Module a: The Syllabus Parser & Knowledge-Space Graph
* **Function:** Extracts modules, milestones, and deadlines from standard curriculum files.
* **Innovation:** Maps concepts into a **Directed Acyclic Graph (DAG)** where nodes represent micro-concepts and edges represent prerequisite dependencies. If a student struggles with a advanced topic, the graph traces backward to isolate the exact foundational weakness from earlier grades.

### Module B: Adaptive Diagnostic & Algorithmic DPP Engine
* **Function:** Tests student comprehension through targeted micro-assessments.
* **Innovation:** Rather than pulling static questions from the internet, it uses a parameterized generation engine to create infinite, unique practice problems tailored to the student's exact failure profile.

### Module C: Local Ann Answer Evaluator & Competency Algorithm
* **Function:** Analyzes student responses and grades conceptual understanding.
* **Innovation:** Implements a lightweight, quantized Artificial Neural Network (ANN) in standard C++ to evaluate semi-structured answers, it doe so by comparing student answers to a base answer generated with the question itself.

### Module D: Dynamic Schedule Remapper
* **Function:** Automatically rebuilds the student's calendar.
* **Innovation:** Translates diagnostic outputs into time-blocked allocations, expanding study time for weak nodes and compressing review time for mastered concepts.

---

## 5. Alignment with RSBVP 2026–27 Criteria
1. **Originality & Innovativeness (15%):** Moves beyond template-based study apps by combining local ANN evaluation with DAG-based prerequisite backtracking.
2. **Technical Skills & Workmanship (15%):** Built using robust C++ code structures, custom matrix classes, and local neural network layers rather than relying on external black-box cloud scripts.
3. **Educational Value & Utility (15%):** Directly tackles student mental health, learning inequality, and infrastructure limitations (rural/offline usability) in alignment with *Atmanirbhar Bharat*.