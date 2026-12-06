# Relevant Datasets for Training the C++ ANN Answer Evaluator
**Project Studify** (RSBVP 2026–27)  
**Target Module:** Module C (On-Device C++ Artificial Neural Network for Semi-Structured Answer Scoring & Error Diagnostics)

---

## 1. Role of the ANN in Project Studify
In Project Studify, the C++ Artificial Neural Network (ANN) runs locally via `Crow.cpp` to evaluate semi-structured student answers (e.g., explanations, numerical derivations, formula steps) without relying on external cloud LLM APIs.

The C++ ANN typically operates as a lightweight, quantized Multi-Layer Perceptron (MLP) or classifier that takes an engineered feature vector (e.g., semantic similarity, token overlap, numerical tolerance, unit presence, Levenshtein edit distance, concept keywords) and outputs:
1. **Predicted Score:** $[0.0, 1.0]$ or multi-class rating (*Correct*, *Partially Correct*, *Misconception*, *Contradictory*).
2. **Error Taxonomy:** (*Conceptual Prerequisite Gap*, *Calculation Slip*, *Unit/Sign Error*).
3. **BKT Telemetry Update:** Feeding observed outcomes into Bayesian Knowledge Tracing.

---

## 2. Recommended Datasets

### A. Gold-Standard Automated Short Answer Grading (ASAG) Datasets

#### 1. ASAP-SAS (The Hewlett Foundation: Short Answer Scoring)
* **Source:** Kaggle (The Hewlett Foundation)
* **Domain:** STEM, Biology, Physical Sciences, Humanities
* **Size:** ~17,000+ student responses across 10 distinct prompt sets
* **Format:** Prompt, Reference Answer / Rubric, Student Response, Human Expert Scores (0–3 or 0–4)
* **Why it fits Studify:** The benchmark dataset for training automated grading algorithms. High quality human inter-rater reliability.
* **Where to find:** Kaggle dataset search: `c/asap-sas`

#### 2. SciEntsBank (SemEval-2013 Task 7: Student Response Analysis)
* **Source:** University of North Texas / Hugging Face (`nkazi/SciEntsBank`)
* **Domain:** Elementary & Middle-School Physical Science, Earth Science, Life Sciences
* **Size:** ~10,000+ student answers across 197 assessment questions
* **Labels:** 5-way classification (*Correct*, *Partially Correct / Incomplete*, *Contradictory*, *Irrelevant*, *Non-domain*) and 2-way (*Correct* vs *Incorrect*)
* **Why it fits Studify:** Designed to test whether a student grasped the core scientific principle or holds an active misconception. Ideal for RSBVP science exhibition demonstration.

