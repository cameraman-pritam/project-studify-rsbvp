cmake_minimum_required(VERSION 3.25)
project(backend-studify LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_package(Crow REQUIRED)
find_package(Torch REQUIRED)

set(CMAKE_BUILD_RPATH "/opt/libtorch/lib")
set(CMAKE_INSTALL_RPATH "/opt/libtorch/lib")

add_executable(${PROJECT_NAME} src/main.cpp)
target_include_directories(${PROJECT_NAME} PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${TORCH_INCLUDE_DIRS}
)
target_link_libraries(${PROJECT_NAME} PRIVATE
    Crow::Crow
    ${TORCH_LIBRARIES}
)
target_compile_options(${PROJECT_NAME} PRIVATE -O3 -march=native)

add_executable(train-backend src/train.cpp)
target_include_directories(train-backend PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${TORCH_INCLUDE_DIRS}
)
target_link_libraries(train-backend PRIVATE
    ${TORCH_LIBRARIES}
)


target_include_directories(train-backend PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${TORCH_INCLUDE_DIRS}
)
target_link_libraries(train-backend PRIVATE
    ${TORCH_LIBRARIES}
)

target_compile_options(train-backend PRIVATE -O3 -march=native)