#include "answer_grader_ann.hpp"
#include "dataset_pipeline.hpp"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <csignal>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <nlohmann/json.hpp>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>

namespace fs = std::filesystem;

namespace {
std::atomic<bool> g_stop_requested{false};

void handleSignal(int) {
  g_stop_requested.store(true, std::memory_order_relaxed);
}

struct TrainConfig {
  fs::path dataset_path;
  std::string output_path;
  std::string report_dir;
  int epochs = 150;
  size_t batch_size = 64;
  float lr = 0.002f;
  uint32_t seed = 42;
  std::string device = "auto";
  int checkpoint_every = 25;
  int early_stop_patience = 20;
  int64_t feature_version = 2; // 1 => 8 features, 2 => 16 features
  std::string loss_name = "smoothl1";
  double weight_decay = 1e-3;
  int cv_folds = 0;
  bool resume = false;
  bool inspect_only = false;
  bool eval_only = false;
  bool include_quora = false;
  size_t quora_cap = 20000;
};

fs::path resolveDefaultDatasetPath() {
  const std::vector<fs::path> candidates = {
      "/app/datasets/MohlerASAG",
      "datasets/MohlerASAG",
      "backend/datasets/MohlerASAG",
      "../datasets/MohlerASAG",
      "../../datasets/MohlerASAG",
  };
  for (const auto &p : candidates) {
    if (fs::exists(p) && fs::is_directory(p)) {
      return fs::weakly_canonical(p);
    }
  }
  return fs::path("datasets/MohlerASAG");
}

std::string resolveDefaultOutputPath() {
  if (fs::exists("/app/models") && fs::is_directory("/app/models")) {
    return "/app/models/grader_model.bin";
  }
  if (fs::exists("backend") && fs::is_directory("backend")) {
    return "backend/models/grader_model.bin";
  }
  return "models/grader_model.bin";
}

void printUsage(const char *prog) {
  std::cout
      << "Usage: " << prog << " [options]\n"
      << "Options:\n"
      << "  --dataset <path>           Dataset file or directory (default: auto MohlerASAG)\n"
      << "  --output <path>            Best model checkpoint path (default: models/grader_model.bin)\n"
      << "  --report-dir <dir>         Directory for training_report.json/.md (default: output parent)\n"
      << "  --epochs <n>               Max training epochs (default: 150)\n"
      << "  --batch-size <n>           Mini-batch size (default: 64)\n"
      << "  --lr <float>               Initial learning rate (default: 0.002)\n"
      << "  --seed <uint>              Deterministic seed (default: 42)\n"
      << "  --device <auto|cpu|cuda>   Compute device (default: auto)\n"
      << "  --checkpoint-every <n>     Periodic latest checkpoint interval (default: 25)\n"
      << "  --patience <n>             Early stopping patience on val loss (default: 20)\n"
      << "  --features <8|16>          Feature set version: 8 (v1) or 16 (v2, default)\n"
      << "  --loss <smoothl1|mse|bce>  Training loss (default: smoothl1)\n"
      << "  --weight-decay <float>     AdamW weight decay (default: 0.001)\n"
      << "  --cv-folds <k>             Run k-fold question-grouped CV before final fit (default: 0)\n"
      << "  --resume                   Resume from <output>.latest.bin + .opt.pt if present\n"
      << "  --inspect-only             Validate datasets, check splits/leakage, print report and exit\n"
      << "  --eval-only                Evaluate existing --output checkpoint on val/test splits\n"
      << "  --include-quora            Include questions.csv paraphrase pairs if scanning root datasets/\n"
      << "  --quora-cap <n>            Max Quora pairs when --include-quora is set (0 = all, default: 20000)\n"
      << "  --help                     Show this help\n";
}

bool parseArgs(int argc, char *argv[], TrainConfig &cfg) {
  cfg.dataset_path = resolveDefaultDatasetPath();
  cfg.output_path = resolveDefaultOutputPath();

  for (int i = 1; i < argc; ++i) {
    std::string arg = argv[i];
    auto needVal = [&](const char *flag) -> std::string {
      if (i + 1 >= argc) {
        throw std::runtime_error(std::string("Missing value for ") + flag);
      }
      return argv[++i];
    };

    if (arg == "--help" || arg == "-h") {
      printUsage(argv[0]);
      return false;
    } else if (arg == "--dataset") {
      cfg.dataset_path = fs::path(needVal("--dataset"));
    } else if (arg == "--output") {
      cfg.output_path = needVal("--output");
    } else if (arg == "--report-dir") {
      cfg.report_dir = needVal("--report-dir");
    } else if (arg == "--epochs") {
      cfg.epochs = std::stoi(needVal("--epochs"));
    } else if (arg == "--batch-size") {
      cfg.batch_size = static_cast<size_t>(std::stoul(needVal("--batch-size")));
    } else if (arg == "--lr") {
      cfg.lr = std::stof(needVal("--lr"));
    } else if (arg == "--seed") {
      cfg.seed = static_cast<uint32_t>(std::stoul(needVal("--seed")));
    } else if (arg == "--device") {
      cfg.device = needVal("--device");
    } else if (arg == "--checkpoint-every") {
      cfg.checkpoint_every = std::stoi(needVal("--checkpoint-every"));
    } else if (arg == "--patience") {
      cfg.early_stop_patience = std::stoi(needVal("--patience"));
    } else if (arg == "--features") {
      int f = std::stoi(needVal("--features"));
      if (f == 8)
        cfg.feature_version = 1;
      else if (f == 16)
        cfg.feature_version = 2;
      else
        throw std::runtime_error("--features must be 8 or 16");
    } else if (arg == "--loss") {
      cfg.loss_name = needVal("--loss");
    } else if (arg == "--weight-decay") {
      cfg.weight_decay = std::stod(needVal("--weight-decay"));
    } else if (arg == "--cv-folds") {
      cfg.cv_folds = std::stoi(needVal("--cv-folds"));
    } else if (arg == "--resume") {
      cfg.resume = true;
    } else if (arg == "--inspect-only") {
      cfg.inspect_only = true;
    } else if (arg == "--eval-only") {
      cfg.eval_only = true;
    } else if (arg == "--include-quora") {
      cfg.include_quora = true;
    } else if (arg == "--quora-cap") {
      cfg.quora_cap = static_cast<size_t>(std::stoul(needVal("--quora-cap")));
    } else {
      throw std::runtime_error("Unknown option: " + arg);
    }
  }

  if (cfg.epochs < 1 || cfg.batch_size < 1 || cfg.lr <= 0.0f) {
    throw std::runtime_error("Invalid numeric hyperparameter.");
  }
  if (cfg.report_dir.empty()) {
    fs::path outp(cfg.output_path);
    cfg.report_dir = outp.has_parent_path() ? outp.parent_path().string() : ".";
  }
  return true;
}

torch::Device selectDevice(const std::string &requested) {
  if (requested == "cuda") {
    if (torch::cuda::is_available()) {
      return torch::Device(torch::kCUDA);
    }
    std::cout << "[WARN] CUDA requested but unavailable; falling back to CPU.\n";
    return torch::Device(torch::kCPU);
  }
  if (requested == "auto" && torch::cuda::is_available()) {
    return torch::Device(torch::kCUDA);
  }
  return torch::Device(torch::kCPU);
}

struct SplitTensors {
  torch::Tensor x;
  torch::Tensor y;
  torch::Tensor w;
};

SplitTensors buildTensors(const std::vector<grader::dataset::PreparedSample> &samples,
                          int64_t in_dim) {
  const int64_t n = static_cast<int64_t>(samples.size());
  torch::Tensor x = torch::empty({n, in_dim}, torch::kFloat32);
  torch::Tensor y = torch::empty({n, 1}, torch::kFloat32);
  torch::Tensor w = torch::ones({n, 1}, torch::kFloat32);

  // Compute smoothed inverse-bin weights to counter severe MohlerASAG high-score skew
  std::array<size_t, 5> bin_counts{};
  for (const auto &s : samples) {
    size_t b = std::min<size_t>(4, static_cast<size_t>(s.target_score * 5.0f));
    ++bin_counts[b];
  }
  double mean_count = static_cast<double>(std::max<int64_t>(1, n)) / 5.0;

  auto x_acc = x.accessor<float, 2>();
  auto y_acc = y.accessor<float, 2>();
  auto w_acc = w.accessor<float, 2>();
  for (int64_t i = 0; i < n; ++i) {
    const auto &s = samples[static_cast<size_t>(i)];
    for (int64_t j = 0; j < in_dim; ++j) {
      x_acc[i][j] = s.features[static_cast<size_t>(j)];
    }
    y_acc[i][0] = s.target_score;
    size_t b = std::min<size_t>(4, static_cast<size_t>(s.target_score * 5.0f));
    double raw_w = std::sqrt(mean_count / static_cast<double>(std::max<size_t>(1, bin_counts[b])));
    w_acc[i][0] = static_cast<float>(std::clamp(raw_w, 0.5, 3.0));
  }
  return {x, y, w};
}

torch::Tensor computeLoss(const std::string &loss_name,
                          const torch::Tensor &pred,
                          const torch::Tensor &target,
                          const torch::Tensor &weights = torch::Tensor()) {
  torch::Tensor per_elem;
  if (loss_name == "mse") {
    per_elem = torch::pow(pred - target, 2);
  } else if (loss_name == "bce") {
    auto clamped = torch::clamp(pred, 1e-6f, 1.0f - 1e-6f);
    per_elem = torch::binary_cross_entropy(clamped, target, {}, torch::Reduction::None);
  } else {
    per_elem = torch::smooth_l1_loss(pred, target, torch::Reduction::None, 0.15);
  }
  if (weights.defined() && weights.numel() == per_elem.numel()) {
    return (per_elem * weights).mean();
  }
  return per_elem.mean();
}

std::pair<double, grader::dataset::EvaluationMetrics>
evaluateSplit(grader::AnswerGraderNet &model,
              const SplitTensors &tensors,
              const std::string &loss_name,
              size_t batch_size,
              torch::Device device) {
  torch::NoGradGuard no_grad;
  model->eval();

  const int64_t n = tensors.x.size(0);
  if (n == 0) {
    return {0.0, {}};
  }

  std::vector<double> preds;
  std::vector<double> targets;
  preds.reserve(static_cast<size_t>(n));
  targets.reserve(static_cast<size_t>(n));

  double loss_sum = 0.0;
  for (int64_t start = 0; start < n; start += static_cast<int64_t>(batch_size)) {
    int64_t len = std::min<int64_t>(static_cast<int64_t>(batch_size), n - start);
    torch::Tensor bx = tensors.x.narrow(0, start, len).to(device);
    torch::Tensor by = tensors.y.narrow(0, start, len).to(device);
    torch::Tensor pred = model->forward(bx);
    torch::Tensor l = computeLoss(loss_name, pred, by);
    loss_sum += l.item<double>() * static_cast<double>(len);

    torch::Tensor pred_cpu = pred.detach().cpu().view({len});
    torch::Tensor target_cpu = by.detach().cpu().view({len});
    auto p_acc = pred_cpu.accessor<float, 1>();
    auto t_acc = target_cpu.accessor<float, 1>();
    for (int64_t i = 0; i < len; ++i) {
      preds.push_back(static_cast<double>(p_acc[i]));
      targets.push_back(static_cast<double>(t_acc[i]));
    }
  }

  double avg_loss = loss_sum / static_cast<double>(n);
  return {avg_loss, grader::dataset::computeMetrics(preds, targets, 0.60)};
}

void writeAtomicText(const fs::path &path, const std::string &content) {
  if (path.has_parent_path() && !path.parent_path().empty()) {
    std::error_code ec;
    fs::create_directories(path.parent_path(), ec);
  }
  fs::path tmp = path;
  tmp += ".tmp";
  {
    std::ofstream f(tmp, std::ios::trunc);
    if (!f.is_open()) {
      throw std::runtime_error("Cannot open file for writing: " + tmp.string());
    }
    f << content;
    f.flush();
  }
  fs::rename(tmp, path);
}

void printDatasetSummary(const grader::dataset::DatasetReport &rep) {
  std::cout << "\n=== DATASET INSPECTION REPORT ===\n";
  std::cout << "Root: " << rep.dataset_root << "\n";
  std::cout << "Files loaded (" << rep.files_loaded.size() << "):\n";
  for (const auto &f : rep.files_loaded) {
    std::cout << "  + " << f << "\n";
  }
  std::cout << "Files skipped (" << rep.files_skipped.size() << "):\n";
  for (const auto &p : rep.files_skipped) {
    std::cout << "  - " << p.first << " (" << p.second << ")\n";
  }
  std::cout << "Rows scanned: " << rep.total_rows_scanned
            << " | valid_raw=" << rep.valid_raw_rows
            << " | missing/empty=" << rep.missing_or_empty_rows
            << " | malformed=" << rep.malformed_rows << "\n";
  std::cout << "Duplicates merged: " << rep.duplicate_pairs_merged
            << " | conflicting label groups: " << rep.conflicting_label_groups << "\n";
  std::cout << "Unique samples: " << rep.unique_samples
            << " across " << rep.unique_question_groups << " question groups\n";
  std::cout << "Question-grouped splits: train=" << rep.train_size << " (" << rep.train_groups << " groups)"
            << ", val=" << rep.val_size << " (" << rep.val_groups << " groups)"
            << ", test=" << rep.test_size << " (" << rep.test_groups << " groups)\n";
  std::cout << "Zero-leakage verification: "
            << (rep.leakage_check_passed ? "PASSED" : "FAILED") << "\n";
  std::cout << std::fixed << std::setprecision(4)
            << "Target [0,1] stats: min=" << rep.target_min
            << ", max=" << rep.target_max
            << ", mean=" << rep.target_mean
            << ", std=" << rep.target_std << "\n";
  std::cout << "Target histogram [0-.2, .2-.4, .4-.6, .6-.8, .8-1.0]: ["
            << rep.score_bins[0] << ", " << rep.score_bins[1] << ", "
            << rep.score_bins[2] << ", " << rep.score_bins[3] << ", "
            << rep.score_bins[4] << "]\n";
  std::cout << "Class balance (>=0.60 vs <0.60): "
            << rep.positive_count_ge_0_6 << " / " << rep.negative_count_lt_0_6 << "\n";
}

void printMetricsSummary(const std::string &label,
                         double loss_val,
                         const grader::dataset::EvaluationMetrics &m) {
  std::cout << std::fixed << std::setprecision(4)
            << "[" << label << "] loss=" << loss_val
            << " | MAE=" << m.mae << " (0-5 scale: " << m.mae * 5.0 << ")"
            << " | RMSE=" << m.rmse << " (0-5 scale: " << m.rmse * 5.0 << ")"
            << " | Pearson_r=" << m.pearson_r
            << " | Spearman_rho=" << m.spearman_rho
            << " | F1@0.6=" << m.f1
            << " | ROC-AUC=" << m.roc_auc
            << " | pred_range=[" << m.pred_min << ", " << m.pred_max << "]"
            << " | non_finite=" << m.non_finite_predictions << "\n";
}

} // namespace

