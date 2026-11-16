cmake_minimum_required(VERSION 3.20)
project(StudifyANN VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Compiler optimization and warning flags
if(MSVC)
    add_compile_options(/W4 /O2)
else()
    add_compile_options(-Wall -Wextra -Wpedantic -O3)
endif()

# Core Neural Network Static Library
add_library(StudifyANN
    src/Matrix.cpp
    src/Activations.cpp
    src/Initializer.cpp
    src/Loss.cpp
    src/Layer.cpp
    src/NeuralNetwork.cpp
    src/Dataset.cpp
    src/Evaluator.cpp
)

target_include_directories(StudifyANN PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
    $<INSTALL_INTERFACE:include>
)

# Application Executable
add_executable(ann_runner apps/main.cpp)
target_link_libraries(ann_runner PRIVATE StudifyANN)

# Unit Test Executable
add_executable(test_ann tests/test_ann.cpp)
target_link_libraries(test_ann PRIVATE StudifyANN)

enable_testing()
add_test(NAME CoreAnnTests COMMAND test_ann)
