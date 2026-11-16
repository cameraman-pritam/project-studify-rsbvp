#include "ann/Activations.hpp"
#include <cmath>
#include <algorithm>
#include <numeric>

namespace ann {
namespace act {

float activate(float x, ActivationType type) {
    switch (type) {
        case ActivationType::ReLU:
            return x > zero ? x : zero;
        case ActivationType::LeakyReLU:
            return x > zero ? x : 0.01F * x;
        case ActivationType::Sigmoid: {
            float clamped = std::clamp(x, -60.0F, 60.0F);
            return one / (one + std::exp(-clamped));
        }
        case ActivationType::Linear:
        default:
            return x;
    }
}

float derivative(float x, ActivationType type) {
    switch (type) {
        case ActivationType::ReLU:
            return x > zero ? one : zero;
        case ActivationType::LeakyReLU:
            return x > zero ? one : 0.01F;
        case ActivationType::Sigmoid: {
            float s = activate(x, ActivationType::Sigmoid);
            return s * (one - s);
        }
        case ActivationType::Linear:
        default:
            return one;
    }
}

vctr activate(const vctr& z, ActivationType type) {
    if (type == ActivationType::Softmax) {
        if (z.empty()) return {};
        float maxZ = *std::max_element(z.begin(), z.end());
        vctr expZ(z.size());
        float sumExp = zero;
        for (size_t i = 0; i < z.size(); ++i) {
            expZ[i] = std::exp(z[i] - maxZ);
            sumExp += expZ[i];
        }
        if (sumExp > zero) {
            for (size_t i = 0; i < z.size(); ++i) {
                expZ[i] /= sumExp;
            }
        }
        return expZ;
    }

    vctr out(z.size());
    for (size_t i = 0; i < z.size(); ++i) {
        out[i] = activate(z[i], type);
    }
    return out;
}

vctr derivative(const vctr& z, ActivationType type) {
    vctr d(z.size());
    for (size_t i = 0; i < z.size(); ++i) {
        d[i] = derivative(z[i], type);
    }
    return d;
}

} // namespace act
} // namespace ann