int main(int argc, char *argv[]) {
  std::signal(SIGINT, handleSignal);
  std::signal(SIGTERM, handleSignal);

  TrainConfig cfg;
  try {
    if (!parseArgs(argc, argv, cfg)) {
      return 0;
    }
  } catch (const std::exception &ex) {
    std::cerr << "[ERROR] " << ex.what() << "\n";
    return 1;
  }

  std::cout << "[BOOT] studify-train — LibTorch C++ Answer-Similarity Trainer\n";

  grader::dataset::DatasetSplits splits;
  try {
    splits = grader::dataset::loadAndPrepareDatasets(
        cfg.dataset_path, cfg.feature_version, cfg.seed, cfg.include_quora,
        cfg.quora_cap);
  } catch (const std::exception &ex) {
    std::cerr << "[ERROR] Dataset preparation failed: " << ex.what() << "\n";
    return 1;
  }

  printDatasetSummary(splits.report);
  if (!splits.report.leakage_check_passed) {
    std::cerr << "[ERROR] Data leakage check failed! Aborting.\n";
    return 1;
  }

  if (cfg.inspect_only) {
    writeAtomicText(fs::path(cfg.report_dir) / "dataset_report.json",
                    splits.report.toJson().dump(2));
    std::cout << "[DONE] Dataset inspection report written to "
              << (fs::path(cfg.report_dir) / "dataset_report.json").string() << "\n";
    return 0;
  }

  torch::manual_seed(cfg.seed);
  if (torch::cuda::is_available()) {
    torch::cuda::manual_seed_all(cfg.seed);
  }

  torch::Device device = selectDevice(cfg.device);
  std::cout << "[DEVICE] Using " << (device.is_cuda() ? "CUDA" : "CPU")
            << " | features=" << (cfg.feature_version == 1 ? 8 : 16)
            << " | loss=" << cfg.loss_name << "\n";

  const int64_t in_dim =
      (cfg.feature_version == 1) ? grader::kNumFeaturesV1 : grader::kNumFeatures;

  // Optional k-fold question-grouped cross-validation across all unique samples
  nlohmann::json cv_json = nlohmann::json::object();
  if (cfg.cv_folds >= 2) {
    std::vector<grader::dataset::PreparedSample> all_samples;
    all_samples.reserve(splits.report.unique_samples);
    all_samples.insert(all_samples.end(), splits.train.begin(), splits.train.end());
    all_samples.insert(all_samples.end(), splits.val.begin(), splits.val.end());
    all_samples.insert(all_samples.end(), splits.test.begin(), splits.test.end());

    std::map<std::string, std::vector<grader::dataset::PreparedSample>> gmap;
    for (const auto &s : all_samples) {
      gmap[s.question_group].push_back(s);
    }
    std::vector<std::string> gkeys;
    for (const auto &kv : gmap) {
      gkeys.push_back(kv.first);
    }
    std::mt19937 cv_rng(cfg.seed);
    std::shuffle(gkeys.begin(), gkeys.end(), cv_rng);

    double sum_mae = 0.0, sum_rmse = 0.0, sum_r = 0.0, sum_rho = 0.0, sum_auc = 0.0;
    std::cout << "\n=== " << cfg.cv_folds << "-FOLD QUESTION-GROUPED CROSS-VALIDATION ===\n";
    for (int fold = 0; fold < cfg.cv_folds; ++fold) {
      std::vector<grader::dataset::PreparedSample> f_tr, f_va;
      for (size_t gi = 0; gi < gkeys.size(); ++gi) {
        const auto &vec = gmap[gkeys[gi]];
        if (static_cast<int>(gi % static_cast<size_t>(cfg.cv_folds)) == fold) {
          f_va.insert(f_va.end(), vec.begin(), vec.end());
        } else {
          f_tr.insert(f_tr.end(), vec.begin(), vec.end());
        }
      }
      SplitTensors tr_t = buildTensors(f_tr, in_dim);
      SplitTensors va_t = buildTensors(f_va, in_dim);
      grader::AnswerGraderNet fm(in_dim, 64);
      fm->to(device);
      torch::optim::AdamW fopt(
          fm->parameters(),
          torch::optim::AdamWOptions(cfg.lr).weight_decay(cfg.weight_decay));
      double best_vl = 1e9;
      grader::dataset::EvaluationMetrics best_vm;
      std::vector<int64_t> fperm(static_cast<size_t>(tr_t.x.size(0)));
      std::iota(fperm.begin(), fperm.end(), 0);
      std::mt19937 frng(cfg.seed + static_cast<uint32_t>(fold));
      int stale = 0;
      for (int ep = 1; ep <= cfg.epochs; ++ep) {
        fm->train();
        std::shuffle(fperm.begin(), fperm.end(), frng);
        torch::Tensor pt = torch::from_blob(fperm.data(), {tr_t.x.size(0)}, torch::kInt64).clone();
        torch::Tensor sx = tr_t.x.index_select(0, pt);
        torch::Tensor sy = tr_t.y.index_select(0, pt);
        torch::Tensor sw = tr_t.w.index_select(0, pt);
        for (int64_t st = 0; st < tr_t.x.size(0); st += static_cast<int64_t>(cfg.batch_size)) {
          int64_t ln = std::min<int64_t>(static_cast<int64_t>(cfg.batch_size), tr_t.x.size(0) - st);
          fopt.zero_grad();
          auto pr = fm->forward(sx.narrow(0, st, ln).to(device));
          auto lo = computeLoss(cfg.loss_name, pr, sy.narrow(0, st, ln).to(device),
                                sw.narrow(0, st, ln).to(device));
          lo.backward();
          torch::nn::utils::clip_grad_norm_(fm->parameters(), 1.0);
          fopt.step();
        }
        auto [vl, vm] = evaluateSplit(fm, va_t, cfg.loss_name, cfg.batch_size, device);
        if (vl < best_vl - 1e-5) {
          best_vl = vl;
          best_vm = vm;
          stale = 0;
        } else if (++stale >= cfg.early_stop_patience) {
          break;
        }
      }
      std::cout << std::fixed << std::setprecision(4)
                << "[CV Fold " << (fold + 1) << "/" << cfg.cv_folds << "] n=" << best_vm.count
                << " | MAE=" << best_vm.mae << " | RMSE=" << best_vm.rmse
                << " | r=" << best_vm.pearson_r << " | rho=" << best_vm.spearman_rho
                << " | AUC=" << best_vm.roc_auc << "\n";
      sum_mae += best_vm.mae;
      sum_rmse += best_vm.rmse;
      sum_r += best_vm.pearson_r;
      sum_rho += best_vm.spearman_rho;
      sum_auc += best_vm.roc_auc;
    }
    const double fk = static_cast<double>(cfg.cv_folds);
    std::cout << std::fixed << std::setprecision(4)
              << "[CV MEAN] MAE=" << sum_mae / fk << " | RMSE=" << sum_rmse / fk
              << " | r=" << sum_r / fk << " | rho=" << sum_rho / fk
              << " | AUC=" << sum_auc / fk << "\n\n";
    cv_json = {
        {"folds", cfg.cv_folds},
        {"mean_mae", sum_mae / fk},
        {"mean_rmse", sum_rmse / fk},
        {"mean_pearson_r", sum_r / fk},
        {"mean_spearman_rho", sum_rho / fk},
        {"mean_roc_auc", sum_auc / fk},
    };
  }

  grader::AnswerGraderNet model(in_dim, 64);
  model->to(device);

  SplitTensors train_t = buildTensors(splits.train, in_dim);
  SplitTensors val_t = buildTensors(splits.val, in_dim);
  SplitTensors test_t = buildTensors(splits.test, in_dim);

  const std::string latest_path = cfg.output_path + ".latest.bin";
  const std::string opt_path = cfg.output_path + ".opt.pt";
  const std::string meta_path = cfg.output_path + ".meta.json";

  if (cfg.eval_only) {
    float loaded_lr = cfg.lr;
    grader::CheckpointHeader hdr;
    if (!grader::loadGraderBinary(model, cfg.output_path, loaded_lr, &hdr)) {
      std::cerr << "[ERROR] Failed to load checkpoint: " << cfg.output_path << "\n";
      return 1;
    }
    auto [val_loss, val_m] =
        evaluateSplit(model, val_t, cfg.loss_name, cfg.batch_size, device);
    auto [test_loss, test_m] =
        evaluateSplit(model, test_t, cfg.loss_name, cfg.batch_size, device);
    printMetricsSummary("VAL ", val_loss, val_m);
    printMetricsSummary("TEST", test_loss, test_m);
    return 0;
  }

  float active_lr = cfg.lr;
  int start_epoch = 1;
  float best_val_loss = 1e9f;

  if (cfg.resume && fs::exists(latest_path)) {
    grader::CheckpointHeader hdr;
    if (grader::loadGraderBinary(model, latest_path, active_lr, &hdr)) {
      start_epoch = hdr.epoch + 1;
      std::cout << "[RESUME] Loaded latest checkpoint " << latest_path
                << " (epoch=" << hdr.epoch << ", lr=" << active_lr << ")\n";
    }
    if (fs::exists(cfg.output_path)) {
      float dummy_lr = 0.0f;
      grader::CheckpointHeader best_hdr;
      grader::AnswerGraderNet tmp_best(in_dim, 64);
      if (grader::loadGraderBinary(tmp_best, cfg.output_path, dummy_lr, &best_hdr)) {
        best_val_loss = best_hdr.val_loss;
      }
    }
  }

  torch::optim::AdamW optimizer(
      model->parameters(),
      torch::optim::AdamWOptions(active_lr).weight_decay(cfg.weight_decay));

  if (cfg.resume && fs::exists(opt_path)) {
    try {
      torch::load(optimizer, opt_path);
      std::cout << "[RESUME] Restored optimizer state from " << opt_path << "\n";
    } catch (const std::exception &ex) {
      std::cout << "[WARN] Could not restore optimizer state (" << ex.what()
                << "); continuing with fresh AdamW moments.\n";
    }
  }

  auto train_start = std::chrono::steady_clock::now();
  const int64_t n_train = train_t.x.size(0);
  std::vector<int64_t> perm(static_cast<size_t>(n_train));
  std::iota(perm.begin(), perm.end(), 0);
  std::mt19937 shuffle_rng(cfg.seed);

  int best_epoch = 0;
  int stale_epochs = 0;
  double final_train_loss = 0.0;
  double final_val_loss = 0.0;
  int epochs_completed = 0;
  bool stopped_early = false;

  for (int ep = start_epoch; ep < start_epoch + cfg.epochs; ++ep) {
    if (g_stop_requested.load(std::memory_order_relaxed)) {
      grader::saveGraderBinary(model, latest_path, active_lr, ep - 1,
                               best_val_loss,
                               static_cast<uint32_t>(cfg.feature_version), 2);
      torch::save(optimizer, opt_path);
      break;
    }

    model->train();
    std::shuffle(perm.begin(), perm.end(), shuffle_rng);
    torch::Tensor perm_t =
        torch::from_blob(perm.data(), {n_train}, torch::kInt64).clone();
    torch::Tensor shuf_x = train_t.x.index_select(0, perm_t);
    torch::Tensor shuf_y = train_t.y.index_select(0, perm_t);
    torch::Tensor shuf_w = train_t.w.index_select(0, perm_t);

    double ep_loss_sum = 0.0;
    for (int64_t start = 0; start < n_train;
         start += static_cast<int64_t>(cfg.batch_size)) {
      int64_t len =
          std::min<int64_t>(static_cast<int64_t>(cfg.batch_size), n_train - start);
      torch::Tensor bx = shuf_x.narrow(0, start, len).to(device);
      torch::Tensor by = shuf_y.narrow(0, start, len).to(device);
      torch::Tensor bw = shuf_w.narrow(0, start, len).to(device);

      optimizer.zero_grad();
      torch::Tensor pred = model->forward(bx);
      torch::Tensor loss = computeLoss(cfg.loss_name, pred, by, bw);
      loss.backward();
      torch::nn::utils::clip_grad_norm_(model->parameters(), 1.0);
      optimizer.step();

      ep_loss_sum += loss.item<double>() * static_cast<double>(len);
    }

    final_train_loss = ep_loss_sum / static_cast<double>(n_train);
    auto [val_loss, val_m] =
        evaluateSplit(model, val_t, cfg.loss_name, cfg.batch_size, device);
    final_val_loss = val_loss;
    epochs_completed = ep;

    // Cosine annealing LR
    double progress =
        (cfg.epochs > 1)
            ? static_cast<double>(ep - start_epoch) / static_cast<double>(cfg.epochs - 1)
            : 1.0;
    float min_lr = 1e-5f;
    active_lr =
        min_lr + (cfg.lr - min_lr) *
                     0.5f * (1.0f + static_cast<float>(std::cos(3.14159265358979323846 * progress)));
    for (auto &g : optimizer.param_groups()) {
      static_cast<torch::optim::AdamWOptions &>(g.options()).lr(active_lr);
    }

    bool improved = false;
    if (static_cast<float>(val_loss) < best_val_loss - 1e-5f) {
      best_val_loss = static_cast<float>(val_loss);
      best_epoch = ep;
      stale_epochs = 0;
      improved = true;
      grader::saveGraderBinary(model, cfg.output_path, active_lr, ep,
                               best_val_loss,
                               static_cast<uint32_t>(cfg.feature_version), 2);
    } else {
      ++stale_epochs;
    }

    if (ep == start_epoch || ep % 10 == 0 || improved) {
      std::cout << std::fixed << std::setprecision(5)
                << "[EPOCH " << ep << "] train_loss=" << final_train_loss
                << " | val_loss=" << val_loss
                << " | val_rmse=" << val_m.rmse
                << " | val_r=" << val_m.pearson_r
                << " | lr=" << active_lr
                << (improved ? "  [BEST*]" : "") << "\n";
    }

    if (cfg.checkpoint_every > 0 && ep % cfg.checkpoint_every == 0) {
      grader::saveGraderBinary(model, latest_path, active_lr, ep,
                               static_cast<float>(val_loss),
                               static_cast<uint32_t>(cfg.feature_version), 2);
      torch::save(optimizer, opt_path);
    }

    if (cfg.early_stop_patience > 0 && stale_epochs >= cfg.early_stop_patience) {
      std::cout << "[EARLY-STOP] No validation improvement for "
                << cfg.early_stop_patience << " epochs (best epoch="
                << best_epoch << ").\n";
      stopped_early = true;
      break;
    }
  }

  // Always save final latest checkpoint
  grader::saveGraderBinary(model, latest_path, active_lr, epochs_completed,
                           static_cast<float>(final_val_loss),
                           static_cast<uint32_t>(cfg.feature_version), 2);
  torch::save(optimizer, opt_path);

  auto train_end = std::chrono::steady_clock::now();
  double duration_sec =
      std::chrono::duration<double>(train_end - train_start).count();

  // Reload best checkpoint for final unbiased evaluation on val and test splits
  float loaded_lr = 0.0f;
  grader::CheckpointHeader best_hdr;
  if (!grader::loadGraderBinary(model, cfg.output_path, loaded_lr, &best_hdr)) {
    std::cerr << "[ERROR] Could not reload best model from " << cfg.output_path << "\n";
    return 1;
  }

  auto [best_train_loss, train_m] =
      evaluateSplit(model, train_t, cfg.loss_name, cfg.batch_size, device);
  auto [best_val_eval_loss, val_m] =
      evaluateSplit(model, val_t, cfg.loss_name, cfg.batch_size, device);
  auto [test_loss, test_m] =
      evaluateSplit(model, test_t, cfg.loss_name, cfg.batch_size, device);

  std::cout << "\n=== FINAL EVALUATION (BEST CHECKPOINT epoch=" << best_epoch << ") ===\n";
  printMetricsSummary("TRAIN", best_train_loss, train_m);
  printMetricsSummary("VAL  ", best_val_eval_loss, val_m);
  printMetricsSummary("TEST ", test_loss, test_m);
  std::cout << "Training duration: " << std::fixed << std::setprecision(2)
            << duration_sec << "s\n";

  // Save metadata + training report JSON and Markdown
  nlohmann::json report_json = {
      {"model_version", "studify-asag-ann-v2.0"},
      {"dataset_version", "MohlerASAG-raw-dedup-v1"},
      {"feature_version", cfg.feature_version},
      {"architecture",
       {{"input_dim", in_dim},
        {"layers", nlohmann::json::array({in_dim, 64, 32, 16, 1})},
        {"activations", nlohmann::json::array({"GELU", "SiLU", "SiLU", "Sigmoid"})},
        {"output_range", nlohmann::json::array({0.0, 1.0})}}},
      {"hyperparameters",
       {{"optimizer", "AdamW"},
        {"weight_decay", cfg.weight_decay},
        {"loss_function", cfg.loss_name},
        {"initial_lr", cfg.lr},
        {"lr_schedule", "CosineAnnealing"},
        {"batch_size", cfg.batch_size},
        {"max_epochs", cfg.epochs},
        {"epochs_completed", epochs_completed},
        {"best_epoch", best_epoch},
        {"early_stopped", stopped_early},
        {"early_stop_patience", cfg.early_stop_patience},
        {"seed", cfg.seed},
        {"device", device.is_cuda() ? "cuda" : "cpu"}}},
      {"training_duration_seconds", duration_sec},
      {"dataset", splits.report.toJson()},
      {"metrics",
       {{"train", train_m.toJson()},
        {"validation", val_m.toJson()},
        {"test", test_m.toJson()},
        {"cross_validation", cv_json}}},
      {"checkpoint",
       {{"best_path", cfg.output_path},
        {"latest_path", latest_path},
        {"optimizer_path", opt_path},
        {"best_val_loss", best_val_loss}}},
      {"known_limitations",
       nlohmann::json::array({
           "MohlerASAG has 2,442 raw student responses across 87 computer science data-structures questions; generalization outside short technical answers is limited.",
           "Score distribution is skewed toward high grades (mean ~0.838 on [0,1]); high similarity score measures lexical/structural alignment and does not guarantee factual correctness.",
           "Engineered pair features do not use contextual word embeddings or neural transformers, keeping inference lightweight and deterministic in C++."})},
  };

  writeAtomicText(meta_path, report_json.dump(2));
  writeAtomicText(fs::path(cfg.report_dir) / "training_report.json",
                  report_json.dump(2));

  std::ostringstream md;
  md << "# Project Studify — ANN Training & Evaluation Report\n\n"
     << "- **Model Version:** `studify-asag-ann-v2.0` (`" << in_dim << " -> 64 -> 32 -> 16 -> 1`, GELU/SiLU/Sigmoid)\n"
     << "- **Dataset:** `" << cfg.dataset_path.string() << "` (`" << splits.report.unique_samples
     << "` unique deduplicated pairs across `" << splits.report.unique_question_groups << "` question groups)\n"
     << "- **Splits (Question-Grouped, Zero Leakage):** Train=" << splits.report.train_size
     << " (" << splits.report.train_groups << " groups), Val=" << splits.report.val_size
     << " (" << splits.report.val_groups << " groups), Test=" << splits.report.test_size
     << " (" << splits.report.test_groups << " groups)\n"
     << "- **Loss & Optimizer:** `" << cfg.loss_name << "` + `AdamW` (lr=" << cfg.lr
     << ", batch=" << cfg.batch_size << ", seed=" << cfg.seed << ")\n"
     << "- **Best Epoch:** " << best_epoch << " / " << epochs_completed
     << " (duration: " << std::fixed << std::setprecision(2) << duration_sec << "s)\n\n"
     << "## Held-Out Evaluation Metrics\n\n"
     << "| Split | N | MAE [0,1] | RMSE [0,1] | MAE [0,5] | Pearson r | Spearman rho | F1 (@0.60) | ROC-AUC |\n"
     << "|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
     << std::setprecision(4)
     << "| Train | " << train_m.count << " | " << train_m.mae << " | " << train_m.rmse
     << " | " << train_m.mae * 5.0 << " | " << train_m.pearson_r << " | " << train_m.spearman_rho
     << " | " << train_m.f1 << " | " << train_m.roc_auc << " |\n"
     << "| Validation | " << val_m.count << " | " << val_m.mae << " | " << val_m.rmse
     << " | " << val_m.mae * 5.0 << " | " << val_m.pearson_r << " | " << val_m.spearman_rho
     << " | " << val_m.f1 << " | " << val_m.roc_auc << " |\n"
     << "| **Test (Held-Out)** | **" << test_m.count << "** | **" << test_m.mae << "** | **" << test_m.rmse
     << "** | **" << test_m.mae * 5.0 << "** | **" << test_m.pearson_r << "** | **" << test_m.spearman_rho
     << "** | **" << test_m.f1 << "** | **" << test_m.roc_auc << "** |\n\n"
     << "### Test Confusion Matrix (Threshold >= 0.60)\n"
     << "- TP=" << test_m.tp << ", FP=" << test_m.fp << ", TN=" << test_m.tn << ", FN=" << test_m.fn << "\n"
     << "- Prediction range: [" << test_m.pred_min << ", " << test_m.pred_max << "], mean=" << test_m.pred_mean
     << " (target mean=" << test_m.target_mean << "), non-finite=" << test_m.non_finite_predictions << "\n\n"
     << "## Known Limitations\n"
     << "- MohlerASAG contains 2,442 short CS answers across 87 questions and is skewed toward high scores (mean 4.19/5.0).\n"
     << "- Predicted similarity reflects surface/lexical/structural overlap against the reference answer and does **not** prove factual correctness.\n";

  writeAtomicText(fs::path(cfg.report_dir) / "training_report.md", md.str());
  std::cout << "[SAVED] Report written to "
            << (fs::path(cfg.report_dir) / "training_report.md").string() << "\n";
  return 0;
}
