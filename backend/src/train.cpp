#include "answer_grader_ann.hpp"
#include <algorithm>
#include <atomic>
#include <cctype>
#include <chrono>
#include <cmath>
#include <csignal>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

namespace fs = std::filesystem;

namespace {
std::atomic<bool> g_stop_requested{false};

void handleSignal(int) {
    g_stop_requested.store(true, std::memory_order_relaxed);
}
} // namespace

struct GradedSample {
    std::vector<float> features;
    float target_score;
};

struct RawRow {
    std::string ref_ans;
    std::string stu_ans;
    std::string q_key;
    float raw_score;
};

static std::string trim(const std::string& s) {
    size_t start = 0;
    while (start < s.size() && std::isspace(static_cast<unsigned char>(s[start]))) {
        ++start;
    }
    size_t end = s.size();
    while (end > start && std::isspace(static_cast<unsigned char>(s[end - 1]))) {
        --end;
    }
    return s.substr(start, end - start);
}

static std::string toLowerTrim(const std::string& s) {
    std::string out = trim(s);
    for (char& c : out) {
        c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    }
    return out;
}

static std::vector<std::string> splitCSVLine(const std::string& line) {
    std::vector<std::string> cols;
    std::string current;
    bool in_quotes = false;

    for (size_t i = 0; i < line.size(); ++i) {
        char c = line[i];
        if (c == '"') {
            if (in_quotes && i + 1 < line.size() && line[i + 1] == '"') {
                current.push_back('"');
                ++i;
            } else {
                in_quotes = !in_quotes;
            }
        } else if (c == ',' && !in_quotes) {
            cols.push_back(current);
            current.clear();
        } else {
            current.push_back(c);
        }
    }
    cols.push_back(current);
    return cols;
}

static fs::path resolveSearchRoot() {
    const std::vector<fs::path> candidates = {
        "/app/datasets",
        "datasets",
        "../datasets",
        "../../datasets",
        "../../../datasets"
    };
    for (const auto& p : candidates) {
        if (fs::exists(p) && fs::is_directory(p)) {
            return fs::weakly_canonical(p);
        }
    }
    return {};
}

static std::string resolveDefaultModelPath() {
    if (fs::exists("/app/models") && fs::is_directory("/app/models")) {
        return "/app/models/grader_model.bin";
    }
    return "grader_model.bin";
}

static std::unordered_map<std::string, std::string> loadQuestionRefMap(const fs::path& root) {
    std::unordered_map<std::string, std::string> ref_by_q;
    if (root.empty()) {
        return ref_by_q;
    }

    for (const auto& entry : fs::recursive_directory_iterator(root)) {
        if (!entry.is_regular_file()) {
            continue;
        }
        if (toLowerTrim(entry.path().filename().string()) != "questions.csv") {
            continue;
        }

        std::cout << "[READ] Loading reference answer map :: " << entry.path().string() << "\n";
        std::ifstream file(entry.path());
        std::string line;
        bool first = true;
        int q_col = -1, ref_col = -1;
        size_t mapped = 0;

        while (std::getline(file, line)) {
            if (line.empty()) {
                continue;
            }
            auto cols = splitCSVLine(line);
            if (first) {
                first = false;
                for (size_t i = 0; i < cols.size(); ++i) {
                    std::string h = toLowerTrim(cols[i]);
                    if (h == "question" || h == "qid" || h == "id" || h == "number") {
                        q_col = static_cast<int>(i);
                    }
                    if (h.find("answer") != std::string::npos ||
                        h.find("reference") != std::string::npos ||
                        h.find("key") != std::string::npos) {
                        ref_col = static_cast<int>(i);
                    }
                }
                continue;
            }
            if (q_col >= 0 && ref_col >= 0 && static_cast<int>(cols.size()) > std::max(q_col, ref_col)) {
                std::string k = trim(cols[q_col]);
                std::string v = trim(cols[ref_col]);
                if (!k.empty() && !v.empty()) {
                    ref_by_q[std::move(k)] = std::move(v);
                    ++mapped;
                }
            }
        }
        std::cout << "[READ] Mapped " << mapped << " question references from "
                  << entry.path().filename().string() << "\n";
    }
    return ref_by_q;
}

