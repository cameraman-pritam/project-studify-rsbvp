#include "answer_grader_ann.hpp"
#include <crow.h>
#include <mutex>
#include <string>

int main() {
  crow::SimpleApp app;

  grader::AnswerGraderNet model(grader::kNumFeatures, 64);
  float lr = 0.002f;
  const std::string model_file = "grader_model.bin";

  if (!grader::loadGraderBinary(model, model_file, lr)) {
    std::cerr << "[WARN] No " << model_file
              << " found yet; running with untrained weights.\n";
  }
  model->eval();

  std::mutex infer_mutex;

  CROW_ROUTE(app, "/grade")
      .methods(crow::HTTPMethod::POST,
               crow::HTTPMethod::OPTIONS)([&](const crow::request &req) {
        crow::response res;
        res.add_header("Access-Control-Allow-Origin", "*");
        res.add_header("Access-Control-Allow-Methods", "POST, OPTIONS");
        res.add_header("Access-Control-Allow-Headers", "Content-Type");

        if (req.method == crow::HTTPMethod::OPTIONS) {
          res.code = 204;
          return res;
        }

        auto body = crow::json::load(req.body);
        if (!body || !body.has("reference_answer") ||
            !body.has("student_answer")) {
          res.code = 400;
          res.write(
              R"({"error":"Expected JSON with reference_answer and student_answer"})");
          return res;
        }

        std::string ref_ans = body["reference_answer"].s();
        std::string stu_ans = body["student_answer"].s();

        auto feats = grader::extractPairFeatures(ref_ans, stu_ans);
        float score_0_1 = 0.0f;

        {
          std::lock_guard<std::mutex> lock(infer_mutex);
          torch::NoGradGuard no_grad;
          torch::Tensor x =
              torch::from_blob(feats.data(), {1, grader::kNumFeatures},
                               torch::kFloat32)
                  .clone();
          score_0_1 = model->forward(x).item<float>();
        }

        crow::json::wvalue out;
        out["similarity"] = score_0_1;
        out["score_100"] = score_0_1 * 100.0f;

        res.code = 200;
        res.add_header("Content-Type", "application/json");
        res.write(out.dump());
        return res;
      });

  app.port(8080).multithreaded().run();
  return 0;
}