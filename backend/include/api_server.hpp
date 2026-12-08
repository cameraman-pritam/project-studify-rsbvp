#ifndef STUDIFY_API_SERVER_HPP
#define STUDIFY_API_SERVER_HPP

#include "answer_grader_ann.hpp"
#include "persistence.hpp"
#include "scheduling_engine.hpp"
#include "syllabus_loader.hpp"
#include <crow.h>
#include <memory>
#include <mutex>
#include <nlohmann/json.hpp>
#include <string>

namespace studify::api {

struct AnnServiceState {
  bool ready = false;
  std::string checkpoint_path;
  std::string model_version = "unloaded";
  int64_t input_dim = grader::kNumFeatures;
  int64_t feature_version = 2;
  float last_lr = 0.0f;
  float val_loss = 0.0f;
  nlohmann::json training_report = nlohmann::json::object();
  grader::AnswerGraderNet model{grader::kNumFeatures, 64};
  torch::Device device{torch::kCPU};
  std::mutex infer_mutex;
};

struct CorsMiddleware {
  struct context {};
  void before_handle(crow::request & /*req*/, crow::response & /*res*/,
                     context & /*ctx*/) {}
  void after_handle(crow::request &req, crow::response &res,
                    context & /*ctx*/) {
    res.set_header("Access-Control-Allow-Origin", "*");
    res.set_header("Access-Control-Allow-Methods",
                   "GET, POST, PUT, PATCH, DELETE, OPTIONS");
    res.set_header("Access-Control-Allow-Headers",
                   "Content-Type, X-Request-Id, Authorization");
    if (res.get_header_value("Content-Type").empty() && res.code != 204) {
      res.set_header("Content-Type", "application/json");
    }
    (void)req;
  }
};

using StudifyApp = crow::App<CorsMiddleware>;

class StudifyApiController {
public:
  StudifyApiController(std::shared_ptr<SyllabusRegistry> syllabi,
                       std::shared_ptr<SchedulingEngine> engine,
                       std::shared_ptr<persistence::SqlitePersistenceStore> store,
                       std::shared_ptr<AnnServiceState> ann);

  void registerRoutes(StudifyApp &app);

  static bool loadAnnCheckpoint(AnnServiceState &ann,
                                const std::string &checkpoint_path,
                                persistence::ModelMetadataRepository *meta_repo = nullptr);

private:
  std::shared_ptr<SyllabusRegistry> syllabi_;
  std::shared_ptr<SchedulingEngine> engine_;
  std::shared_ptr<persistence::SqlitePersistenceStore> store_;
  std::shared_ptr<AnnServiceState> ann_;

  StudentProfile getOrCreateStudent(const std::string &student_id);
  nlohmann::json buildOpenApiSpec() const;
};

} // namespace studify::api

#endif // STUDIFY_API_SERVER_HPP
