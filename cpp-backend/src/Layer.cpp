#include "ann/Layer.hpp"
#include "ann/Matrix.hpp"
#include "ann/Activations.hpp"
#include "ann/Initializer.hpp"
#include <stdexcept>

namespace ann {

Layer::Layer(size_t inDim, size_t outDim, ActivationType actType, InitMethod initMethod)
    : inDim_(inDim), outDim_(outDim), actType_(actType) {
    weights_ = init::initMatrix(outDim, inDim, initMethod);
    biases_ = init::initVector(outDim, zero);
}

vctr Layer::forward(const vctr& input) {
    if (input.size() != inDim_) {
        throw std::invalid_argument("Input dimension does not match layer input size");
    }
    lastInput_ = input;

    // Linear shift: Z = (W * X) + b
    vctr z = math::mtrxMul(weights_, input);
    lastZ_ = math::vctrAdd(z, biases_);

    // Non-linear activation: A = f(Z)
    lastA_ = act::activate(lastZ_, actType_);
    return lastA_;
}

vctr Layer::backward(const vctr& outputGrad, float learningRate) {
    // 1. Activation derivative: delta = outputGrad * f'(Z)
    vctr delta(outDim_, zero);
    if (actType_ == ActivationType::Softmax) {
        delta = outputGrad;
    } else {
        vctr dZ = act::derivative(lastZ_, actType_);
        delta = math::elementWiseMul(outputGrad, dZ);
    }

    // 2. Compute input gradient for backpropagation: dX = W^T * delta
    mtrx wT = math::transpose(weights_);
    vctr inputGrad = math::mtrxMul(wT, delta);

    // 3. Weight and Bias updates:
    // dW = delta (outer) lastInput^T
    for (size_t i = 0; i < outDim_; ++i) {
        float d = delta[i];
        for (size_t j = 0; j < inDim_; ++j) {
            weights_[i][j] -= learningRate * d * lastInput_[j];
        }
        biases_[i] -= learningRate * d;
    }

    return inputGrad;
}

void Layer::serialize(std::ostream& os) const {
    os.write(reinterpret_cast<const char*>(&inDim_), sizeof(inDim_));
    os.write(reinterpret_cast<const char*>(&outDim_), sizeof(outDim_));
    int actInt = static_cast<int>(actType_);
    os.write(reinterpret_cast<const char*>(&actInt), sizeof(actInt));

    for (size_t i = 0; i < outDim_; ++i) {
        os.write(reinterpret_cast<const char*>(weights_[i].data()), inDim_ * sizeof(float));
    }
    os.write(reinterpret_cast<const char*>(biases_.data()), outDim_ * sizeof(float));
}

void Layer::deserialize(std::istream& is) {
    is.read(reinterpret_cast<char*>(&inDim_), sizeof(inDim_));
    is.read(reinterpret_cast<char*>(&outDim_), sizeof(outDim_));
    int actInt = 0;
    is.read(reinterpret_cast<char*>(&actInt), sizeof(actInt));
    actType_ = static_cast<ActivationType>(actInt);

    weights_ = mtrx(outDim_, vctr(inDim_, zero));
    biases_ = vctr(outDim_, zero);

    for (size_t i = 0; i < outDim_; ++i) {
        is.read(reinterpret_cast<char*>(weights_[i].data()), inDim_ * sizeof(float));
    }
    is.read(reinterpret_cast<char*>(biases_.data()), outDim_ * sizeof(float));
}

} // namespace ann
