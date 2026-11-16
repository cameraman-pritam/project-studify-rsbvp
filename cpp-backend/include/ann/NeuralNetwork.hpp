#pragma once

#include "Layer.hpp"
#include "Loss.hpp"
#include <vector>
#include <string>

namespace ann {

class NeuralNetwork {
public:
    NeuralNetwork() = default;

    void addLayer(Layer layer);

    vctr forward(const vctr& input);
    float backward(const vctr& target, float learningRate, LossType lossType = LossType::MSE);

    void train(const std::vector<vctr>& inputs,
               const std::vector<vctr>& targets,
               int epochs,
               float learningRate,
               LossType lossType = LossType::MSE,
               bool verbose = true);

    float evaluate(const std::vector<vctr>& inputs,
                   const std::vector<vctr>& targets,
                   float& accuracyOut,
                   LossType lossType = LossType::MSE);

    bool saveModel(const std::string& filepath) const;
    bool loadModel(const std::string& filepath);

    size_t layerCount() const { return layers_.size(); }
    const std::vector<Layer>& layers() const { return layers_; }

private:
    std::vector<Layer> layers_;
};

} // namespace ann