#### 3. Beetle Dataset
* **Source:** Hugging Face (`nkazi/beetle`) / Educational Dialogue Research
* **Domain:** Physics (Basic Electricity, DC Circuits, Ohm's Law, Voltage, Resistance)
* **Size:** 5,000+ student responses to 56 questions from the Beetle II intelligent tutoring dialogue system
* **Labels:** Detailed semantic alignment (*Correct*, *Partially Correct*, *Contradictory*)
* **Why it fits Studify:** 100% focused on basic physics and electrical circuits—directly matches Class 10/11 Physics and JEE/NEET foundational modules.

#### 4. EngSAF (Engineering Short Answer Feedback) 
* **Source:** ArXiv / AIEd Research Repositories (2024)
* **Domain:** Engineering mechanics, physics, applied mathematics
* **Content:** Thousands of student answers with reference solutions, point scores, and annotated error types
* **Why it fits Studify:** Captures formula-based reasoning and multi-step STEM explanations.

#### Dataset used: Quora Question pairs
- **Content:** Questions by users on quora
- **Usage:** To match student answers with generated base answers

---

### B. Competitive Exam & Indian Curriculum STEM Datasets (JEE / NEET / Boards)

#### 5. JEEBench
* **Source:** GitHub (`jee-bench` / AI Research benchmark)
* **Domain:** Advanced Pre-Engineering (IIT JEE-Advanced 2016–2023)
* **Size:** 515 challenging problems across Physics, Chemistry, and Mathematics
* **Content:** Multi-step numerical, algebraic, and conceptual problems with canonical ground truth solutions
* **Why it fits Studify:** Provides authentic benchmark questions for testing whether the student's solution matches the exact analytical answer expected in Indian engineering entrance exams.

#### 6. MedQA & AIIMS/NEET Biomedical Question Datasets
* **Source:** Hugging Face / GitHub
* **Domain:** Biology (Botany & Zoology), Organic Chemistry, Medical Sciences
* **Content:** Thousands of diagnostic medical science questions with detailed reasoning rubrics
* **Why it fits Studify:** Ideal for calibrating the NEET-UG study route and grading student explanations of physiological mechanisms (e.g. human endocrine system, genetics).

#### 7. NCERT Exemplar & CBSE Board Free-Response Questions
* **Source:** NCERT National Open Educational Repository
* **Domain:** Classes 10, 11, 12 (Physics, Chemistry, Mathematics, Biology)
* **Content:** Official short-answer and long-answer questions with stepwise marking schemes (1-mark, 2-mark, 3-mark criteria)
* **Why it fits Studify:** Directly aligns with the NCERT evaluation standards for RSBVP/RBVP.

---

### C. Student Interaction & Knowledge Tracing Datasets (For BKT & IRT)

#### 8. ASSISTments Benchmark Datasets (2009–2017 Skill Builders)
* **Source:** ASSISTments.org / Educational Data Mining Repository
* **Size:** Millions of interaction records across mathematical problem sets
* **Features:** Student ID, Problem ID, Skill/Concept Tag, Attempt Count, First Response Time, Correctness, Hint Usage
* **Why it fits Studify:** Gold standard for pre-computing priors for Bayesian Knowledge Tracing:
  - Initial knowledge $P(L_0)$
  - Learn rate $P(T)$
  - Guess rate $P(G)$
  - Slip rate $P(S)$

#### 9. EdNet (by Riiid Labs)
* **Source:** AIEd Public Research / GitHub
* **Size:** 130+ million student test-prep interaction logs
* **Why it fits Studify:** World's largest open dataset on student preparation trajectories, tracking how students progress across sequential problem sets.

#### 10. PRM800K & GSM8k-Error
* **Source:** OpenAI / Math Reasoning Benchmarks
* **Size:** 800,000+ step-level mathematical reasoning annotations
* **Content:** Step-by-step math solutions labeled with positive/negative step correctness
* **Why it fits Studify:** Helps the ANN identify the *exact step* where a student deviated into an algebraic error.

---

## 3. Recommended Feature Extraction Pipeline for C++ ANN
To train a lightweight neural network in standard C++ without Python runtime dependencies:

```
                      [Student Answer] + [Reference Key]
                                      │
                                      ▼
                        Feature Extraction Pipeline
     ┌────────────────────────────────┬────────────────────────────────┐
     ▼                                ▼                                ▼
[Text Semantic Features]    [Numerical / Formula Feat.]    [Length & Token Feat.]
• Jaccard Token Overlap     • Relative Numerical Delta     • Character Length Ratio
• TF-IDF Cosine Similarity  • Sign & Magnitude Check       • Missing Concept Penalties
• FastText / Quantized      • Physical Unit Match          • Normalized Levenshtein
  Word Vector Distance        (e.g., m/s vs km/h)            Similarity
     └────────────────────────────────┬────────────────────────────────┘
                                      │
                                      ▼
                     Vector X ∈ ℝ¹⁶ (16-D Feature Vector)
                                      │
                                      ▼
                     Lightweight C++ ANN (MLP Structure)
                      Input: 16 Nodes
                      Hidden Layer 1: 32 Nodes (ReLU)
                      Hidden Layer 2: 16 Nodes (ReLU)
                      Output Layer: 1 Node (Sigmoid: Score ∈ [0, 1])
                                      │
                                      ▼
                      Estimated Grade & BKT Telemetry Update
```

---

## 4. Next Steps When Ready to Train
1. **Download & Clean:** Download SciEntsBank and Beetle from Hugging Face (`datasets` library in Python) or ASAP-SAS from Kaggle.
2. **Feature Extraction Script:** Run a lightweight Python preprocessing script to compute the 16-dimensional feature vectors.
3. **Export Weights to C++:** Train the MLP with PyTorch or Scikit-learn, export the weight matrices $W_1, W_2, W_3$ and bias vectors $b_1, b_2, b_3$ to a simple binary or JSON file, and load them directly into your C++ Crow engine for instant, zero-dependency inference.
