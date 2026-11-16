# Project Studify: C++ Neural Network Core (ANN)
**RSBVP 2026–27 (State-Level Children's Science Exhibition)**  
**Theme:** AI for Better Life / Smart Education  
**Module:** Module C (On-Device Artificial Neural Network for Semi-Structured Answer Scoring & Error Diagnostics)

---

## 1. Overview
This is a pure C++20 Artificial Neural Network (ANN) implementation built from scratch without external deep learning library bloat (zero PyTorch/TensorFlow dependencies). Designed for local-first, low-latency execution on student hardware, it implements forward and backward propagation, Leaky ReLU activations, He/Kaiming and Xavier initialization, loss functions, binary model persistence, and a specialized feature extractor for grading student responses against reference keys.

---

## 2. Directory Structure
```
cpp-backend/
├── CMakeLists.txt           # Modern CMake 3.20+ build script (C++20, -O3 optimizations)
├── include/
│   └── ann/
│       ├── Types.hpp        # Type aliases (vctr, mtrx), activation/loss enums
│       ├── Matrix.hpp       # Vector and matrix operations (dot, multiply, transpose, outer product)
│       ├── Activations.hpp  # Leaky ReLU, ReLU, Sigmoid, Softmax & analytical derivatives
│       ├── Initializer.hpp  # He (Kaiming), Xavier (Glorot), Uniform via std::mt19937
│       ├── Loss.hpp         # Mean Squared Error (MSE), Cross-Entropy & gradients
│       ├── Layer.hpp        # Dense layer holding weights, biases, gradients, and binary serialization
│       ├── NeuralNetwork.hpp# Sequential multi-layer network orchestration (train, forward, backward)
│       ├── Dataset.hpp      # CSV dataset loader, normalization, one-hot vector encoder
│       └── Evaluator.hpp    # Studify Student Answer Feature Extractor & BKT telemetry bridge
├── src/
│   ├── Matrix.cpp
│   ├── Activations.cpp
│   ├── Initializer.cpp
│   ├── Loss.cpp
│   ├── Layer.cpp
│   ├── NeuralNetwork.cpp
│   ├── Dataset.cpp
│   └── Evaluator.cpp
├── apps/
│   └── main.cpp             # Interactive CLI demo: XOR convergence, binary persistence, answer grading
└── tests/
    └── test_ann.cpp         # 6 comprehensive unit tests verifying math, activations, loss, persistence
```

---

## 3. How to Build & Run

### Prerequisites
* CMake 3.20+
* Modern C++ compiler (`g++` or `clang++` supporting C++20)
* GNU Make or Ninja

### Build
```bash
cd cpp-backend
cmake -B build -S .
cmake --build build
```

### Run Unit Tests
```bash
./build/test_ann
```

### Run Interactive Demonstration
```bash
./build/ann_runner
```

---

## 4. Key Mathematical Formulations Implemented
1. **Linear Transformation:**
   $$Z = W \cdot X + b$$
2. **Leaky ReLU Activation & Derivative:**
   $$f(x) = \begin{cases} x & \text{if } x > 0 \\ 0.01x & \text{if } x \le 0 \end{cases}, \quad f'(x) = \begin{cases} 1.0 & \text{if } x > 0 \\ 0.01 & \text{if } x \le 0 \end{cases}$$
3. **Weight Initialization (He / Kaiming):**
   $$W \sim \mathcal{N}\left(0, \sqrt{\frac{2}{n_{in}}}\right)$$
4. **Backpropagation Gradient:**
   $$\delta = \frac{\partial L}{\partial A} \odot f'(Z), \quad \frac{\partial L}{\partial W} = \delta \otimes X^T, \quad \frac{\partial L}{\partial X} = W^T \cdot \delta$$
5. **Gradient Descent Update:**
   $$W \leftarrow W - \alpha \frac{\partial L}{\partial W}, \quad b \leftarrow b - \alpha \delta$$
