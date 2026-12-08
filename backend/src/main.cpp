#include "api_server.hpp"
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <memory>
#include <string>

namespace fs = std::filesystem;

namespace {

std::string resolveModelPath() {
  if (const char *env_p = std::getenv("STUDIFY_MODEL_PATH")) {
    if (std::string(env_p).size() > 0) {
      return std::string(env_p);
    }
  }
  const std::vector<std::string> candidates = {
      "/app/models/grader_model.bin",
      "models/grader_model.bin",
      "backend/models/grader_model.bin",
      "../models/grader_model.bin",
  };
  for (const auto &c : candidates) {
    if (fs::exists(c)) {
      return fs::weakly_canonical(c).string();
    }
  }
  return "models/grader_model.bin";
}

std::string resolveDbPath() {
  if (const char *env_p = std::getenv("STUDIFY_DB_PATH")) {
    if (std::string(env_p).size() > 0) {
      return std::string(env_p);
    }
  }
  if (fs::exists("/app/data") || fs::exists("/app")) {
    if (fs::exists("/app/syllabus")) {
      return "/app/data/studify.db";
    }
  }
  if (fs::exists("backend")) {
    return "backend/data/studify.db";
  }
  return "data/studify.db";
}

} // namespace

int main() {
  const std::string bind_addr =
      std::getenv("STUDIFY_BIND_ADDR") ? std::getenv("STUDIFY_BIND_ADDR") : "0.0.0.0";
  const uint16_t port =
      std::getenv("STUDIFY_PORT")
          ? static_cast<uint16_t>(std::stoi(std::getenv("STUDIFY_PORT")))
          : 8080;

  const std::string db_path = resolveDbPath();
  const std::string model_path = resolveModelPath();
  const fs::path syllabus_root = studify::resolveSyllabusRoot();

  std::cout << "[BOOT] Project Studify C++ Backend\n";
  std::cout << "[INIT] SQLite DB: " << db_path << "\n";
  auto store = std::make_shared<studify::persistence::SqlitePersistenceStore>(db_path);

  auto syllabi = std::make_shared<studify::SyllabusRegistry>();
  syllabi->loadFromDirectory(syllabus_root);
  std::cout << "[INIT] Syllabi loaded: " << syllabi->listSummaries().size()
            << " (root=" << (syllabus_root.empty() ? "built-in fallback" : syllabus_root.string())
            << ")\n";

  auto engine = std::make_shared<studify::SchedulingEngine>();

  auto ann = std::make_shared<studify::api::AnnServiceState>();
  if (torch::cuda::is_available()) {
    ann->device = torch::Device(torch::kCUDA);
  }
  if (studify::api::StudifyApiController::loadAnnCheckpoint(*ann, model_path, store.get())) {
    std::cout << "[INIT] Loaded trained ANN checkpoint: " << model_path
              << " (version=" << ann->model_version
              << ", in_dim=" << ann->input_dim << ")\n";
  } else {
    std::cout << "[WARN] Trained ANN checkpoint not found or invalid at '" << model_path
              << "'. /api/v1/answers/compare will report MODEL_NOT_READY (503) until trained.\n";
  }

  studify::api::StudifyApp app;
  studify::api::StudifyApiController controller(syllabi, engine, store, ann);
  controller.registerRoutes(app);

  std::cout << "[LISTEN] Crow C++ HTTP server binding to " << bind_addr << ":"
            << port << "\n";
  app.bindaddr(bind_addr).port(port).multithreaded().run();
  return 0;
}