static size_t parseCompatibleCSV(
    const fs::path& csv_path,
    const std::unordered_map<std::string, std::string>& q_ref_map,
    std::vector<RawRow>& out_raw_rows,
    float& max_score_seen
) {
    std::cout << "[READ] Inspecting CSV :: " << csv_path.string() << "\n";
    std::ifstream file(csv_path);
    if (!file.is_open()) {
        std::cout << "[WARN] Unable to open file :: " << csv_path.filename().string() << "\n";
        return 0;
    }

    std::string line;
    bool is_header = true;
    int ref_idx = -1;
    int stu_idx = -1;
    int score_idx = -1;
    int q_idx = -1;
    size_t added_from_file = 0;
    size_t skipped_rows = 0;

    while (std::getline(file, line)) {
        if (line.empty()) {
            continue;
        }
        auto cols = splitCSVLine(line);

        if (is_header) {
            is_header = false;
            for (size_t i = 0; i < cols.size(); ++i) {
                std::string h = toLowerTrim(cols[i]);
                if (h.find("instructor") != std::string::npos ||
                    h.find("reference") != std::string::npos ||
                    h.find("model") != std::string::npos ||
                    h.find("ref_") != std::string::npos) {
                    ref_idx = static_cast<int>(i);
                } else if (h.find("student") != std::string::npos ||
                           h.find("response") != std::string::npos ||
                           h.find("stu_") != std::string::npos ||
                           h.find("answer") != std::string::npos) {
                    if (stu_idx < 0) {
                        stu_idx = static_cast<int>(i);
                    }
                } else if (h.find("score") != std::string::npos ||
                           h.find("grade") != std::string::npos ||
                           h.find("mark") != std::string::npos ||
                           h.find("label") != std::string::npos) {
                    if (score_idx < 0 || h.find("avg") != std::string::npos) {
                        score_idx = static_cast<int>(i);
                    }
                } else if (h == "question" || h == "qid" || h == "question_id") {
                    q_idx = static_cast<int>(i);
                }
            }

            if (stu_idx < 0 || score_idx < 0) {
                std::cout << "[SKIP] Incompatible header in " << csv_path.filename().string() << "\n";
                return 0;
            }
            continue;
        }

        int max_needed = std::max({ref_idx, stu_idx, score_idx, q_idx});
        if (max_needed < 0 || static_cast<int>(cols.size()) <= max_needed) {
            ++skipped_rows;
            continue;
        }

        std::string stu_ans = trim(cols[stu_idx]);
        std::string ref_ans = (ref_idx >= 0) ? trim(cols[ref_idx]) : "";
        std::string q_key   = (q_idx >= 0) ? trim(cols[q_idx]) : "";

        if (ref_ans.empty() && !q_key.empty()) {
            auto it = q_ref_map.find(q_key);
            if (it != q_ref_map.end()) {
                ref_ans = it->second;
            }
        }

        if (stu_ans.empty() || ref_ans.empty()) {
            ++skipped_rows;
            continue;
        }

        try {
            float sc = std::stof(trim(cols[score_idx]));
            if (std::isnan(sc) || std::isinf(sc)) {
                ++skipped_rows;
                continue;
            }
            if (sc > max_score_seen) {
                max_score_seen = sc;
            }
            out_raw_rows.push_back({std::move(ref_ans), std::move(stu_ans), std::move(q_key), sc});
            ++added_from_file;
        } catch (...) {
            ++skipped_rows;
        }
    }

    std::cout << "[PARSE] " << csv_path.filename().string()
              << " -> valid=" << added_from_file << " | skipped=" << skipped_rows << "\n";
    return added_from_file;
}

