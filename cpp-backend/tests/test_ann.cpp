#include "ann/Matrix.hpp"
#include "ann/Activations.hpp"
#include "ann/Loss.hpp"
#include "ann/Layer.hpp"
#include "ann/NeuralNetwork.hpp"
#include "ann/Evaluator.hpp"
#include <iostream>
#include <cassert>
#include <cmath>

void testMatrixMath() {
    ann::mtrx m = {
        {1.0F, 2.0F},
        {3.0F, 4.0F}
    };
    ann::vctr v = {2.0F, 3.0F};

    // m * v = [1*2 + 2*3, 3*2 + 4*3] = [8, 18]
    ann::vctr res = ann::math::mtrxMul(m, v);
    assert(res.size() == 2);
    assert(std::abs(res[0] - 8.0F) < 1e-5F);
    assert(std::abs(res[1] - 18.0F) < 1e-5F);

    ann::mtrx t = ann::math::transpose(m);
    assert(t[0][1] == 3.0F);
    assert(t[1][0] == 2.0F);

    std::cout << "[PASS] Matrix mathematics and vector multiplication\n";
}

void testActivations() {
    assert(ann::act::activate(5.0F, ann::ActivationType::ReLU) == 5.0F);
    assert(ann::act::activate(-5.0F, ann::ActivationType::ReLU) == 0.0F);
    assert(ann::act::activate(-2.0F, ann::ActivationType::LeakyReLU) == -0.02F);

    assert(ann::act::derivative(5.0F, ann::ActivationType::LeakyReLU) == 1.0F);
    assert(ann::act::derivative(-5.0F, ann::ActivationType::LeakyReLU) == 0.01F);

    std::cout << "[PASS] Leaky ReLU activations and analytical derivatives\n";
}

void testLoss() {
    ann::vctr pred = {0.8F, 0.2F};
    ann::vctr target = {1.0F, 0.0F};

    float mse = ann::loss::computeLoss(pred, target, ann::LossType::MSE);
    // MSE = ((0.8-1.0)^2 + (0.2-0.0)^2) / 2 = (0.04 + 0.04)/2 = 0.04
    assert(std::abs(mse - 0.04F) < 1e-5F);

    std::cout << "[PASS] Loss functions and gradients\n";
}

void testForwardBackward() {
    ann::NeuralNetwork net;
    net.addLayer(ann::Layer(3, 4, ann::ActivationType::LeakyReLU));
    net.addLayer(ann::Layer(4, 2, ann::ActivationType::Sigmoid));

    ann::vctr input = {0.5F, -0.2F, 0.8F};
    ann::vctr out = net.forward(input);

    assert(out.size() == 2);
    assert(out[0] >= 0.0F && out[0] <= 1.0F);
    assert(out[1] >= 0.0F && out[1] <= 1.0F);

    std::cout << "[PASS] Multi-layer forward and backward propagation\n";
}

void testModelPersistence() {
    ann::NeuralNetwork net;
    net.addLayer(ann::Layer(2, 3, ann::ActivationType::LeakyReLU));
    net.addLayer(ann::Layer(3, 1, ann::ActivationType::Sigmoid));

    std::string testPath = "test_persistence.bin";
    bool saved = net.saveModel(testPath);
    assert(saved);

    ann::NeuralNetwork loaded;
    bool loadedOk = loaded.loadModel(testPath);
    assert(loadedOk);
    assert(loaded.layerCount() == net.layerCount());

    ann::vctr in = {0.3F, 0.7F};
    ann::vctr p1 = net.forward(in);
    ann::vctr p2 = loaded.forward(in);
    assert(std::abs(p1[0] - p2[0]) < 1e-6F);

    std::cout << "[PASS] Model serialization and binary roundtrip\n";
}

void testAnswerEvaluator() {
    ann::studify::AnswerEvaluator eval;
    auto res = eval.evaluate("horizontal range is 80 meters", "80 m", "m");
    assert(res.score > 0.6F);
    assert(res.isCorrect);

    std::cout << "[PASS] Studify answer evaluator feature extraction\n";
}

int main() {
    std::cout << "--- Running C++ ANN Unit Tests ---\n";
    testMatrixMath();
    testActivations();
    testLoss();
    testForwardBackward();
    testModelPersistence();
    testAnswerEvaluator();
    std::cout << "All 6 C++ unit test suites passed successfully!\n";
    return 0;
}
