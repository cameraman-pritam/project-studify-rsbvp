# Crow Backend API Specification (C++ 20 / Crow.cpp)
**Project Studify** (RSBVP 2026–27)

## 1. Overview
The C++ core is powered by **Crow** (a fast, header-only C++ web framework similar to Flask/FastAPI). It runs as an on-device local daemon on `http://127.0.0.1:8080` to provide sub-millisecond schedule optimization, DAG traversals, and answer grading without transmitting personal study telemetry outside the machine.

---

## 2. Endpoints

### 2.1 Health & Engine Diagnostics
* **Method:** `GET`
* **Route:** `/api/v1/health`
* **Response:**
```json
{
  "status": "healthy",
  "engine": "Crow.cpp / C++20 Core",
  "version": "1.2.0",
  "latencyMs": 1.2
}
```

---

### 2.2 Schedule Generation
* **Method:** `POST`
* **Route:** `/api/v1/schedule/generate`
* **Description:** Runs Topological Sort on the syllabus DAG followed by a Knapsack/Genetic schedule builder across specified duration.
* **Request Payload:**
```json
{
  "syllabusId": "jee",
  "durationMonths": 12,
  "dailyHours": 6,
  "offDaysPerWeek": 1
}
```
* **Response:**
```json
{
  "syllabusId": "jee",
  "totalDays": 360,
  "dailyHours": 6,
  "calibrationVersion": 1,
  "timelineDays": [
    {
      "dayNumber": 1,
      "date": "2026-11-17",
      "isRestDay": false,
      "hoursAllocated": 6.0,
      "tasks": [
        {
          "id": "task-0-0",
          "chapterId": "phy-kinematics",
          "chapterName": "Kinematics & Vectors",
          "concept": "Vectors & Resolution",
          "allocatedHours": 3.0,
          "completed": false
        }
      ]
    }
  ]
}
```

---

### 2.3 Dynamic Schedule Recalibration
* **Method:** `POST`
* **Route:** `/api/v1/schedule/recalibrate`
* **Description:** Reallocates missed hours from skipped days or inserts prerequisite backtracks without exceeding the student's daily cognitive threshold.
* **Request Payload:**
```json
{
  "currentTimeline": { ... },
  "missedDays": 1,
  "testDeficitChapters": ["Rotational Dynamics & COM"],
  "revisedHours": 6
}
```

---

### 2.4 Algorithmic DPP Question Synthesis
* **Method:** `POST`
* **Route:** `/api/v1/dpp/generate`
* **Description:** Generates randomized numerical parameters satisfying physical constraints for requested chapters.
* **Request Payload:**
```json
{
  "subject": "Physics",
  "chapterId": "phy-kinematics",
  "difficulty": "Medium",
  "count": 4
}
```

---

### 2.5 ANN Semi-Structured Answer Evaluation
* **Method:** `POST`
* **Route:** `/api/v1/evaluate/ann`
* **Description:** Employs an on-device quantized Artificial Neural Network written in C++ with custom matrix multiplication routines to score open and numerical student reasoning.
* **Request Payload:**
```json
{
  "questionId": "q-algo-1",
  "studentAnswer": "Range R = 80 m, calculated using u^2 sin(2*30)/10",
  "expectedKey": "80 m"
}
```
* **Response:**
```json
{
  "isCorrect": true,
  "confidence": 0.94,
  "bktDelta": 0.12,
  "feedback": "Correct application of projectile range equation on flat surface."
}
```

---

### 2.6 Knowledge Graph Inspection
* **Method:** `GET`
* **Route:** `/api/v1/knowledge-graph/:syllabusId`
* **Description:** Returns the adjacency list and prerequisite dependencies for DAG visualization and topological ordering.