static bool loadAllCompatibleCSVs(const fs::path& target_path, std::vector<GradedSample>& out_samples) {
    if (target_path.empty() || !fs::exists(target_path)) {
        std::cout << "[ERROR] Dataset path does not exist :: " << target_path.string() << "\n";
        return false;
    }

    std::cout << "[SCAN] Searching for compatible CSV files under :: " << target_path.string() << "\n";
    fs::path search_root = fs::is_directory(target_path) ? target_path : target_path.parent_path();
    const auto q_ref_map = loadQuestionRefMap(search_root);

    std::vector<fs::path> csv_files;
    if (fs::is_directory(target_path)) {
        for (const auto& entry : fs::recursive_directory_iterator(target_path)) {
            if (!entry.is_regular_file()) {
                continue;
            }
            if (toLowerTrim(entry.path().extension().string()) == ".csv") {
                csv_files.push_back(entry.path());
            }
        }
        std::sort(csv_files.begin(), csv_files.end());
    } else {
        csv_files.push_back(target_path);
    }

    std::cout << "[SCAN] Found " << csv_files.size() << " total .csv file(s)\n";

    std::vector<RawRow> all_raw;
    float max_score_seen = 5.0f;
    size_t compatible_files = 0;

    for (const auto& csv_file : csv_files) {
        size_t added = parseCompatibleCSV(csv_file, q_ref_map, all_raw, max_score_seen);
        if (added > 0) {
            ++compatible_files;
        }
    }

    if (all_raw.empty()) {
        std::cout << "[ERROR] No valid training samples found across scanned CSV files\n";
        return false;
    }

    float scale = (max_score_seen <= 1.0f) ? 1.0f : (max_score_seen <= 5.0f ? 5.0f : max_score_seen);
    std::cout << "[FEAT] Extracting " << grader::kNumFeatures
              << " pair features across " << all_raw.size()
              << " samples (score scale=" << scale << ")\n";

    out_samples.reserve(all_raw.size());
    for (const auto& r : all_raw) {
        float norm_target = std::clamp(r.raw_score / scale, 0.0f, 1.0f);
        out_samples.push_back({grader::extractPairFeatures(r.ref_ans, r.stu_ans), norm_target});
    }

    std::cout << "[READY] Dataset loaded :: " << out_samples.size() << " samples from "
              << compatible_files << "/" << csv_files.size() << " compatible CSV file(s)\n";
    return true;
}

static void writeBinaryCheckpoint(
    const grader::AnswerGraderNet& model,
    const std::string& path,
    float lr,
    const char* tag,
    int epoch
) {
    fs::path p(path);
    if (p.has_parent_path() && !p.parent_path().empty() && !fs::exists(p.parent_path())) {
        std::error_code ec;
        fs::create_directories(p.parent_path(), ec);
    }
    grader::saveGraderBinary(model, path, lr);
    std::cout << "[WRITE:" << tag << "] Saved binary weights -> " << path
              << " (epoch=" << epoch << ", lr=" << std::setprecision(6) << lr << ")\n";
}

static void setOptimizerLR(torch::optim::Adam& optimizer, float new_lr) {
    for (auto& g : optimizer.param_groups()) {
        static_cast<torch::optim::AdamOptions&>(g.options()).lr(new_lr);
    }
}

