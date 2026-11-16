#include "ann/NeuralNetwork.hpp"
#include "ann/Matrix.hpp"
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <iomanip>

namespace ann {

void NeuralNetwork::addLayer(Layer layer) {
    if (!layers_.empty()) {
        if (layers_.back().outDim() != layer.inDim()) {
            throw std::invalid_argument("Layer input dimension must match previous layer output dimension");
        }
    }
    layers_.push_back(std::move(layer));
}

vctr NeuralNetwork::forward(const vctr& input) {
    if (layers_.empty()) return input;

    vctr current = input;
    for (auto& layer : layers_) {
        current = layer.forward(current);
    }
    return current;
}

float NeuralNetwork::backward(const vctr& target, float learningRate, LossType lossType) {
    if (layers_.empty()) return zero;

    const vctr& pred = layers_.back().forward(layers_.back().inDim() > 0 ? vctr{} : vctr{}); 
    // Calculate final layer loss gradient
    vctr grad = loss::lossGradient(pred, target, lossType);
    float lossVal = loss::computeLoss(pred, target, lossType);

    // Propagate backward through layers in reverse order
    for (auto it = layers_.rbegin(); it != layers_.rend(); ++it) {
        grad = it->backward(grad, learningRate);
    }

    return lossVal;
}

void NeuralNetwork::train(const std::vector<vctr>& inputs,
                          const std::vector<vctr>& targets,
                          int epochs,
                          float learningRate,
                          LossType lossType,
                          bool verbose) {
    if (inputs.empty() || inputs.size() != targets.size()) {
        throw std::invalid_argument("Inputs and targets must be non-empty and matching size");
    }

    size_t n = inputs.size();
    for (int epoch = 1; epoch <= epochs; ++epoch) {
        float epochLoss = zero;
        size_t correct = 0;

        for (size_t i = 0; i < n; ++i) {
            vctr pred = forward(inputs[i]);
            float l = loss::computeLoss(pred, targets[i], lossType);
            epochLoss += l;

            if (targets[i].size() > 1) {
                if (math::argmax(pred) == math::argmax(targets[i])) {
                    correct++;
                }
            } else {
                if ((pred[0] >= 0.5F && targets[i][0] >= 0.5F) || (pred[0] < 0.5F && targets[i][0] < 0.5F)) {
                    correct++;
                }
            }

            vctr grad = loss::lossGradient(pred, targets[i], lossType);
            for (auto it = layers_.rbegin(); it != layers_.rend(); ++it) {
                grad = it->backward(grad, learningRate);
            }
        }

        if (verbose && (epoch % 10 == 0 || epoch == 1 || epoch == epochs)) {
            float avgLoss = epochLoss / static_cast<float>(n);
            float acc = (static_cast<float>(correct) / static_cast<float>(n)) * 100.0F;
            std::cout << "[Epoch " << std::setw(3) << epoch << "/" << epochs << "] "
                      << "Loss: " << std::fixed << std::setprecision(5) << avgLoss
                      << " | Acc: " << std::fixed << std::setprecision(2) << acc << "%\n";
        }
    }
}

float NeuralNetwork::evaluate(const std::vector<vctr>& inputs,
                              const std::vector<vctr>& targets,
                              float& accuracyOut,
                              LossType lossType) {
    if (inputs.empty() || inputs.size() != targets.size()) return zero;

    size_t n = inputs.size();
    float totalLoss = zero;
    size_t correct = 0;

    for (size_t i = 0; i < n; ++i) {
        vctr pred = forward(inputs[i]);
        totalLoss += loss::computeLoss(pred, targets[i], lossType);

        if (targets[i].size() > 1) {
            if (math::argmax(pred) == math::argmax(targets[i])) {
                correct++;
            }
        } else {
            if ((pred[0] >= 0.5F && targets[i][0] >= 0.5F) || (pred[0] < 0.5F && targets[i][0] < 0.5F)) {
                correct++;
            }
        }
    }

    accuracyOut = (static_cast<float>(correct) / static_cast<float>(n)) * 100.0F;
    return totalLoss / static_cast<float>(n);
}

bool NeuralNetwork::saveModel(const std::string& filepath) const {
    std::ofstream ofs(filepath, std::ios::binary);
    if (!ofs.is_open()) return false;

    size_t count = layers_.size();
    ofs.write(reinterpret_cast<const char*>(&count), sizeof(count));

    for (const auto& layer : layers_) {
        layer.serialize(ofs);
    }
    return true;
}

bool NeuralNetwork::loadModel(const std::string& filepath) {
    std::ifstream ifs(filepath, std::ios::binary);
    if (!ifs.is_open()) return false;

    size_t count = 0;
    ifs.read(reinterpret_cast<char*>(&count), sizeof(count));
    layers_.clear();

    for (size_t i = 0; i < count; ++i) {
        Layer dummy(1, 1);
        dummy.deserialize(ifs);
        layers_.push_back(std::move(dummy));
    }
    return true;
}

} // namespace ann
