#pragma once

#include "Types.hpp"

namespace ann {
namespace act {

float activate(float x, ActivationType type);
float derivative(float x, ActivationType type);

vctr activate(const vctr& z, ActivationType type);
vctr derivative(const vctr& z, ActivationType type);

} // namespace act
} // namespace ann