int main(int argc, char* argv[]) {
    std::signal(SIGINT, handleSignal);
    std::signal(SIGTERM, handleSignal);

    std::cout << "[BOOT] Studify Answer-Grader LibTorch Trainer (C++23)\n";

    fs::path default_root = resolveSearchRoot();
    fs::path target_path = (argc > 1 && std::string(argv[1]).size() > 0)
                               ? fs::path(argv[1])
                               : (default_root.empty() ? fs::path("datasets/MohlerASAG") : (default_root / "MohlerASAG"));

    std::string model_path = (argc > 2 && std::string(argv[2]).size() > 0)
                               ? argv[2]
                               : resolveDefaultModelPath();
    std::string best_model_path = model_path + ".best.bin";

    int epochs = (argc > 3) ? std::stoi(argv[3]) : 500;
    if (epochs < 1) {
        std::cout << "[ERROR] Epoch count must be >= 1\n";
        return 1;
    }

    std::vector<GradedSample> samples;
    if (!loadAllCompatibleCSVs(target_path, samples)) {
        return 1;
    }

    std::cout << "[INIT] Building AnswerGraderNet (in=" << grader::kNumFeatures
              << ", hidden=64 -> 32 -> 16 -> 1, GELU + SiLU)\n";
    grader::AnswerGraderNet model(grader::kNumFeatures, 64);

    constexpr float base_lr = 0.002f;
    constexpr float min_lr = 1e-5f;
    constexpr float min_delta = 5e-5f;
    constexpr int plateau_patience = 3;

    float active_lr = base_lr;
    float loaded_lr = base_lr;
    if (grader::loadGraderBinary(model, model_path, loaded_lr)) {
        active_lr = std::clamp(loaded_lr, min_lr, base_lr);
        std::cout << "[READ:BIN] Resumed existing binary weights from " << model_path
                  << " (lr=" << active_lr << ")\n";
    } else {
        std::cout << "[INIT:BIN] Starting fresh weights (lr=" << active_lr << ")\n";
    }

    torch::optim::Adam optimizer(
        model->parameters(),
        torch::optim::AdamOptions(active_lr)
    );
    torch::nn::MSELoss criterion;

    std::vector<size_t> indices(samples.size());
    std::iota(indices.begin(), indices.end(), 0);
    std::mt19937 rng(42);

    float best_loss = 1e9f;
    int bad_epochs = 0;
    const size_t total_steps = samples.size();
    const size_t log_step_every = std::max<size_t>(1, total_steps / 6);

    std::cout << "[TRAIN] Starting training :: epochs=" << epochs
              << " | full_dataset_samples=" << total_steps
              << " | lr_schedule=Cosine+Plateau\n";

    for (int ep = 1; ep <= epochs; ++ep) {
        if (g_stop_requested.load(std::memory_order_relaxed)) {
            writeBinaryCheckpoint(model, model_path, active_lr, "INTERRUPT", ep - 1);
            break;
        }

        auto ep_start = std::chrono::steady_clock::now();
        model->train();
        std::shuffle(indices.begin(), indices.end(), rng);

        double epoch_loss_sum = 0.0;
        size_t step = 0;

        // Iterates over 100% of `samples` every single epoch
        for (size_t idx : indices) {
            if (g_stop_requested.load(std::memory_order_relaxed)) {
                break;
            }
            ++step;
            const auto& s = samples[idx];

            torch::Tensor x = torch::from_blob(
                                  const_cast<float*>(s.features.data()),
                                  {1, grader::kNumFeatures},
                                  torch::kFloat32
                              )
                                  .clone();
            torch::Tensor y = torch::tensor({{s.target_score}}, torch::kFloat32);

            optimizer.zero_grad();
            torch::Tensor pred = model->forward(x);
            torch::Tensor loss = criterion(pred, y);
            loss.backward();
            optimizer.step();

            double step_mse = loss.item<double>();
            epoch_loss_sum += step_mse;

            if (step % log_step_every == 0 || step == total_steps) {
                double run_avg = epoch_loss_sum / static_cast<double>(step);
                std::cout << "[STEP] epoch=" << ep << "/" << epochs
                          << " | iter=" << step << "/" << total_steps
                          << " | step_loss=" << std::fixed << std::setprecision(5) << step_mse
                          << " | run_avg=" << run_avg << "\n";
            }
        }

        if (g_stop_requested.load(std::memory_order_relaxed)) {
            writeBinaryCheckpoint(model, model_path, active_lr, "INTERRUPT", ep);
            break;
        }

        float avg_loss = static_cast<float>(epoch_loss_sum / static_cast<double>(total_steps));
        bool improved = false;
        if (avg_loss < best_loss - min_delta) {
            best_loss = avg_loss;
            bad_epochs = 0;
            improved = true;
        } else {
            ++bad_epochs;
        }

        // Dynamic LR: smooth cosine schedule across epochs + plateau decay when stagnant
        const double progress = (epochs > 1)
                                    ? static_cast<double>(ep - 1) / static_cast<double>(epochs - 1)
                                    : 1.0;
        const float cosine_factor = 0.5f * (1.0f + static_cast<float>(std::cos(3.14159265358979323846 * progress)));
        float target_lr = min_lr + (base_lr - min_lr) * cosine_factor;

        if (bad_epochs >= plateau_patience) {
            target_lr = std::max(min_lr, std::min(active_lr, target_lr) * 0.5f);
            bad_epochs = 0;
        } else if (target_lr > active_lr) {
            target_lr = active_lr;
        }

        float prev_lr = active_lr;
        active_lr = std::clamp(target_lr, min_lr, base_lr);
        setOptimizerLR(optimizer, active_lr);

        auto ep_end = std::chrono::steady_clock::now();
        double secs = std::chrono::duration<double>(ep_end - ep_start).count();

        std::cout << "[EPOCH] " << ep << "/" << epochs
                  << " | processed=" << step << "/" << total_steps
                  << " | avg_mse=" << std::fixed << std::setprecision(6) << avg_loss
                  << " | best_mse=" << best_loss
                  << " | bad_ep=" << bad_epochs
                  << " | lr=" << active_lr
                  << " | time=" << std::setprecision(2) << secs << "s\n";

        if (std::fabs(active_lr - prev_lr) > 1e-9f) {
            std::cout << "[LR:UPDATE] Dynamic LR adjusted :: "
                      << std::setprecision(6) << prev_lr << " -> " << active_lr << "\n";
        }

        if (improved) {
            writeBinaryCheckpoint(model, best_model_path, active_lr, "BEST", ep);
        }
        writeBinaryCheckpoint(model, model_path, active_lr, "LATEST", ep);
    }

    std::cout << "[DONE] Training session ended :: best_mse="
              << std::fixed << std::setprecision(6) << best_loss
              << " | lr=" << active_lr
              << " | bin=" << model_path << "\n";
    return 0;
}
