# Project Studify (RSBVP 2026–27)

Adaptive AI learning, answer-similarity evaluation, and mathematical study scheduling ecosystem built with:

- **Backend:** C++20 + Crow C++ (`http://127.0.0.1:8080`)
- **Answer Similarity ANN:** LibTorch C++ Frontend (`AnswerGraderNet`, trained via `studify-train`)
- **Scheduling Engine:** Custom mathematical C++ algorithm (Beta mastery estimation, exponential learning-curve regression, retention spacing, 2-stage greedy + local optimization, event-driven recalibration)
- **Persistence:** SQLite via abstract repository interfaces (`backend/include/persistence.hpp`, Oracle-ready)
- **Frontend:** React 19 + Vite 8 + Tailwind CSS v4 (`frontend/`)
- **Syllabus Database:** 60 validated canonical Draft 2020-12 JSON files across CBSE & CISCE Classes 6–12 (`syllabus/`)

---

## 1. How to Run (Existing Build)

### Option A — Local Native Run (Recommended for Development)

1. **Start the Crow C++ Backend** (listens on `0.0.0.0:8080`, reachable at `http://127.0.0.1:8080`):
   ```bash
   ./backend/build/backend-studify
   ```
   - Loads the trained ANN checkpoint from `backend/models/grader_model.bin` (override with `STUDIFY_MODEL_PATH`).
   - Persists student profiles, assessments, knowledge states, sessions, and schedule versions in `backend/data/studify.db` (override with `STUDIFY_DB_PATH`).

2. **Start the ReactJS Frontend** (in a second terminal):
   ```bash
   cd frontend
   bun install
   bun run dev --host 127.0.0.1 --port 5173
   ```
   - Ensure `frontend/.env` contains `VITE_API_BASE_URL=http://127.0.0.1:8080`.
   - Open `http://127.0.0.1:5173` in your browser.

### Option B — Docker (Backend on `127.0.0.1:8080`)

Ensure the Docker daemon is running (`sudo systemctl start docker`; if kernel modules were upgraded recently, reboot first so `overlay` and `nf_tables` load).

**Using plain `docker` (no Compose plugin required):**
```bash
docker build -t studify-backend ./backend
docker run --rm --name studify-backend \
  -p 127.0.0.1:8080:8080 \
  -v "$(pwd)/backend/models:/app/models" \
  -v "$(pwd)/backend/data:/app/data" \
  -v "$(pwd)/backend/datasets:/app/datasets:ro" \
  -v "$(pwd)/syllabus:/app/syllabus:ro" \
  studify-backend
```

**Or using Docker Compose** (if `docker-compose` is installed, e.g. `sudo pacman -S docker-compose` on Arch):
```bash
docker compose up --build
```

Then start the frontend locally:
```bash
cd frontend && bun install && bun run dev --host 127.0.0.1 --port 5173
```

---

## 2. How to Recreate From Scratch

### Prerequisites

- **C++ Toolchain:** `g++` or `clang++` (C++20 support), `cmake >= 3.25`, `git`, `wget`, `unzip`
- **System Libraries:** SQLite3 development headers (`sqlite` / `libsqlite3-dev`), optional GoogleTest (`gtest` / `libgtest-dev`)
- **Frontend Runtime:** `bun` (or Node.js)
- **Python 3** (optional, only if regenerating/validating `syllabus/` JSON files)

### Step 1 — Fetch Local C++ Third-Party Dependencies

`backend/CMakeLists.txt` auto-detects dependencies in `backend/third_party/` (or system `/opt/libtorch` + installed Crow/nlohmann_json):

```bash
mkdir -p backend/third_party && cd backend/third_party

# 1. LibTorch 2.6.0 CPU (cxx11 ABI)
wget -q --show-progress https://download.pytorch.org/libtorch/cpu/libtorch-cxx11-abi-shared-with-deps-2.6.0%2Bcpu.zip -O libtorch.zip
unzip -q libtorch.zip && rm libtorch.zip

# 2. Standalone Asio, Crow C++, and nlohmann/json
git clone --depth 1 --branch asio-1-32-0 https://github.com/chriskohlhoff/asio.git asio
git clone --depth 1 https://github.com/CrowCpp/Crow.git Crow
git clone --depth 1 --branch v3.11.3 https://github.com/nlohmann/json.git json

cd ../..
```

