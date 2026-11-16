#pragma once

#include "Types.hpp"
#include <iostream>

namespace ann {

class Layer {
public:
    Layer(size_t inDim, size_t outDim, ActivationType actType = ActivationType::LeakyReLU, InitMethod initMethod = InitMethod::He);

    vctr forward(const vctr& input);
    vctr backward(const vctr& outputGrad, float learningRate);

    // Getters
    size_t inDim() const { return inDim_; }
    size_t outDim() const { return outDim_; }
    ActivationType activation() const { return actType_; }
    const mtrx& weights() const { return weights_; }
    const vctr& biases() const { return biases_; }

    void setWeights(const mtrx& w) { weights_ = w; }
    void setBiases(const vctr& b) { biases_ = b; }

    void serialize(std::ostream& os) const;
    void deserialize(std::istream& is);

private:
    size_t inDim_;
    size_t outDim_;
    ActivationType actType_;

    mtrx weights_;
    vctr biases_;

    vctr lastInput_;
    vctr lastZ_;
    vctr lastA_;
};

} // namespace ann
