# Project Studify — C++ Backend Architecture

## 1. Components

- **`backend-studify`** (`src/main.cpp`, `src/api_server.cpp`): Crow C++ HTTP REST server listening on `0.0.0.0:8080` (mapped to `127.0.0.1:8080` on the host).
- **`studify-train`** (`src/train.cpp`): Explicit offline LibTorch C++ training & evaluation CLI for the answer-similarity ANN.
- **`studify_core`** (`src/syllabus_loader.cpp`, `src/scheduling_engine.cpp`, `src/persistence_sqlite.cpp`): Static syllabus DAG loader, mathematical adaptive scheduling engine, and SQLite repository persistence.
- **`studify-tests`** (`tests/*.cpp`): GoogleTest unit & integration test suite.

## 2. LibTorch ANN & Dataset Pipeline (`answer_grader_ann.hpp`, `dataset_pipeline.hpp`)

- **Dataset Audit Findings**:
  - `backend/datasets/MohlerASAG/csv/` contains `raw-oe-00001.csv` (2,273 rows) and `raw-ce-00001.csv` (169 rows) across 87 questions (`EXX.QXX`), with human average grades `score_avg` in `[0.0, 5.0]` (mean `4.184` / `0.832` normalized).
  - `cleaned-*.csv` and `parsed-*.csv` are derived representations of the exact same 2,442 records and are explicitly skipped to prevent 3x duplicate leakage.
  - `backend/datasets/questions.csv` is Quora Question Pairs (404,351 rows of `question1, question2, is_duplicate` 0/1) and is excluded by default from ASAG continuous regression (`--include-quora` available if desired).
  - Deduplication merges 163 duplicate `(ref, stu)` pairs and resolves 3 conflicting-label groups, leaving 2,279 unique pairs across 87 question groups.
  - Splitting is **question-grouped** (`train=1,614` / 61 groups, `val=312` / 13 groups, `test=353` / 13 groups) with verified zero group or pair overlap across splits.
- **Model & Features**:
  - Preserves `AnswerGraderNetImpl` (`in_dim -> 64 -> 32 -> 16 -> 1`, `GELU -> SiLU -> SiLU -> Sigmoid`).
  - Upgraded engineered pair features from 8 (`v1`) to 16 (`v2`: adding stemmed F1, word bigram F1, char 3-gram cosine, normalized Levenshtein similarity, token LCS ratio, numeric match rate, negation mismatch flag, symmetric length diff). On 5-fold question-grouped CV over MohlerASAG, 16 features improved CV Pearson `r` from `0.4970` to `0.5317` and ROC-AUC from `0.7752` to `0.7908`, and expanded prediction range from `[0.44, 0.99]` to `[0.05, 0.99]`.
- **CLI Commands**:
  ```bash
  ./backend/build/studify-train --inspect-only --dataset backend/datasets --report-dir backend/models
  ./backend/build/studify-train --dataset backend/datasets/MohlerASAG --output backend/models/grader_model.bin --features 16 --loss mse --cv-folds 5 --epochs 150 --patience 20 --seed 42
  ./backend/build/studify-train --dataset backend/datasets/MohlerASAG --output backend/models/grader_model.bin --eval-only --loss mse
  ```

## 3. Local Persistence & Oracle Migration Path (`include/persistence.hpp`)

The scheduling engine and Crow HTTP controllers depend strictly on domain structs (`studify_types.hpp`) and abstract repository interfaces (`StudentRepository`, `KnowledgeStateRepository`, `AssessmentRepository`, `SessionRepository`, `ScheduleRepository`, `ModelMetadataRepository`).

- **Current Implementation**: `SqlitePersistenceStore` (`src/persistence_sqlite.cpp`) using WAL mode, foreign keys, prepared statements, and `schema_migrations` (`v1`).
- **Future Oracle Database Integration**:
  1. Implement `OraclePersistenceStore` inheriting from the 6 repository interfaces using OCCI / ODPI-C.
  2. Mirror the 7 normalized tables (`students`, `knowledge_states`, `assessments`, `study_sessions`, `revisions`, `schedules`, `model_metadata`) in Oracle DDL.
  3. Wire `OraclePersistenceStore` in `src/main.cpp` via configuration without modifying `SchedulingEngine` or `StudifyApiController`.

## 4. Docker Deployment (`backend/Dockerfile`, `docker-compose.yml`)

- Inside container: `STUDIFY_BIND_ADDR=0.0.0.0`, `STUDIFY_PORT=8080`.
- Host loopback publishing: `"127.0.0.1:8080:8080"`.
- Persistent bind mounts: `./backend/models:/app/models`, `./backend/data:/app/data`, `./syllabus:/app/syllabus:ro`.
