#include "ann/NeuralNetwork.hpp"
#include "ann/Evaluator.hpp"
#include <iostream>
#include <iomanip>

int main() {
    std::cout << "========================================================\n";
    std::cout << " Project Studify: C++ Neural Network Core (RSBVP 2026)\n";
    std::cout << " Lightweight On-Device ANN for Student Answer Grading\n";
    std::cout << "========================================================\n\n";

    // 1. Classic Non-linear Benchmark: XOR Problem (Verifies Backpropagation)
    std::cout << "[1] Training 2-4-1 Multi-Layer Perceptron on XOR Problem...\n";
    ann::NeuralNetwork xorNet;
    xorNet.addLayer(ann::Layer(2, 4, ann::ActivationType::LeakyReLU, ann::InitMethod::He));
    xorNet.addLayer(ann::Layer(4, 1, ann::ActivationType::Sigmoid, ann::InitMethod::Xavier));

    std::vector<ann::vctr> xorInputs = {
        {0.0F, 0.0F},
        {0.0F, 1.0F},
        {1.0F, 0.0F},
        {1.0F, 1.0F}
    };
    std::vector<ann::vctr> xorTargets = {
        {0.0F},
        {1.0F},
        {1.0F},
        {0.0F}
    };

    xorNet.train(xorInputs, xorTargets, 300, 0.15F, ann::LossType::MSE, true);

    std::cout << "\n--- XOR Inference Results ---\n";
    for (size_t i = 0; i < xorInputs.size(); ++i) {
        ann::vctr pred = xorNet.forward(xorInputs[i]);
        std::cout << "Input: (" << xorInputs[i][0] << ", " << xorInputs[i][1] << ")"
                  << " -> Target: " << xorTargets[i][0]
                  << " | Prediction: " << std::fixed << std::setprecision(4) << pred[0]
                  << " (" << (pred[0] >= 0.5F ? 1 : 0) << ")\n";
    }

    // 2. Binary Model Persistence Check
    std::cout << "\n[2] Testing Model Serialization & Deserialization...\n";
    std::string modelPath = "xor_model.bin";
    if (xorNet.saveModel(modelPath)) {
        std::cout << " Successfully serialized trained weights to: " << modelPath << "\n";
    }

    ann::NeuralNetwork loadedNet;
    if (loadedNet.loadModel(modelPath)) {
        std::cout << " Successfully restored model from: " << modelPath << "\n";
        ann::vctr testPred = loadedNet.forward({1.0F, 0.0F});
        std::cout << " Verified loaded model output for (1, 0): " << testPred[0] << "\n";
    }

    // 3. Project Studify Answer Evaluator Demo
    std::cout << "\n[3] Project Studify Student Answer Diagnostic Evaluator\n";
    ann::studify::AnswerEvaluator evaluator;

    struct TestCase {
        std::string question;
        std::string reference;
        std::string student;
        std::string unit;
    };

    std::vector<TestCase> testCases = {
        {
            "What is the horizontal range of a projectile projected at 40 m/s at 30 degrees? (g = 10 m/s^2)",
            "80 m, calculated as u^2 * sin(2*theta) / g",
            "The horizontal range is 80 m using range formula",
            "m"
        },
        {
            "What is the horizontal range of a projectile projected at 40 m/s at 30 degrees? (g = 10 m/s^2)",
            "80 m, calculated as u^2 * sin(2*theta) / g",
            "around 79.5 meters with small air resistance",
            "m"
        },
        {
            "What is the horizontal range of a projectile projected at 40 m/s at 30 degrees? (g = 10 m/s^2)",
            "80 m, calculated as u^2 * sin(2*theta) / g",
            "Speed is 400 m/s because energy is conserved",
            "m"
        }
    };

    for (size_t i = 0; i < testCases.size(); ++i) {
        const auto& tc = testCases[i];
        auto res = evaluator.evaluate(tc.student, tc.reference, tc.unit);

        std::cout << "\n--- Evaluation Case #" << (i + 1) << " ---\n";
        std::cout << "Student Answer  : \"" << tc.student << "\"\n";
        std::cout << "Reference Key   : \"" << tc.reference << "\"\n";
        std::cout << "Predicted Score : " << std::fixed << std::setprecision(2) << (res.score * 100.0F) << "%\n";
        std::cout << "Correctness     : " << (res.isCorrect ? "[PASS]" : "[FAIL]") << "\n";
        std::cout << "Diagnostic Class: " << res.errorCategory << "\n";
        std::cout << "BKT Mastery Shift: " << (res.bktMasteryDelta > 0 ? "+" : "") << res.bktMasteryDelta << "\n";
    }

    std::cout << "\n[SUCCESS] C++ ANN Engine successfully compiled and executed!\n";
    return 0;
}