### Step 2 — Configure & Build the C++ Backend, Trainer, and Tests

```bash
cmake -S backend -B backend/build -DCMAKE_BUILD_TYPE=Release
cmake --build backend/build --parallel "$(nproc)"
```

This builds:
- `backend/build/studify-train` — Offline LibTorch ANN trainer & evaluator CLI
- `backend/build/backend-studify` — Crow C++ REST API server
- `backend/build/studify-tests` — GoogleTest unit & integration suite (when GTest is installed)

### Step 3 — Inspect Datasets & Train the LibTorch ANN

The primary ASAG dataset lives in `backend/datasets/MohlerASAG/`. Training is an explicit offline operation (never auto-started by the HTTP server):

```bash
# Inspect datasets and verify question-grouped zero-leakage splits
./backend/build/studify-train --inspect-only --dataset backend/datasets --report-dir backend/models

# Train with 5-fold question-grouped cross-validation and save best checkpoint
./backend/build/studify-train \
  --dataset backend/datasets/MohlerASAG \
  --output backend/models/grader_model.bin \
  --features 16 \
  --loss mse \
  --cv-folds 5 \
  --epochs 150 \
  --patience 20 \
  --seed 42

# Re-evaluate an existing checkpoint on held-out val/test splits
./backend/build/studify-train \
  --dataset backend/datasets/MohlerASAG \
  --output backend/models/grader_model.bin \
  --eval-only \
  --loss mse
```

Artifacts produced in `backend/models/`:
- `grader_model.bin` (best validation checkpoint)
- `grader_model.bin.latest.bin` & `grader_model.bin.opt.pt` (for `--resume`)
- `grader_model.bin.meta.json`, `training_report.json`, `training_report.md`, `dataset_report.json`

### Step 4 — Configure & Build the Frontend

```bash
cd frontend
cp .env.example .env   # sets VITE_API_BASE_URL=http://127.0.0.1:8080
bun install
bun run build
cd ..
```

### Step 5 — Run All Verification Tests

```bash
# C++ GoogleTest suite (ANN dataset/inference, scheduling engine, SQLite persistence)
ctest --test-dir backend/build --output-on-failure

# Frontend Vitest suite, production Vite build, and oxlint
cd frontend && bun run test && bun run build && bun run lint
```

### Step 6 — (Optional) Regenerate & Validate Syllabus JSON Database

To rebuild and validate the 60 canonical CBSE & CISCE JSON files under `syllabus/`:

```bash
python3 syllabus/scripts/build_cbse_middle.py
python3 syllabus/scripts/build_cbse_sec.py
python3 syllabus/scripts/build_cisce_up.py
python3 syllabus/scripts/build_cisce_sec.py
python3 syllabus/scripts/validate_syllabus.py
```

---

## 3. Useful Endpoints (`http://127.0.0.1:8080`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Server, ANN, scheduling engine, and SQLite readiness |
| `GET` | `/api/v1/info` | Backend version and capabilities |
| `GET` | `/api/v1/openapi.json` | OpenAPI 3.0 specification |
| `GET` | `/api/v1/answers/status` | Trained ANN checkpoint status and metrics |
| `POST` | `/api/v1/answers/compare` | Compare `reference_answer` and `student_answer` via LibTorch ANN |
| `GET` | `/api/v1/syllabi` | List loaded canonical syllabi and composite tracks |
| `POST` | `/api/v1/schedules/generate` | Generate adaptive schedule using C++ mathematical engine |
| `POST` | `/api/v1/schedules/recalculate` | Recalculate future sessions while preserving completed history |
| `GET` | `/api/v1/schedules/current` | Retrieve current persisted schedule |
| `POST` | `/api/v1/students/{id}/assessments` | Submit assessment evidence, update Beta mastery, and recalibrate |
